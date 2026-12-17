"""Fastino Labs models on Fastino's hosted API (docs.fastino.ai).

- GLiDE (`provider: fastino-glide`): native System One decisions at POST /v1/systemone. Choice probabilities come
  back for every option. Images travel inside `state`, as Fastino's protocol requires: an array of one text part
  (the row's state as JSON) and up to four `image_url` data-URL parts.
- GLiNER 2.5 Decide (`provider: fastino-decide`): schema-defined classification through POST /v1/chat/completions.
  Labels cannot carry descriptions, so each option's text is sent as its label and mapped back to the option key.
  A single-label task gives the choice; a second, multi-label task with threshold 0 gives every label's independent
  score, renormalized like Sage's (`native-renormalized`), so calibration can be measured. Text only, English.

GLiDE's open weights (huggingface.co/fastino/GLiDE-*) ship an HTTP server speaking the same protocol. Set
FASTINO_BASE_URL to a server you run (for example http://localhost:8000/v1) to call it instead of the hosted API; a
local server needs no key.

Every request sets `store: false`, so Fastino keeps neither the benchmark rows nor the answers (and never trains on
them). Keys come from FASTINO_API_KEY.
"""
import base64
import json
import time
import urllib.error
import urllib.request

from urllib.parse import urlsplit

from . import openai_compat
from .config import env_value
from .corpus import JUDGMENT_POLICY, image_assets, public_input
from .errors import CallError

BASE = "https://api.fastino.ai/v1"
SYSTEMONE_URL = BASE + "/systemone"
CHAT_URL = BASE + "/chat/completions"
# A cold deployment answers 425 until it has loaded; this asks Fastino to hold the request instead.
WAIT_HEADERS = {"X-Fastino-Wait-For-Model": "true"}
IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGES = 4
MAX_IMAGE_BYTES = 3_932_160


def glide_endpoint():
    """Fastino's hosted /v1/systemone, or FASTINO_BASE_URL's for a self-hosted GLiDE server."""
    base = (env_value("FASTINO_BASE_URL") or "").strip().rstrip("/")
    if not base:
        return SYSTEMONE_URL
    parsed = urlsplit(base)
    if (parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in ("", "/v1")):
        raise CallError("FASTINO_BASE_URL must be an http(s) base URL, optionally ending in /v1, without credentials "
                        "or query", status="config_invalid")
    if parsed.scheme == "http" and parsed.hostname not in openai_compat.LOCAL_HOSTS:
        raise CallError("A remote GLiDE endpoint must use HTTPS", status="config_invalid")
    return base + ("" if parsed.path == "/v1" else "/v1") + "/systemone"


def api_key(url=SYSTEMONE_URL):
    """FASTINO_API_KEY; optional only for a self-hosted server on this machine."""
    key = env_value("FASTINO_API_KEY")
    if not key and urlsplit(url).hostname not in openai_compat.LOCAL_HOSTS:
        raise CallError("FASTINO_API_KEY is not set; see .env.example", status="auth_missing")
    return key


def glide_state(model, case, state):
    """The row's state, with its images as `image_url` parts when the entry takes images. Returns (state, images)."""
    images = image_assets(case) if model.get("vision") else []
    if not images:
        return state, []
    if len(images) > MAX_IMAGES:
        raise CallError(f"Fastino accepts at most {MAX_IMAGES} images per request", status="config_invalid")
    for mime, blob in images:
        if mime not in IMAGE_TYPES:
            raise CallError(f"Fastino does not accept {mime} images", status="config_invalid")
        if len(blob) > MAX_IMAGE_BYTES:
            raise CallError("An image is over Fastino's 3.75 MiB limit", status="config_invalid")
    parts = [{"type": "text", "text": json.dumps(state, ensure_ascii=False)}]
    parts += [{"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64.b64encode(blob).decode()}"}}
              for mime, blob in images]
    return parts, images


def stored_payload(payload):
    """The payload as kept in run records, with image bytes replaced by their size."""
    if not isinstance(payload.get("state"), list):
        return payload

    def part(p):
        if isinstance(p, dict) and p.get("type") == "image_url":
            url = p["image_url"]["url"]
            return {"type": "image_url", "image_url": {"url": f"[{url.split(';', 1)[0].removeprefix('data:')} image, "
                                                              f"{len(url)} characters of base64 omitted]"}}
        return p
    return {**payload, "state": [part(p) for p in payload["state"]]}


