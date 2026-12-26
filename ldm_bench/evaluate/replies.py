"""Reads a language model's reply. Only the wrapping and the form are forgiven, never the answer itself, and every model is read by the same rules."""
import collections, json, re

from ldm_bench.scoring import normalize_answers


def parse_json(t, r=None):
    """The first whole JSON object of a reply. Wrapping only is forgiven, never the answer itself: a stray bracket after it (Gemma), final brackets left out (LFM2.5), and the answer to a one-question row given without its "answers" and question names (Beam, Gemma)."""
    for a in (t.find("{"), t.rfind('{"answers"')):
        for tail in ("", "}", "}}"):
            try: v = json.JSONDecoder(strict=False).raw_decode(t[a:].rstrip().removesuffix("```").rstrip() + tail)[0] if a >= 0 else None
            except ValueError: continue
            if not isinstance(v, dict): continue
            v = v if "answers" in v else {"answers": v}; q = r["questions"] if r else []
            if len(q) == 1 and isinstance(v["answers"], dict) and q[0]["id"] not in v["answers"] and set(v["answers"]) & {"decline", "probabilities"}: v["answers"] = {q[0]["id"]: v["answers"]}
            for x in q:   # an exact answer written as a bare number, or left empty when the model declines
                e = v["answers"].get(x["id"]) if x["type"] == "exact" and isinstance(v["answers"], dict) else None
                if isinstance(e, dict) and isinstance(e.get("answer"), (int, float)) and not isinstance(e["answer"], bool): e["answer"] = str(e["answer"])
                elif isinstance(e, dict) and "answer" in e and e["answer"] is None and e.get("decline") is True: e["answer"] = ""
            return v
    raise ValueError("no JSON")


def mend(raw, r):
    """Last resort after the retries: options left out get 0 and the sum is scaled to 1. The label is never changed."""
    for q in r["questions"]:
        a = (raw.get("answers") or {}).get(q["id"])
        if q["type"] == "exact" and isinstance(a, dict) and "answer" not in a and isinstance(a.get("label"), str): a.update(answer=a["label"], confidence=a.get("confidence", 1.0), decline=a.get("decline", False))   # Gemma: the answer under the wrong name and no confidence, on every try
        if q["type"] == "exact" or not isinstance(a, dict): continue
        p = {k: float(v) for k, v in (a.get("probabilities") or {}).items() if k in q["options"] and isinstance(v, (int, float)) and v >= 0}; s = sum(p.values())
        if s > 0: a["probabilities"] = {k: p.get(k, 0) / s for k in q["options"]}
        elif a.get("label") in q["options"]: a["probabilities"] = {k: float(k == a["label"]) for k in q["options"]}
    return raw


def same_key(raw, r):
    """12-23, 20:16: an option key copied with other punctuation or capitals (`find_nearby` for `find-nearby`, Inkling Small) counts as that option when it fits exactly one. Same rule for every LLM, applied to saved replies by lb_reread.py."""
    plain = lambda t: re.sub(r"[\W_]+", "-", str(t).lower()).strip("-")
    for q in r["questions"]:
        x = (raw.get("answers") or {}).get(q["id"]) if isinstance(raw.get("answers"), dict) else None
        if q["type"] == "exact" or not isinstance(x, dict): continue
        N = collections.defaultdict(list)
        for k in q["options"]: N[plain(k)].append(k)
        fix = lambda k: N[plain(k)][0] if k not in q["options"] and len(N.get(plain(k), ())) == 1 else k
        if isinstance(x.get("label"), str): x["label"] = fix(x["label"])
        if isinstance(x.get("probabilities"), dict):
            new = {fix(k): v for k, v in x["probabilities"].items()}
            if len(new) == len(x["probabilities"]): x["probabilities"] = new
    return raw


def read_reply(c, r):
    """A complete reply whose only fault is its form (an exact answer called `label`, an option left out, probabilities that sum to 0.9) is repaired at once. Until 12-23, 18:05 it was paid for again up to 6 times and only then repaired;
    run/lb_reread.py applies this rule to the saved replies of the earlier runs, so every LLM is read the same way."""
    raw = parse_json(c["message"].get("content") or "", r)
    raw = same_key(raw, r)
    try: return normalize_answers(raw, r), False
    except ValueError:
        if c.get("finish_reason") == "length": raise
        return normalize_answers(mend(json.loads(json.dumps(raw)), r), r), True
