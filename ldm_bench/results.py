"""Published results: results/<suite>/<model-id>/ holds the latest completed run for each model.

  metadata.json      model, request options, corpus version + sha256, harness commit, dates, coverage, totals
  predictions.jsonl.gz  one line per row (gzip): answer, gold, correct, raw output text, confidence, tokens, cost,
                        latency. Compressed so a full public run stays far below GitHub's file size limits.
  scores.json        overall, per-category and per-task accuracy with Wilson 95% intervals; cost, latency, tokens
  README.md          short generated summary

results/<suite>/leaderboard.json and leaderboard.md summarize every published model.
See docs/results-format.md for the full schema."""
from __future__ import annotations

import gzip
import json
import math
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from . import corpus, openai_compat
from .public_index import public_index
from .metrics import XL_SLICES, attempt_totals, consolidate_attempts, summarize
from .runner import read_jsonl, runs_dir, write_json
from .scoring import score, score_answer

SCHEMA_VERSION = 1
MAX_OUTPUT_CHARS = 20000
PREDICTIONS = "predictions.jsonl.gz"
LEGACY_PREDICTIONS = "predictions.jsonl"  # read for older results; new results are always compressed
# GitHub warns above 50 MB and refuses files above 100 MB; results must stay committable as they are.
MAX_FILE_BYTES = 50 * 1000 * 1000
HTTP_CODE = re.compile(r"\bHTTP\s+([1-5][0-9]{2})\b", re.IGNORECASE)


def results_dir():
    return corpus.ROOT / "results"


def prediction_files(model_dir):
    """Predictions files present in a published model folder (compressed or legacy)."""
    return [model_dir / n for n in (PREDICTIONS, LEGACY_PREDICTIONS) if (model_dir / n).exists()]


def write_predictions(path, predictions):
    data = "".join(json.dumps(p, ensure_ascii=False, sort_keys=True) + "\n" for p in predictions).encode()
    # mtime=0 and no file name in the header: the same predictions always give the same bytes.
    with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as f:
        f.write(data)