def glide(model, case, timeout, api_model=None):
    from .adapters import systemone

    data = public_input(case)
    state, images = glide_state(model, case, data["state"])
    questions = {q["id"]: {"type": q["type"], "instructions": JUDGMENT_POLICY + q["instructions"],
                           "criteria": q["options"]} for q in data["questions"]}
    payload = {"model": api_model or model["model"], "state": state, "questions": questions, "store": False}
    url = glide_endpoint()
    result = systemone(model, case, timeout, api_model, url, api_key(url), "Fastino", payload=payload,
                       headers=WAIT_HEADERS)
    result.update(payload=stored_payload(payload), images_sent=len(images))
    return result


def decide_labels(options):
    """Option key to the label sent: the option's text when the texts are distinct, otherwise the keys."""
    texts = [str(v).strip() for v in options.values()]
    if all(texts) and len(set(texts)) == len(texts):
        return dict(zip(options, texts))
    return {k: str(k) for k in options}


def decide(model, case, timeout, api_model=None):
    """GLiNER 2.5 Decide: one question per row, answered as a label plus renormalized per-label scores."""
    data = public_input(case)
    if len(data["questions"]) != 1:
        raise CallError("GLiNER 2.5 Decide entries take one choice question per row", status="config_invalid")
    q = data["questions"][0]
    labels = decide_labels(q["options"])
    if len(labels) < 2:
        raise CallError("GLiNER 2.5 Decide needs at least two options", status="config_invalid")
    back = {v: k for k, v in labels.items()}
    text = (f"{JUDGMENT_POLICY}{q['instructions']}\n\n"
            f"Evidence:\n{json.dumps(data['state'], ensure_ascii=False, indent=1)}")
    payload = {"model": api_model or model["model"], "messages": [{"role": "user", "content": text}],
               "schema": {"classifications": [
                   {"task": "decision", "labels": list(back), "multi_label": False},
                   {"task": "scores", "labels": list(back), "multi_label": True, "cls_threshold": 0}]},
               "store": False}
    key = api_key()

    def redact(value):
        return openai_compat.redact(value, extra_secrets=(key,), extra_endpoints=(CHAT_URL,))

    headers = {"Content-Type": "application/json", "User-Agent": "DecisionBench (classification evaluation)",
               "Authorization": f"Bearer {key}", **WAIT_HEADERS}
    req = urllib.request.Request(CHAT_URL, data=json.dumps(payload).encode(), headers=headers)
    started = time.perf_counter()
    try:
        with urllib.request.build_opener(openai_compat.NoRedirect).open(req, timeout=timeout) as response:
            body = response.read().decode()
            status = response.status
    except urllib.error.HTTPError as e:
        try:
            detail = redact(e.read().decode(errors="replace"))
        finally:
            e.close()
        raise CallError(f"HTTP {e.code}: {detail[:500]}", raw={"status": e.code, "body": detail},
                        retryable=e.code in openai_compat.RETRYABLE, status=e.code) from e
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise CallError(redact(str(e)), retryable=True, status="transport_error") from e
    try:
        raw = redact(json.loads(body))
        content = raw["choices"][0]["message"]["content"]
        result = json.loads(content) if isinstance(content, str) else content
    except (ValueError, KeyError, IndexError, TypeError):
        raise CallError("Fastino returned no parsable classification", status="invalid_transport_output")
    chosen = (result.get("decision") or {}).get("label") if isinstance(result, dict) else None
    scores = result.get("scores") if isinstance(result, dict) else None
    if chosen not in back:
        raise CallError("Fastino returned a label outside the options", raw=raw, status="invalid_output")
    probs = {}
    if isinstance(scores, list):
        probs = {back[s["label"]]: float(s.get("confidence") or 0) for s in scores
                 if isinstance(s, dict) and s.get("label") in back}
    total = sum(probs.values())
    if set(probs) == set(q["options"]) and total > 0:
        answer = {"label": back[chosen], "probabilities": {k: v / total for k, v in probs.items()}}
        source = "native-renormalized"
    else:  # Scores missing for some label: keep the choice, report no probabilities.
        answer = {"label": back[chosen]}
        source = "label-only"
    usage = raw.get("usage") or {}
    return {"raw": raw, "response": {"answers": {q["id"]: answer}}, "source": source,
            "output_text": content if isinstance(content, str) else json.dumps(content),
            "resolved_model": raw.get("model"), "http_status": status, "provider_duration_ms": None,
            "adapter_duration_ms": (time.perf_counter() - started) * 1000,
            "usage": {"input_tokens": usage.get("prompt_tokens"), "output_tokens": usage.get("completion_tokens"),
                      "cached_input_tokens": None, "reasoning_output_tokens": None},
            "cost_usd": None, "cost_basis": "unavailable", "payload": payload, "images_sent": 0}
