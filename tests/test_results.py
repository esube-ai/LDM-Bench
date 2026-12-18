"""End to end against a local fake endpoint: run, publish to results/ and validate."""
import argparse
import gzip
import json
import time
import unittest
from unittest.mock import patch

from ldm_bench import __main__ as cli
from ldm_bench import results, runner
from ldm_bench.corpus import load_cases, load_manifest

import fixtures
from fake_server import FakeEndpoint


def run_args(**kw):
    base = dict(model="fake-model", run_id=None, api_model=None, jobs=2, timeout=5, max_attempts=2, limit=None,
                ids=None, retry_errors=False)
    base.update(kw)
    return argparse.Namespace(**base)


class PublishFlow(unittest.TestCase):
    def setUp(self):
        self.server = FakeEndpoint(fail_first=1).__enter__()
        self.repo = fixtures.repo({"LDM_BENCH_BASE_URL": self.server.url,
                                   "LDM_BENCH_API_KEY": fixtures.FAKE_KEY})
        self.root = self.repo.__enter__()
        self.sleep = patch.object(runner.time, "sleep")
        self.sleep.start()

    def tearDown(self):
        self.sleep.stop()
        self.repo.__exit__(None, None, None)
        self.server.__exit__(None, None, None)

    def test_run_publish_validate(self):
        meta = runner.run(run_args(jobs=1))
        run_id = meta["id"]
        self.assertEqual(meta["status"], "completed")
        out = results.publish(run_id)
        folder = self.root / "results/mini/fake-model"
        self.assertEqual(out["rows"], 3)
        self.assertEqual(sorted(p.name for p in folder.iterdir()),
                         ["README.md", "metadata.json", "predictions.jsonl.gz", "scores.json"])
        metadata = json.loads((folder / "metadata.json").read_text())
        predictions = results.read_predictions(folder)
        scores = json.loads((folder / "scores.json").read_text())
        # The fake answers the first option in presentation order, which is "b" for every row.
        self.assertEqual([(p["row_id"], p["answer"], p["gold"], p["correct"]) for p in predictions],
                         [("r1", "b", "a", False), ("r2", "b", "b", True), ("r3", "b", "a", False)])
        first = predictions[0]
        self.assertEqual([a["status"] for a in first["attempts"]], ["429", "ok"])  # the retry is kept
        self.assertEqual(first["tokens"]["input"], 100)
        self.assertAlmostEqual(first["cost_usd"], .0005)
        self.assertIsNotNone(first["output_text"])
        self.assertAlmostEqual(first["confidence"], .8)
        self.assertEqual(scores["overall"]["correct"], 1)
        self.assertEqual(scores["overall"]["rows"], 3)
        self.assertEqual([c["id"] for c in scores["by_category"]], ["alpha", "beta"])
        self.assertEqual(scores["by_category"][0]["name"], "Alpha")
        self.assertEqual(len(scores["overall"]["wilson95"]), 2)
        self.assertEqual(metadata["model"]["api_model"], "fake/model-1")
        self.assertEqual(metadata["corpus"]["sha256"], load_manifest()["sha256"])
        self.assertTrue(metadata["coverage"]["full"])
        self.assertTrue(metadata["run"]["endpoint_id"].startswith("endpoint-"))
        published = "".join(gzip.decompress(p.read_bytes()).decode() if p.suffix == ".gz" else p.read_text()
                            for p in folder.iterdir())
        for secret in (fixtures.FAKE_KEY, "127.0.0.1", self.server.url, "chatcmpl-1", "internal-deployment", str(self.root)):
            self.assertNotIn(secret, published)
        board = json.loads((self.root / "results/mini/leaderboard.json").read_text())
        self.assertEqual([m["model_id"] for m in board["models"]], ["fake-model"])
        self.assertTrue((self.root / "results/mini/leaderboard.md").exists())
        self.assertEqual(results.check_published(load_cases(), load_manifest()), [])

        # Tampering with a published answer is caught by validate.
        predictions[0]["correct"] = True
        results.write_predictions(folder / results.PREDICTIONS, predictions)
        self.assertTrue(results.check_published(load_cases(), load_manifest()))
        predictions[0]["correct"] = False

        # Older results stored plain predictions.jsonl; they are still read and checked.
        (folder / results.PREDICTIONS).unlink()
        (folder / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in predictions))
        self.assertEqual(results.check_published(load_cases(), load_manifest()), [])
        (folder / "predictions.jsonl").unlink()
        results.write_predictions(folder / results.PREDICTIONS, predictions)

        # Every published file must stay committable on GitHub.
        with patch.object(results, "MAX_FILE_BYTES", 100):
            problems = results.check_published(load_cases(), load_manifest())
        self.assertTrue(any("predictions.jsonl.gz" in p and "GitHub" in p for p in problems), problems)

    def test_compressed_predictions_are_byte_identical_for_the_same_rows(self):
        rows = [{"row_id": "r1", "answer": "a"}, {"row_id": "r2", "answer": None}]
        a, b = self.root / "a.jsonl.gz", self.root / "b.jsonl.gz"
        results.write_predictions(a, rows)
        time.sleep(1.1)
        results.write_predictions(b, rows)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        folder = self.root / "pred-folder"
        folder.mkdir()
        results.write_predictions(folder / results.PREDICTIONS, rows)
        self.assertEqual(results.read_predictions(folder), rows)

    def test_publish_refuses_partial_runs_unless_forced_and_replaces_previous(self):
        partial = runner.run(run_args(limit=2))
        with self.assertRaises(ValueError) as cm:
            results.publish(partial["id"])
        self.assertIn("2 of 3", str(cm.exception))
        out = results.publish(partial["id"], force=True)
        self.assertTrue(out["warnings"])
        full = runner.run(run_args())
        results.publish(full["id"])
        metadata = json.loads((self.root / "results/mini/fake-model/metadata.json").read_text())
        self.assertEqual(metadata["run"]["run_id"], full["id"])
        self.assertNotIn("published_with_warnings", metadata)

    def test_publish_refuses_other_corpus_even_with_force(self):
        meta = runner.run(run_args())
        path = self.root / "runs" / meta["id"] / "run.json"
        stored = json.loads(path.read_text())
        stored["config"]["corpus_sha256"] = "0" * 64
        path.write_text(json.dumps(stored))
        for force in (False, True):
            with self.assertRaises(ValueError):
                results.publish(meta["id"], force=force)

    def test_publish_refuses_running_status(self):
        meta = runner.run(run_args())
        path = self.root / "runs" / meta["id"] / "run.json"
        stored = json.loads(path.read_text())
        stored["status"] = "running"
        path.write_text(json.dumps(stored))
        with self.assertRaises(ValueError):
            results.publish(meta["id"])

    def test_cli_models_remote_prints_ids_only(self):
        with patch("builtins.print") as printed:
            self.assertEqual(cli.main(["models", "--remote"]), 0)
        self.assertEqual([c.args[0] for c in printed.call_args_list], ["fake/model-1", "fake/model-2"])
        self.assertFalse((self.root / "config/gateway-inventory.json").exists())


if __name__ == "__main__":
    unittest.main()