def read_predictions(model_dir):
    files = prediction_files(model_dir)
    if not files:
        return []
    if files[0].name == PREDICTIONS:
        with gzip.open(files[0], "rt", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    return read_jsonl(files[0])


def utc():
    return datetime.now(timezone.utc).isoformat()


def public_error(message, status=None):
    """Publish only an error class. Provider bodies can contain private routing metadata."""
    if not message:
        return None
    code = str(status) if str(status).isdigit() else None
    if code is None:
        match = HTTP_CODE.search(str(message))
        code = match.group(1) if match else None
    if code and 100 <= int(code) <= 599:
        return f"HTTP {code}"
    if status in ("invalid_output", "invalid_transport_output"):
        return "Invalid model output"
    if status in ("transport_error", "timeout"):
        return "Transport error"
    return "Provider error"


def _tokens(usage):
    usage = usage or {}
    return {"input": usage.get("input_tokens"), "output": usage.get("output_tokens"),
            "cached_input": usage.get("cached_input_tokens"), "reasoning_output": usage.get("reasoning_output_tokens")}


def load_run(run_id):
    folder = runs_dir() / run_id
    if not (folder / "run.json").exists():
        raise ValueError(f"No run at runs/{run_id}")
    meta = json.loads((folder / "run.json").read_text())
    selected = meta["config"]["selected_case_ids"]
    wanted = set(selected)
    latest = {r["case_id"]: r for r in read_jsonl(folder / "results.jsonl", allow_partial=True)}
    records = [latest[i] for i in selected if i in latest]
    ledger = [a for a in read_jsonl(folder / "attempts.jsonl", allow_partial=True) if a["case_id"] in wanted]
    return meta, records, ledger


def question_lines(case, record):
    """Version 2: every question of the row with the model's answer and whether it is right. The scores are those of
    `scoring.score`; `published_scores` rebuilds them from these lines and the corpus."""
    answers = record.get("answers") or {}
    out = []
    for q, s in zip(case["questions"], score(case, answers)):
        a = answers.get(q["id"]) or {}
        line = {"question_id": q["id"], "type": q["type"], "answer": a.get("label"), "gold": q["gold"], "correct": s["correct"],
                "confidence": s.get("confidence", a.get("confidence")), "probabilities": a.get("probabilities")}
        if q["id"] not in answers:
            line["no_answer"] = True
        elif a.get("probability_source"):
            line["probability_source"] = a["probability_source"]
        out.append(line)
    return out


def published_scores(case, lines):
    """Score the published answers of a version 2 row again, against the corpus."""
    answers = {x["question_id"]: {"label": x["answer"], "probabilities": x.get("probabilities"),
                                  "confidence": x.get("confidence"), "probability_source": x.get("probability_source"),
                                  "label_is_argmax": None} for x in lines if not x.get("no_answer")}
    return score(case, answers)


def predictions_from_run(records, ledger, case_map):
    """One public line per finished row. Tokens and cost cover every attempt, including failed paid retries."""
    attempts = consolidate_attempts(ledger)
    by_case = {}
    for a in attempts:
        by_case.setdefault(a["case_id"], []).append(a)
    out = []
    for r in records:
        case = case_map[r["case_id"]]
        q = case["questions"][0]
        answer = (r.get("answers") or {}).get(q["id"])
        own = sorted(by_case.get(r["case_id"], []), key=lambda a: (a.get("started_at") or "", a["attempt_id"]))
        totals = attempt_totals(own)
        text = r.get("output_text") if r["status"] == "ok" else None
        # Native envelopes may contain request ids and provider routing. Publish only the
        # original typed answers; usage and resolved models have dedicated public fields.
        native = r.get("raw_response")
        if (r["status"] == "ok" and answer and answer.get("probability_source") == "native"
                and isinstance(native, dict) and isinstance(native.get("answers"), dict)):
            text = json.dumps({"answers": native["answers"]}, ensure_ascii=False)
        row = {"row_id": r["case_id"], "task": case["task"], "category": case["category"], "status": r["status"],
               "answer": answer["label"] if answer else None, "gold": q["gold"],
               "correct": bool(answer and answer["label"] == q["gold"]),
               "confidence": answer["probabilities"][answer["label"]] if answer and answer.get("probabilities") and answer.get("label") is not None else None,
               "probabilities": answer["probabilities"] if answer else None,
               "output_text": text[:MAX_OUTPUT_CHARS] if isinstance(text, str) else None,
               "error": public_error(r.get("error"), r["status"]) if r["status"] != "ok" else None,
               "latency_ms": r.get("duration_ms"), "image_required": bool(case.get("image_required")),
               "images_sent": r.get("images_sent", 0),
               "tokens": {k.removesuffix("_tokens"): totals["tokens"][k]
                          for k in ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens")},
               "cost_usd": totals["cost_usd"], "cost_basis": totals["cost_bases"],
               "attempts": [{"status": "incomplete" if a.get("event") == "started" else a.get("status"),
                             "error": public_error(a.get("error"), a.get("status")), "duration_ms": a.get("duration_ms"),
                             "cost_usd": a.get("cost_usd"), "cost_basis": a.get("cost_basis"),
                             "tokens": _tokens(a.get("usage"))} for a in own]}
        if corpus.selected()["name"] == "ldm-bench-v2":   # up to 10 questions per row, some with a written answer
            lines = question_lines(case, r)
            for key in ("answer", "gold", "confidence", "probabilities"):
                del row[key]
            row.update(questions=lines, correct=all(x["correct"] for x in lines))
        if r.get("images_resized"):
            row["images_resized"] = r["images_resized"]
        if own and all(a.get("decision_units") is not None for a in own):
            row["decision_units"] = sum(a["decision_units"] for a in own)
        if answer and answer.get("probability_source"):
            row["probability_source"] = answer["probability_source"]
        if isinstance(text, str) and len(text) > MAX_OUTPUT_CHARS:
            row["output_truncated"] = True
        out.append(row)
    return openai_compat.redact(out)


def records_from_predictions(predictions, run_id, case_map=None):
    """Rebuild scoring records and an attempt ledger from public predictions, so every published number can be
    recomputed from predictions.jsonl alone (version 2 rows also need the corpus, for the options and answers)."""
    records, events = [], []
    for p in predictions:
        if "questions" in p:
            scores = published_scores(case_map[p["row_id"]], p["questions"])
        else:
            scores = [{"question_id": "decision", "type": "choice", **score_answer(p["gold"], p["answer"], p.get("probabilities"))}]
        records.append({"run_id": run_id, "case_id": p["row_id"], "status": p["status"], "error": p.get("error"),
                        "duration_ms": p.get("latency_ms"), "scores": scores, "cost_usd": p.get("cost_usd"),
                        "tokens": p.get("tokens"), "attempt_count": len(p.get("attempts", [])),
                        "images_sent": p.get("images_sent", 0), "output_text": p.get("output_text")})
        for i, a in enumerate(p.get("attempts", [])):
            t = a.get("tokens") or {}
            events.append({"attempt_id": f"{p['row_id']}#{i}", "case_id": p["row_id"],
                           "event": "started" if a.get("status") == "incomplete" else "finished",
                           "status": a.get("status"), "cost_usd": a.get("cost_usd"), "cost_basis": a.get("cost_basis"),
                           "usage": {"input_tokens": t.get("input"), "output_tokens": t.get("output"),
                                     "cached_input_tokens": t.get("cached_input"),
                                     "reasoning_output_tokens": t.get("reasoning_output")}})
    return records, events


def scores_summary(metrics, manifest):
    tasks, categories = manifest.get("tasks", {}), manifest.get("categories", {})

    def rows(key, names):
        return [{"id": s["name"], "name": names.get(s["name"], {}).get("name", s["name"]),
                 **({"category": names[s["name"]].get("category")} if key == "task" and s["name"] in names else {}),
                 "rows": s["count"], "correct": s["correct"], "accuracy": s["accuracy"], "wilson95": s["wilson95"]}
                for s in metrics["slices"][key]]
    t = metrics["tokens"]
    return {"overall": {"rows": metrics["cases"], "correct": metrics["correct"], "accuracy": metrics["accuracy"],
                        "wilson95": metrics["accuracy_wilson95"], "errors": metrics["operational_errors"],
                        "macro_category_accuracy": metrics["macro_category_accuracy"],
                        "macro_task_f1": metrics["macro_task_f1"],
                        "task_equal_accuracy": metrics.get("accuracy_task_equal"),
                        "decision_score": metrics.get("decision_score")},
            "by_category": rows("category", categories), "by_task": rows("task", tasks),
            "by_source_kind": rows("source_kind", {}),
            **{f"by_{k.replace('.', '_')}": rows(k, {}) for k in XL_SLICES if k in metrics["slices"]},
            "calibration": {"brier": metrics["brier"], "log_loss": metrics["log_loss"],
                            "ece": metrics["reliability"]["ece"], "high_confidence_errors": metrics["high_confidence_errors"]},
            "abstention": {k: metrics.get(k) for k in ("escape_rows", "hallucination_rate", "abstention_rate",
                                                         "escape_gold_recall", "escape_gold_accuracy")},
            "ordinal": metrics.get("ordinal", {}),
            "cost": {"usd": metrics["cost_usd"], "coverage": metrics["cost_coverage"], "basis": metrics["cost_bases"],
                     "per_1000_rows_usd": metrics["cost_per_1000_cases_usd"],
                     "per_million_rows_usd": metrics.get("cost_per_million_rows_usd"),
                     "per_million_questions_usd": metrics.get("cost_per_million_questions_usd"),
                     "seconds_per_row_p50": metrics.get("seconds_per_row_p50")},
            "latency_ms": {k: metrics["latency_ms"][k] for k in ("p50", "p95", "p99", "mean")},
            "tokens": {"input": t["input_tokens"], "output": t["output_tokens"], "cached_input": t["cached_input_tokens"],
                       "reasoning_output": t["reasoning_output_tokens"], "coverage": t["input_tokens_coverage"]},
            "attempts": {k: metrics[k] for k in ("attempts", "retries", "attempt_errors", "incomplete_attempts")}}


def coverage(meta, records, corpus_rows):
    selected = meta["config"]["selected_case_ids"]
    errors = sum(r["status"] != "ok" for r in records)
    out = {"rows_in_corpus": corpus_rows, "rows_selected": len(selected), "rows_completed": len(records),
           "rows_ok": len(records) - errors, "rows_error": errors,
           "full": len(selected) == corpus_rows and len(records) == corpus_rows}
    if meta.get("selection"):
        out.update(sample=meta["selection"]["sample"], seed=meta["selection"]["seed"])
        if meta["selection"]["sample"] == "leaderboard":   # the version 2 leaderboard's own rows: a complete result
            out["leaderboard_sample"] = len(records) == len(selected)
    return out


def metadata_for(meta, records, cases, manifest, metrics, published_at=None):
    cfg = meta["config"]
    commits = [e.get("git", {}).get("commit") for e in meta.get("executions", [])]
    last_git = next((e.get("git") for e in reversed(meta.get("executions", [])) if e.get("git")), {}) or {}
    resolved = sorted({str(r["resolved_model"]) for r in records if r.get("resolved_model")})
    last = (meta.get("executions") or [{}])[-1]
    return {"schema_version": SCHEMA_VERSION, "suite": cfg["suite"],
            "model": {**meta.get("model", {"id": cfg["model_id"]}), "id": cfg["model_id"],
                      "provider": cfg["provider"], "api_model": cfg["api_model"], "resolved_models": resolved},
            "decision_pricing": meta.get("decision_pricing"),
            "request": cfg.get("request", {}), "pricing": meta.get("pricing"), "prompt_version": cfg["prompt_version"],
            "corpus": {"version": cfg.get("corpus_version"), "sha256": cfg["corpus_sha256"],
                       "current": cfg["corpus_sha256"] == manifest["sha256"]},
            "harness": {"version": meta.get("harness_version"), "git_commit": last_git.get("commit"),
                        "git_dirty": last_git.get("dirty"), "git_commits": sorted({c for c in commits if c})},
            "run": {"run_id": meta["id"], "status": meta["status"], "created_at": meta.get("created_at"),
                    "completed_at": meta.get("completed_at"), "published_at": published_at,
                    "executions": len(meta.get("executions", [])), "jobs": last.get("jobs"),
                    "timeout_seconds": last.get("timeout_seconds"), "max_attempts": last.get("max_attempts"),
                    "endpoint_id": cfg.get("endpoint_id"), "platform": meta.get("platform")},
            "coverage": coverage(meta, records, len(cases)),
            "totals": {"correct": metrics["correct"], "accuracy": metrics["accuracy"],
                       "wilson95": metrics["accuracy_wilson95"], "errors": metrics["operational_errors"],
                       "cost_usd": metrics["cost_usd"], "cost_coverage": metrics["cost_coverage"],
                       "input_tokens": metrics["tokens"]["input_tokens"],
                       "output_tokens": metrics["tokens"]["output_tokens"],
                       "latency_p50_ms": metrics["latency_ms"]["p50"]}}


def export_run(run_id, cases=None, manifest=None):
    """(metadata, predictions, metrics) for a local run, in the published format. Nothing is written."""
    cases = cases or corpus.load_cases()
    manifest = manifest or corpus.load_manifest()
    case_map = {c["id"]: c for c in cases}
    meta, records, ledger = load_run(run_id)
    if meta["config"]["corpus_sha256"] != manifest["sha256"]:
        raise ValueError(f"Run {run_id} used corpus {meta['config']['corpus_sha256'][:12]}, not the current "
                         f"{manifest['sha256'][:12]}; its rows cannot be scored against the current answers")
    if meta.get("decision_pricing"):
        if meta["config"]["provider"] != "sage" or any(case_map[r["case_id"]].get("assets") for r in records):
            raise ValueError("Audited decision pricing is only supported for text-only Sage runs")
        from .decision_pricing import apply
        ledger = apply(ledger, meta["decision_pricing"])
    predictions = predictions_from_run(records, ledger, case_map)
    rebuilt, events = records_from_predictions(predictions, run_id, case_map)
    metrics = summarize(rebuilt, case_map, events)
    return metadata_for(meta, records, cases, manifest, metrics), predictions, metrics


def _fmt(v, kind):
    if v is None:
        return "n/a"
    return {"pct": f"{v:.1%}", "usd": f"${v:.4f}", "ms": f"{v:.0f} ms"}[kind]


def model_readme(metadata, scores):
    m, o = metadata["model"], scores["overall"]
    lo, hi = o["wilson95"]
    lines = [f"# {m.get('label', m['id'])} on {metadata['suite']}", "",
             "Generated by `python3 -m ldm_bench publish`. Do not edit by hand.", "",
             f"- Model id: `{m['id']}` (provider `{m['provider']}`, model name sent: `{m['api_model']}`)",
             f"- Corpus: {metadata['corpus']['version']} (sha256 `{metadata['corpus']['sha256'][:16]}...`)",
             f"- Harness commit: `{metadata['harness']['git_commit'] or 'unknown'}`",
             f"- Run completed: {metadata['run']['completed_at']}", "",
             f"**Accuracy {_fmt(o['accuracy'], 'pct')}** ({o['correct']}/{o['rows']}; Wilson 95% "
             f"{_fmt(lo, 'pct')}-{_fmt(hi, 'pct')}). Rows with no valid answer: {o['errors']}.", "",
             f"Cost {_fmt(scores['cost']['usd'], 'usd')} (coverage {scores['cost']['coverage']:.0%}; "
             f"basis {', '.join(scores['cost']['basis'])}). Median latency {_fmt(scores['latency_ms']['p50'], 'ms')}.",
             "", "| Category | Correct | Accuracy | Wilson 95% |", "| --- | --- | --- | --- |"]
    for s in scores["by_category"]:
        lines.append(f"| {s['name']} | {s['correct']}/{s['rows']} | {_fmt(s['accuracy'], 'pct')} | "
                     f"{_fmt(s['wilson95'][0], 'pct')}-{_fmt(s['wilson95'][1], 'pct')} |")
    lines += ["", "| Task | Correct | Accuracy |", "| --- | --- | --- |"]
    for s in scores["by_task"]:
        lines.append(f"| {s['id']} {s['name']} | {s['correct']}/{s['rows']} | {_fmt(s['accuracy'], 'pct')} |")
    return "\n".join(lines) + "\n"


def index_of(predictions, case_map):
    """The public index (public_index.py) of published version 2 answers."""
    return public_index({"id": p["row_id"], "task": p["task"],
                         "status": p["status"] if p["status"] in ("ok", "unreadable") else "failed",
                         "scores": published_scores(case_map[p["row_id"]], p["questions"]) if p["status"] != "unreadable" else None}
                        for p in predictions)


def publish(run_id, force=False):
    cases, manifest = corpus.load_cases(), corpus.load_manifest()
    meta, records, _ = load_run(run_id)
    if meta["config"]["corpus_sha256"] != manifest["sha256"]:
        # Rows and answers may differ between corpus versions, so such a run cannot be scored; not even --force.
        raise ValueError(f"Refusing to publish {run_id}: it used corpus {meta['config']['corpus_sha256'][:12]}, "
                         f"not the current {manifest['sha256'][:12]}. Re-run the model on the current corpus.")
    problems = []
    if meta.get("status") not in ("completed", "completed_with_errors"):
        problems.append(f"its status is {meta.get('status')!r}, not completed")
    cov = coverage(meta, records, len(cases))
    if not cov["full"] and not cov.get("leaderboard_sample"):
        problems.append(f"it covers {cov['rows_completed']} of {cov['rows_in_corpus']} rows")
    if problems and not force:
        raise ValueError(f"Refusing to publish {run_id}: " + "; ".join(problems) + ". Use --force to publish anyway.")
    metadata, predictions, metrics = export_run(run_id, cases, manifest)
    metadata["run"]["published_at"] = utc()
    aggregate_only = manifest.get("split") == "private"
    if aggregate_only:
        # Spec item 10: private-split results publish aggregates only, never per-row predictions or row ids.
        metadata["aggregate_only"] = True
    if problems:
        metadata["published_with_warnings"] = problems
    scores = {"schema_version": SCHEMA_VERSION, "suite": metadata["suite"], "model_id": metadata["model"]["id"],
              "corpus_sha256": metadata["corpus"]["sha256"], **scores_summary(metrics, manifest)}
    if manifest.get("suite") == "ldm-bench-v2":
        scores["public_index"] = index_of(predictions, {c["id"]: c for c in cases})
    suite_dir = results_dir() / metadata["suite"]
    target = suite_dir / metadata["model"]["id"]
    staging = suite_dir / f".{metadata['model']['id']}.tmp"
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    write_json(staging / "metadata.json", metadata)
    write_json(staging / "scores.json", scores)
    if not aggregate_only:
        write_predictions(staging / PREDICTIONS, predictions)
    (staging / "README.md").write_text(model_readme(metadata, scores))
    shutil.rmtree(target, ignore_errors=True)
    staging.replace(target)
    board = write_leaderboard(metadata["suite"])
    return {"published": str(target.relative_to(corpus.ROOT)), "rows": len(predictions),
            "accuracy": metrics["accuracy"], "leaderboard_models": len(board["models"]),
            "warnings": problems}


def load_published(suite):
    """[(metadata, predictions, scores)] for every model in results/<suite>/."""
    out = []
    folder = results_dir() / suite
    if not folder.is_dir():
        return out
    for model_dir in sorted(p for p in folder.iterdir() if p.is_dir() and not p.name.startswith(".")):
        meta_path = model_dir / "metadata.json"
        if not meta_path.exists():
            continue
        metadata = json.loads(meta_path.read_text())
        predictions = read_predictions(model_dir)
        scores_path = model_dir / "scores.json"
        scores = json.loads(scores_path.read_text()) if scores_path.exists() else None
        out.append((metadata, predictions, scores))
    return out


def leaderboard(suite, published=None, manifest=None):
    manifest = manifest or corpus.load_manifest()
    published = load_published(suite) if published is None else published
    rows = []
    for metadata, _, scores in published:
        if scores is None:
            continue
        m, o = metadata["model"], scores["overall"]
        rows.append({"model_id": m["id"], "label": m.get("label"), "vendor": m.get("vendor"),
                     "provider": m.get("provider"), "api_model": m.get("api_model"),
                     "accuracy": o["accuracy"], "wilson95": o["wilson95"], "correct": o["correct"], "rows": o["rows"],
                     "errors": o["errors"], "cost_usd": scores["cost"]["usd"], "cost_coverage": scores["cost"]["coverage"],
                     "cost_per_1000_rows_usd": scores["cost"]["per_1000_rows_usd"],
                     "latency_p50_ms": scores["latency_ms"]["p50"],
                     "corpus_current": metadata["corpus"]["sha256"] == manifest["sha256"],
                     "full_coverage": metadata["coverage"]["full"], "completed_at": metadata["run"]["completed_at"]})
    rows.sort(key=lambda r: (-(r["accuracy"] or 0), r["model_id"]))
    return {"schema_version": SCHEMA_VERSION, "suite": suite, "corpus_version": manifest.get("version"),
            "corpus_sha256": manifest["sha256"],
            "note": "Sorted by accuracy. Overlapping Wilson intervals mean the order is not a reliable ranking.",
            "models": rows}


def write_leaderboard(suite):
    board = leaderboard(suite)
    folder = results_dir() / suite
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "leaderboard.json", board)
    lines = [f"# LDM Decision Bench leaderboard ({suite})", "",
             "Generated by `python3 -m ldm_bench publish`. Do not edit by hand. " + board["note"], "",
             "| Model | Provider | Accuracy | Wilson 95% | No answer | Cost per 1k rows | Median latency |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in board["models"]:
        flag = "" if r["corpus_current"] and r["full_coverage"] else " (older corpus)" if not r["corpus_current"] else " (sample)"
        lines.append(f"| {r['label']}{flag} | {r['provider']} | {_fmt(r['accuracy'], 'pct')} | "
                     f"{_fmt(r['wilson95'][0], 'pct')}-{_fmt(r['wilson95'][1], 'pct')} | {r['errors']} | "
                     f"{_fmt(r['cost_per_1000_rows_usd'], 'usd')} | {_fmt(r['latency_p50_ms'], 'ms')} |")
    if not board["models"]:
        lines.append("| (no published results yet) | | | | | | |")
    (folder / "leaderboard.md").write_text("\n".join(lines) + "\n")
    return board


def _same_scores(expected, actual):
    """Ignore floating-point rounding across Python versions, not changed counts or structure."""
    if isinstance(expected, float):
        return (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                and math.isfinite(expected) and math.isfinite(actual)
                and math.isclose(expected, actual, rel_tol=1e-12, abs_tol=1e-12))
    if isinstance(expected, dict):
        return (isinstance(actual, dict) and expected.keys() == actual.keys()
                and all(_same_scores(value, actual[key]) for key, value in expected.items()))
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(expected) == len(actual)
                and all(_same_scores(a, b) for a, b in zip(expected, actual)))
    return type(expected) is type(actual) and expected == actual


def check_published(cases, manifest):
    """Consistency checks for committed results (run by `validate` and CI). Returns a list of problems."""
    problems = []
    case_map = {c["id"]: c for c in cases}
    suite = manifest.get("suite")
    for metadata, predictions, scores in load_published(suite):
        where = f"results/{suite}/{metadata.get('model', {}).get('id')}"
        if metadata.get("corpus", {}).get("sha256") != manifest["sha256"]:
            problems.append(f"{where}: published on corpus {metadata.get('corpus', {}).get('sha256', '')[:12]}, "
                            "not the current one")
            continue
        model_dir = results_dir() / suite / str(metadata.get("model", {}).get("id"))
        for f in sorted(model_dir.iterdir()) if model_dir.is_dir() else []:
            if f.is_file() and f.stat().st_size > MAX_FILE_BYTES:
                problems.append(f"{where}: {f.name} is {f.stat().st_size / 1e6:.0f} MB; GitHub refuses large files, "
                                f"so every published file must stay under {MAX_FILE_BYTES // 10**6} MB")
        if metadata.get("aggregate_only"):
            if prediction_files(results_dir() / suite / metadata["model"]["id"]):
                problems.append(f"{where}: an aggregate-only (private) result must not publish predictions")
            continue
        seen = set()
        for p in predictions:
            c = case_map.get(p.get("row_id"))
            if c is None:
                problems.append(f"{where}: unknown row {p.get('row_id')}")
                continue
            if p["row_id"] in seen:
                problems.append(f"{where}: duplicate row {p['row_id']}")
            seen.add(p["row_id"])
            if "questions" in p:
                if [(x["question_id"], x["gold"]) for x in p["questions"]] != [(q["id"], q["gold"]) for q in c["questions"]]:
                    problems.append(f"{where}: {p['row_id']} questions or answers differ from the corpus")
                elif [x["correct"] for x in p["questions"]] != [s["correct"] for s in published_scores(c, p["questions"])]:
                    problems.append(f"{where}: {p['row_id']} correct flag is inconsistent")
                continue
            q = c["questions"][0]
            if p.get("gold") != q["gold"]:
                problems.append(f"{where}: {p['row_id']} gold differs from the corpus")
            exact = q.get("type") == "exact"
            if not exact and p.get("answer") is not None and p["answer"] not in q["options"]:
                problems.append(f"{where}: {p['row_id']} answer is not an option")
            if exact:
                from .scoring import exact_correct
                ok = p.get("answer") is not None and exact_correct(q["gold"], p["answer"], q["answer_format"], q.get("gold_any"))
            else:
                ok = p.get("answer") is not None and p.get("answer") in q.get("gold_any", [q["gold"]])
            if bool(p.get("correct")) != ok:
                problems.append(f"{where}: {p['row_id']} correct flag is inconsistent")
        if scores is None:
            problems.append(f"{where}: scores.json is missing")
            continue
        records, events = records_from_predictions([p for p in predictions if p["row_id"] in case_map],
                                                   metadata["run"]["run_id"], case_map)
        expected = scores_summary(summarize(records, case_map, events), manifest)
        if (not _same_scores(expected["overall"], scores.get("overall"))
                or not _same_scores(expected["by_task"], scores.get("by_task"))
                or "public_index" in scores and not _same_scores(index_of(predictions, case_map), scores["public_index"])):
            problems.append(f"{where}: scores.json does not match the published predictions")
    return problems
