"""The makers' own code for the models that run on a rented GPU: one function per model that loads it and returns (ask, workers).

ask(body) takes our System One request and returns {"answers": {question: {"choice", "probabilities"}}, "usage"}. Each model is asked with its maker's
code and default settings; the probabilities are kept as they come. To add a model, add a function here and an entry with "route": "gpu" in
models.json. A model whose maker ships a System One server needs only `server(...)`. An engine may also have ask.batch(list of bodies)."""
import base64, io, json, os, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

try: from rules import CannotRead, TooLong          # on the rented machine the files lie side by side
except ImportError: from ldm_bench.evaluate.rules import CannotRead, TooLong

MODELS = {}   # filled by job.py from models.json: {name: entry}


def weights(name, folder=None):
    from huggingface_hub import snapshot_download
    return snapshot_download(MODELS[name]["id"], revision=MODELS[name]["revision"], local_dir=folder)


def split_state(state):
    """-> the text parts as one string, pictures as bytes, sounds as bytes"""
    if isinstance(state, str): return state, [], []
    text = "\n\n".join(x if isinstance(x, str) else x["text"] for x in state if isinstance(x, str) or x["type"] == "text")
    pics = [base64.b64decode(x["image_url"]["url"].split(",", 1)[1]) for x in state if isinstance(x, dict) and x["type"] == "image_url"]
    return text, pics, [base64.b64decode(x["input_audio"]["data"]) for x in state if isinstance(x, dict) and x["type"] == "input_audio"]


def wave(b):
    """16 kHz, one channel, nothing else changed"""
    import math
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly
    w, rate = sf.read(io.BytesIO(b), dtype="float32", always_2d=True); w = w.mean(axis=1)
    if rate != 16000: g = math.gcd(rate, 16000); w = resample_poly(w, 16000 // g, rate // g)
    return np.asarray(w, dtype=np.float32)


def lines(q): return [k if d in (None, "", k) else f"{k}: {d}" for k, d in q["criteria"].items()]


def choice(p): return {"type": "choice", "choice": max(p, key=p.get), "probabilities": p}


SERVER = []


def server(cmd, port, cwd=None):
    """The maker's own System One server on this machine; it takes our request as it is."""
    log = open("/tmp/server.log", "w"); p = SERVER.append(subprocess.Popen(cmd, env={**os.environ, "LOCK_WHEN_TOLD": "1"}, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)); p = SERVER[0]; url = f"http://127.0.0.1:{port}"
    for _ in range(900):
        if p.poll() is not None: raise SystemExit("the server stopped: " + open("/tmp/server.log").read()[-3000:])
        try: urllib.request.urlopen(url + "/health", timeout=3); break
        except urllib.error.HTTPError: break
        except OSError: time.sleep(2)
    else: raise SystemExit("the server did not start")

    def ask(b):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url + "/v1/systemone", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=600))
        except urllib.error.HTTPError as e:
            t = e.read()[:400].decode(errors="replace")
            if e.code in (400, 413, 422) and any(x in t.lower() for x in ("too long", "max_len", "context", "tokens", "maximum")): raise TooLong(t)
            raise RuntimeError(f"{e.code} {t}")
    return ask


def glide():
    m = weights("glide-27b"); return server([sys.executable, "-m", "glide.server", "--model", m, "--port", "8000"], 8000, cwd=m), 1   # one at a time: the maker says that in a batch the probabilities depend on the other cases


def kev():
    ask = server([sys.executable, "-m", "kev.serve", "--run", weights("kev-27b"), "--port", "8008"], 8008, cwd="/work/kev-27b/kev"); return ask, 16


