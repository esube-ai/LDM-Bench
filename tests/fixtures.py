"""A tiny self-contained repository tree for tests: a one-split sharded corpus, config/models.json, docs."""
import contextlib
import hashlib
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from ldm_bench import corpus

FAKE_KEY = "fixture-key-0000"
# The mini corpus below has version 1 rows (one choice question each), and these tests pin version 1's inputs and files.
corpus.XL_CORPORA = ("ldm-bench-v1", "ldm-bench-v2")
corpus.select_corpus(None)


def row(ident, task, category, gold, options=("a", "b")):
    return {"id": ident, "title": f"TITLE_{ident}", "task": task, "category": category,
            "category_name": category.title(), "source_kind": "real", "provenance": f"PROVENANCE_{ident}",
            "note": f"NOTE_{ident}", "source": {"dataset": "SOURCE_DATASET", "record_id": ident},
            "state": {"message": f"Message {ident[::-1]}"}, "assets": [], "tags": [],
            "questions": [{"id": "decision", "type": "choice", "ask": f"ASK_{ident}?",
                           "instructions": "Pick one.", "options": {o: o.upper() for o in options},
                           "option_order": list(reversed(options)), "gold": gold,
                           "rationale": f"RATIONALE_{ident}"}]}


ROWS = [row("r1", "T-1", "alpha", "a"), row("r2", "T-1", "alpha", "b"), row("r3", "T-2", "beta", "a")]
MODELS = {"models": [
    {"id": "fake-model", "label": "Fake Model", "vendor": "Test", "provider": "openai-compatible",
     "model": "fake/model-1", "request": {"response_format": "json_schema", "max_output_tokens": 256},
     "pricing": {"input_per_mtok": 1.0, "output_per_mtok": 2.0, "source_url": "https://example.com/pricing"}},
    {"id": "fake-typesafe", "label": "Fake TypeSafe", "vendor": "Test", "provider": "typesafe", "model": "jev-test"},
    {"id": "fake-laya", "label": "Fake Laya", "vendor": "Test", "provider": "laya", "model": "convaiinnovations/laya"},
    {"id": "fake-claude", "label": "Fake Claude", "vendor": "Test", "provider": "claude-cli", "model": "claude-test",
     "request": {"reasoning_effort": "low"}},
], "logos": {"Test": "example.com"}}


CANARY = "00000000-0000-4000-8000-000000000000"


def build(root, rows=ROWS):
    """Write rows as a sharded public split at data/ldm/public (one shard per task), where the harness looks first."""
    root = Path(root)
    split = root / "data/ldm/public"
    (split / "shards").mkdir(parents=True)
    shards = []
    for task in sorted({r["task"] for r in rows}):
        part = [r for r in rows if r["task"] == task]
        header = {"_header": {"canary": CANARY, "corpus": "mini", "split": "public", "task": task}}
        data = "\n".join(corpus.canonical(x) for x in [header] + part) + "\n"
        name = f"{task.lower()}.jsonl"
        (split / "shards" / name).write_text(data)
        shards.append({"name": name, "task": task, "rows": len(part), "sha256": hashlib.sha256(data.encode()).hexdigest()})
    ordered = [r for s in sorted(shards, key=lambda s: s["name"]) for r in rows if r["task"] == s["task"]]
    manifest = {"version": "0.0.1", "suite": "mini", "label": "Mini", "split": "public", "canary": CANARY,
                "sha256": corpus.stream_digest(ordered), "shards": shards,
                "categories": {"alpha": {"name": "Alpha"}, "beta": {"name": "Beta"}},
                "tasks": {"T-1": {"category": "alpha", "name": "Task one", "ask": "?"},
                          "T-2": {"category": "beta", "name": "Task two", "ask": "?"}},
                "counts": {"cases": len(rows), "questions": len(rows)}}
    (split / "manifest.json").write_text(json.dumps(manifest))
    (root / "config").mkdir()
    (root / "config/models.json").write_text(json.dumps(MODELS))
    (root / "docs").mkdir()
    (root / "docs/protocol.md").write_text("Protocol")
    return manifest


@contextlib.contextmanager
def repo(env=None, rows=ROWS):
    """Point the package at a temporary tree, with only the given LDM_BENCH_* / TYPESAFE_* variables set."""
    with tempfile.TemporaryDirectory() as tmp:
        build(tmp, rows)
        clean = {k: v for k, v in os.environ.items()
                 if not k.startswith(("LDM_BENCH_", "TYPESAFE_", "LAYA_", "LITELLM_", "BIELIK_ONE_"))}
        clean.pop("XL_DIST", None)
        clean.update(env or {})
        with patch.object(corpus, "ROOT", Path(tmp)), patch.dict(os.environ, clean, clear=True), \
                patch.dict(corpus._SELECTED, {"name": corpus.XL_CORPORA[0], "split": "public"}):
            yield Path(tmp)
