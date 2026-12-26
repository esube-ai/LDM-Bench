"""Version 2 rows end to end: several questions, written answers, media a model cannot take, the leaderboard sample."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fixtures  # noqa: E402
from ldm_bench import adapters, corpus, results, runner  # noqa: E402
from test_results import run_args  # noqa: E402


def exact(ident, gold):
    return {"id": ident, "type": "exact", "ask": "How many?", "instructions": "A number.", "answer_format": "number",
            "gold": gold, "rationale": "Counted."}


def rows():
    steps = fixtures.row("s1", "T-1", "alpha", "a")
    second = {**copy.deepcopy(steps["questions"][0]), "id": "second", "gold": "b", "gold_any": ["a", "b"]}
    steps["questions"] += [second, exact("count", "4")]
    written = fixtures.row("w1", "T-1", "alpha", "a")
    written["questions"] = [exact("count", "7")]
    sound = {**fixtures.row("x1", "T-2", "beta", "a"), "modality": "audio"}
    return [steps, written, sound]


def answer(case):
    """First option, 0.8; 4 for every written answer."""
    out = {}
    for q in case["questions"]:
        if q["type"] == "exact":
            out[q["id"]] = {"answer": "4", "confidence": 0.9, "decline": False}
        else:
            o = list(q["options"])
            out[q["id"]] = {"label": o[0], "choice": o[0], "probabilities": {o[0]: 0.8, o[1]: 0.2}}
    return {"answers": out}


class V2Publish(unittest.TestCase):
    def setUp(self):
        self.repo = fixtures.repo({"LDM_BENCH_BASE_URL": "http://127.0.0.1:9/v1", "LDM_BENCH_API_KEY": fixtures.FAKE_KEY,
                                   "TYPESAFE_API_KEY": fixtures.FAKE_KEY}, rows=rows())
        self.root = self.repo.__enter__()
        path = self.root / "data/ldm/public/manifest.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "corpus": "ldm-bench-v2", "suite": "ldm-bench-v2"}))
        corpus.select_corpus("ldm-bench-v2")
        self.sent = []

        def send(model, case, timeout, api_model=None):
            self.sent.append([q["id"] for q in case["questions"]])
            native = model["provider"] == "typesafe"
            return {"response": answer(case), "source": "native" if native else "verbalized", "output_text": "{}",
                    "usage": {"input_tokens": 10, "output_tokens": 2}, "cost_usd": 0.001, "cost_basis": "provider_reported",
                    "resolved_model": "m", "payload": {}, "raw": {}}
        self.patch = patch.object(adapters, "send", send)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.repo.__exit__(None, None, None)
        corpus.select_corpus(None)

    def publish(self, model, **kw):
        meta = runner.run(run_args(model=model, jobs=1, **kw))
        results.publish(meta["id"])
        folder = self.root / "results/ldm-bench-v2" / model
        return folder, {p["row_id"]: p for p in results.read_predictions(folder)}, json.loads((folder / "scores.json").read_text())

    def test_language_model(self):
        folder, rows_, scores = self.publish("fake-model")
        self.assertEqual(self.sent, [["decision", "second", "count"], ["count"]])   # the sound row is not sent
        steps = {q["question_id"]: q for q in rows_["s1"]["questions"]}
        self.assertEqual((steps["second"]["answer"], steps["second"]["correct"]), ("a", True))   # any optimal action
        self.assertTrue(steps["count"]["correct"])
        self.assertFalse(rows_["w1"]["correct"])
        self.assertEqual(rows_["x1"]["status"], "unreadable")
        self.assertEqual(scores["overall"]["rows"], 3)
        self.assertIn("public_index", scores)
        cases, manifest = corpus.load_cases(), corpus.load_manifest()
        self.assertEqual(results.check_published(cases, manifest), [])
        changed = list(rows_.values())
        changed[1]["questions"][0]["correct"] = True
        results.write_predictions(folder / results.PREDICTIONS, changed)
        self.assertTrue(results.check_published(cases, manifest))

    def test_decision_model_declines_written_answers(self):
        _, rows_, _ = self.publish("fake-typesafe")
        self.assertEqual(self.sent, [["decision", "second"]])   # nothing to choose from in w1
        self.assertIsNone(rows_["w1"]["questions"][0]["answer"])
        self.assertNotIn("no_answer", rows_["w1"]["questions"][0])
        self.assertEqual(rows_["w1"]["cost_usd"], 0.0)
        self.assertEqual(results.check_published(corpus.load_cases(), corpus.load_manifest()), [])

    def test_leaderboard_sample(self):
        ids = ["s1", "x1"]
        (self.root / "data/ldm/public/leaderboard-rows.json").write_text(json.dumps(
            {"ids": ids, "sha256_ids": hashlib.sha256("\n".join(ids).encode()).hexdigest()}))
        folder, rows_, _ = self.publish("fake-model", sample="leaderboard")   # complete without --force
        self.assertEqual(sorted(rows_), ids)
        self.assertTrue(json.loads((folder / "metadata.json").read_text())["coverage"]["leaderboard_sample"])

    def test_other_version_is_refused(self):
        corpus.select_corpus("ldm-bench-v1")
        with self.assertRaisesRegex(ValueError, "ldm-bench-v2"):
            corpus.load_cases()


if __name__ == "__main__":
    unittest.main()