def nimble():
    from decision_index.engines import Unsupported
    from nimble.evaluation.decision_index_engine import NimbleEngine
    e = NimbleEngine(adapter=weights("nimble-v4.1-max"), max_tails=48); t = float(os.environ.get("NIMBLE_T", "2.25"))   # 2.25: the maker's default temperature for v4.1, from the model card

    def ask(b):
        try: r = e(b["state"], b["questions"])[0]
        except Unsupported as z:
            if "out of GPU memory" in str(z): raise RuntimeError(str(z)[:200])
            raise TooLong(str(z)[:200])
        for a in r["answers"].values():
            p = {k: max(v, 1e-45) ** (1 / t) for k, v in a["probabilities"].items()}; s = sum(p.values()); a["at_temperature_1"] = a["probabilities"]; a["probabilities"] = {k: v / s for k, v in p.items()}
        return r
    return ask, 1


def gliner():
    from gliner2 import AutoExtractor
    from gliner2.classification import ClassificationSchema  # noqa: F401  (stops here if the library changed)
    m = AutoExtractor.from_pretrained(weights("gliner2.5-decide")).to("cuda").eval(); seen = []; f = m._compute_classification_probabilities

    def keep(*a, **k): p = f(*a, **k); seen.append(p); return p
    m._compute_classification_probabilities = keep   # the library returns only the best label; this keeps the probability of every one
    tok = m.processor.tokenizer

    def ask(b):
        A = {}; n = 0
        for i, q in b["questions"].items():
            text = q["instructions"] + "\n\n" + b["state"]; k = len(tok(text + " ".join(lines(q)))["input_ids"]); n += k
            if k > 512: raise TooLong(f"{k} tokens, the model reads 512")
            # The maker's card, "Question over a passage": "The text is the source. The question is the task." The question goes into the field made for it, `prompt`.
            # Our first run put it in front of the text, which cost the model about 5 points of accuracy on our cases (CHANGELOG-v2, 12-25, 12:47 UTC). The length is counted as before, so the same cases are within the limit.
            seen.clear(); names = list(q["criteria"]); m.classify_text(b["state"], {"decision": {"labels": {x: q["criteria"][x] or x for x in names}, "prompt": q["instructions"]}}, include_confidence=True)
            _, c, p = seen[-1]; p = [float(x) for x in p.float().flatten()]; assert len(seen) == 1 and list(c["labels"]) == names and len(p) == len(names); A[i] = choice(dict(zip(names, p)))   # name, settings, probabilities in the order of the labels
        return {"answers": A, "usage": {"input_tokens": n, "output_tokens": 0}}
    return ask, 1


def laya():
    import laya as L
    m = L.Agent(vegaml=True, revision=MODELS["laya"]["revision"])

    def ask(b):
        text, pics, snd = split_state(b["state"])
        if len(pics) + len(snd) > 1: raise CannotRead("one picture or one recording at most")
        if not pics and not snd: return m.predict(text, b["questions"])
        # the engine takes a picture or a recording instead of text, never both, so the evidence text goes into the question, of which it reads 256 tokens
        Q = {i: q | {"instructions": q["instructions"] + "\n\n" + text} for i, q in b["questions"].items()}
        if any(len(q["instructions"].split()) > 180 for q in Q.values()): raise TooLong("the evidence text does not fit beside a picture or a recording")
        if pics:
            from PIL import Image
            return m.predict(image=Image.open(io.BytesIO(pics[0])).convert("RGB"), questions=Q)
        return m.predict(audio=wave(snd[0]), questions=Q, sampling_rate=16000)
    return ask, 1


def d1():
    import torch
    from PIL import Image
    from transformers import AutoModel
    repo, rev = MODELS["d1-omni-2b"]["id"], MODELS["d1-omni-2b"]["revision"]; m = AutoModel.from_pretrained(repo, revision=rev, trust_remote_code=True, dtype=torch.bfloat16).to("cuda")

    def ask(b):
        text, pics, snd = split_state(b["state"]); M = [Image.open(io.BytesIO(x)).convert("RGB") for x in pics] + [{"type": "audio", "audio": wave(x), "sampling_rate": 16000} for x in snd]
        return m.system_one(text, b["questions"], media=M or None)
    ask.batch = lambda B: m.system_one_batch([(b["state"], b["questions"]) for b in B])
    return ask, 1


