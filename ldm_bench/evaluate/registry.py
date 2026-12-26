"""Reads models.json, and refuses an entry that is not complete."""
import json
from pathlib import Path

FILE = Path(__file__).with_name("models.json")
KINDS, READS = ("decision", "llm"), ("image", "video", "audio")


def problems(name, m, routes):
    """What is wrong with one entry, in words."""
    P = [f"{k} is missing" for k in ("kind", "route", "id", "reads", "private") if k not in m]
    if P: return P
    if m["kind"] not in KINDS: P.append(f"kind must be one of {KINDS}")
    if m["route"] not in routes: P.append(f"route must be one of {sorted(routes)}")
    if set(m["reads"]) - set(READS): P.append(f"reads may hold {READS}")
    if m["route"] == "gpu": P += [f"{k} is missing" for k in ("revision", "python", "setup", "hours") if k not in m]
    elif not m.get("hosts"): P.append("hosts is missing: {host: [dollars per million tokens in, out]}")
    if m["kind"] == "llm": P += [f"{k} is missing" for k in ("limits", "effort", "sampling") if k not in m]
    if m["kind"] == "llm" and m["route"] == "gpu": P.append("a language model on a GPU runs behind a server: use route server")
    return P


def load(path=FILE):
    J = json.loads(Path(path).read_text()); bad = {n: p for n, m in J["models"].items() if (p := problems(n, m, J["routes"]))}
    if bad: raise SystemExit("models.json: " + "; ".join(f"{n}: {', '.join(p)}" for n, p in bad.items()))
    return J


def model(name, J=None):
    J = J or load()
    if name not in J["models"]: raise SystemExit(f"{name} is not in models.json; it has {', '.join(J['models'])}")
    m = J["models"][name]; return {**J["defaults"], **m, "name": name, "where": J["routes"][m["route"]]}