def decibel_inputs(proc, prompt_text, labels, q, text, w):
    """The reference code of the maker's INFERENCE.md, up to the model."""
    import torch
    row = {"input": {"instruction": q["instructions"], "context": text, "options": [{"id": str(i), "text": o} for i, o in enumerate(lines(q))]}}
    t = proc.apply_chat_template([{"role": "user", "content": [{"type": "audio"}] * len(w) + [{"type": "text", "text": prompt_text(row, labels)}]}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    return {k: v for k, v in dict(proc(text=t, return_tensors="pt", padding=False, truncation=False, **({"audio": w, "sampling_rate": 16000} if w else {}))).items() if isinstance(v, torch.Tensor) and v.numel()}


def decibel():
    # a plain folder, not the library's cache: the maker's loader refuses files that are links to another folder
    import torch
    d = Path(weights("decibel-30b", "/work/decibel-30b/model")); sys.path.insert(0, str(d))
    from decision_adapter import candidate_ids, install_decision_head, prompt_text
    from load_model import load_model
    c = json.loads((d / "decision_config.json").read_text()); L, T = c["labels"], c["token_ids"]; m, proc = load_model(d, device="cuda:0", verify_files=True); proc.tokenizer.padding_side = "left"
    assert candidate_ids(proc.tokenizer, c["maximum_options"]) == (L, T)

    def one(q, text, w):
        n = len(q["criteria"])
        if n > c["maximum_options"]: raise CannotRead(f"{n} options")
        x = decibel_inputs(proc, prompt_text, L[:n], q, text, w); k = x["input_ids"].shape[-1]
        if k > 8192: raise TooLong(f"{k} tokens, the model reads 8,192")
        install_decision_head(m, T[:n]); m.rope_deltas = None
        with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16, cache_enabled=False): z = m(**{a: v.to("cuda:0") for a, v in x.items()}, use_cache=False, return_dict=True).logits[0, -1].float()
        assert z.shape == (n,); return choice(dict(zip(q["criteria"], z.softmax(-1).cpu().tolist()))), k

    def ask(b):
        text, pics, snd = split_state(b["state"]); W = [wave(x) for x in snd]
        if len(W) > 1: raise CannotRead("one recording at most")
        if W and len(W[0]) > 30.001 * 16000: raise TooLong("the model reads recordings of up to 30 seconds")
        R = {i: one(q, text, W) for i, q in b["questions"].items()}; return {"answers": {i: a for i, (a, _) in R.items()}, "usage": {"input_tokens": sum(k for _, k in R.values()), "output_tokens": 0}}
    return ask, 1


def dialog():
    from dialog_dcn.hf import HFModel
    return dialog_ask(HFModel(weights("dialog-dcn-1-30b"))), 1


def dialog_ask(m):
    from dialog_dcn import Message, Question

    def ask(b):
        text, pics, snd = split_state(b["state"]); W = [wave(x) for x in snd]
        if not W: raise CannotRead("the model needs a recording")
        if sum(map(len, W)) > 600 * 16000: raise TooLong("the model reads up to 10 minutes of audio")
        A = {}
        for i, q in b["questions"].items():
            O = lines(q)
            if not 2 <= len(O) <= 86: raise CannotRead(f"{len(O)} options")
            p = m.ask([Message("system", text)] + [Message("user", audio=w) for w in W], Question(q["instructions"], O)); A[i] = choice({k: p[o] for k, o in zip(q["criteria"], O)})
        return {"answers": A, "usage": {"input_tokens": 0, "output_tokens": 0}}
    return ask


ENGINES = {"glide-27b": glide, "kev-27b": kev, "nimble-v4.1-max": nimble, "gliner2.5-decide": gliner, "laya": laya, "d1-omni-2b": d1, "decibel-30b": decibel, "dialog-dcn-1-30b": dialog}
