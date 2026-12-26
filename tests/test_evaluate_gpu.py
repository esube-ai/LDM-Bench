"""The GPU route on this machine: the real job file with a stand-in for the model, then scoring. No GPU, no network."""
import gzip, json, tempfile, threading, time, unittest
from pathlib import Path
from unittest import mock

from ldm_bench.evaluate import registry, requests as Q
from ldm_bench.evaluate.gpu import cloud, engines, job
from ldm_bench.evaluate.rules import CannotRead, TooLong

QUESTION = {"id": "decision", "type": "choice", "ask": "What now?", "instructions": "Follow the light.", "options": {"stop": "", "go": ""}, "option_order": ["stop", "go"], "gold": "stop", "rationale": "SECRET"}


def row(i, **k): return {"id": f"row-{i}", "task": "T-1", "modality": "text", "difficulty": {"tier": "easy"}, "state": {"note": f"The light is red, says {i}."}, "assets": [], "schema": "xl-row-1", "questions": [QUESTION], **k}


class Model:
    """Loads once, and answers or fails by the text of the case."""
    def __init__(self, wrong=()): self.loads, self.asked, self.wrong = 0, [], dict(wrong)
    def __call__(self): self.loads += 1; return self.ask, 2
    def ask(self, b):
        t = json.dumps(b); self.asked.append(t)
        for w, z in self.wrong.items():
            if w in t: raise z
        return {"answers": {i: {"choice": list(q["criteria"])[0], "probabilities": {k: 1 - .1 * (len(q["criteria"]) - 1) if n == 0 else .1 for n, k in enumerate(q["criteria"])}} for i, q in b["questions"].items()}, "usage": {"input_tokens": 9}}


class Job(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()); self.T = [("public", row(i)) for i in range(20)] + [("private", row(100 + i)) for i in range(5)] + [("public", row(50, modality="image"))]
        with mock.patch.object(Q, "media", lambda *a: [{"type": "image_url", "image_url": {"url": "data:,"}}] if a[2]["modality"] == "image" else []):
            for sp in ("public", "private"): cloud.pack(self.d, self.T, self.d / "pack", sp, quick={"row-1", "row-2"})

    def go(self, model, *more, name="kev-27b", late=False, hand=None):
        out = self.d / "out" / name; out.mkdir(parents=True, exist_ok=True); L = self.d / "late"; L.mkdir(exist_ok=True); p = self.d / "pack"; [f.unlink() for f in Path("/tmp").glob("full-*") if f.name == f"full-{name}"]

        def steer():
            for _ in range(200):
                time.sleep(.05); R = [json.loads(l) for l in (out / "status.jsonl").read_text().split("\n") if l] if (out / "status.jsonl").exists() else []
                if late and R and cloud.locked(R) and not (L / "ready").exists():
                    cloud.slim([registry.model(name)], p / "private.jsonl.gz", L / "private.jsonl.gz"); (L / "ready").write_text(hand or cloud.checksum(L / "private.jsonl.gz")); return
        t = threading.Thread(target=steer if late else lambda: None); t.start()
        with mock.patch.object(job, "said", lambda *c: ""): r = job.main([name, "--pack", str(p / "public.jsonl.gz"), "--out", str(out), "--hours", "1", "--wait", ".05", *more, *(["--late", str(L)] if late else [])], engine=model)
        t.join(); return r, [y for f in sorted(out.glob("replies-*.gz")) for y in cloud.replies(f)], out

    def test_pack_holds_no_answers(self):
        t = gzip.open(self.d / "pack/public.jsonl.gz", "rt").read(); self.assertNotIn("SECRET", t); self.assertNotIn("row-", t); self.assertNotIn("gold", t); self.assertEqual(json.loads((self.d / "pack/counts.json").read_text()), {"public": {"": 20, "image": 1}, "private": {"": 5}})

    def test_whole_run_and_scores(self):
        (self.d / "out/kev-27b").mkdir(parents=True); (self.d / "out/kev-27b/go").touch(); m = Model({"says 3.": TooLong("9 tokens"), "says 4.": CannotRead("no")}); r, Y, out = self.go(m, "--trial", str(self.d / "pack/trial.jsonl.gz"), "--speed", str(self.d / "pack/speed.jsonl.gz"), late=True)
        self.assertEqual((r, m.loads), (0, 1)); full = [y for f in out.glob("replies-*.gz") for y in cloud.replies(f)]; self.assertEqual(len(full), 25); self.assertEqual(len([y for f in out.glob("replies.speed-*.gz") for y in cloud.replies(f)]), 2)
        C, missing, usd = cloud.collect(registry.model("kev-27b"), self.T, out, self.d / "runs"); self.assertEqual((C, missing), ({"public ok": 18, "public too long": 1, "public unreadable": 2, "private ok": 5}, 0)); L = [json.loads(l) for l in (self.d / "runs/kev-27b.jsonl").read_text().split("\n") if l]; self.assertEqual(len(L), 26); self.assertTrue(all(x["scores"] for x in L if x["status"] == "ok"))

    def test_no_go_no_run(self): r, Y, _ = self.go(Model(), "--trial", str(self.d / "pack/trial.jsonl.gz")); self.assertEqual(r, 1); self.assertLess(len(Y), 20)
    def test_damaged_private_pack_is_not_asked(self): m = Model(); r, Y, _ = self.go(m, late=True, hand="0" * 64); self.assertEqual((r, len(Y)), (1, 20)); self.assertNotIn("says 10", "".join(a for a in m.asked if "says 10." not in a and "says 100" in a))
    def test_a_second_start_goes_on(self): self.go(Model()); m = Model(); r, Y, _ = self.go(m); self.assertEqual((r, len(Y)), (0, 20)); self.assertFalse([a for a in m.asked if "The light" in a])
    def test_parts_share_a_run(self):
        """Three machines ask every case once, and none that the stopped machine answered; each keeps its trial apart."""
        old = self.d / "out/old"; old.mkdir(parents=True); K = [z["key"] for z in map(json.loads, gzip.open(self.d / "pack/public.jsonl.gz", "rt")) if not z["needs"]]; gzip.open(old / "replies-1-00000.jsonl.gz", "wt").writelines(json.dumps({"key": k, "status": "ok"}) + "\n" for k in K[:6]); seen = []
        for i in "123":
            out = self.d / "out/kev-27b"; out.mkdir(exist_ok=True); (out / "go").touch(); r, Y, out = self.go(Model(), "--trial", str(self.d / "pack/trial.jsonl.gz"), "--part", f"{i}/3", "--done", str(old)); seen += [y["key"] for y in Y]; self.assertEqual(r, 0); self.assertTrue(list(out.glob("replies.trial-*"))); out.rename(self.d / f"out/part{i}")
        self.assertEqual(sorted(seen), sorted(K[6:])); C, missing, usd = cloud.collect(registry.model("kev-27b"), [x for x in self.T if x[0] == "public"], [self.d / f"out/part{i}" for i in "123"], self.d / "runs", partial=True); self.assertEqual((C["public ok"], missing), (14, 6))

    def test_failures(self): r, Y, _ = self.go(Model({"The light": ValueError("bug")})); self.assertEqual(r, 1); self.assertEqual({y["status"] for y in Y}, {"failed"})
    def test_private_needs_the_lock(self):
        with self.assertRaises(AssertionError): cloud.hand_over([registry.model("kev-27b")], {"kev-27b": [{"stage": "loaded"}, {"stage": "loading"}]}, self.d / "pack/private.jsonl.gz")

    def test_slim(self):
        f = self.d / "s.gz"; self.assertEqual(cloud.slim([registry.model("kev-27b")], self.d / "pack/public.jsonl.gz", f), 20); self.assertEqual(cloud.slim([registry.model("glide-27b")], self.d / "pack/public.jsonl.gz", f), 21)

    def test_the_wipe_runs_to_its_end(self):
        """The wipe once ended its own shell: its `pkill -f` matched the line that held it, so nothing after it ran and every job closed with status 1."""
        import subprocess
        self.assertIn("rm -rf /work ~/.cache /tmp/* /root/.cache", cloud.CLEAN)
        harmless = cloud.CLEAN.replace("rm -rf /work ~/.cache /tmp/* /root/.cache", "echo deleted").replace("lide.server", "lide-test-only.server").replace("ev.serve", "ev-test-only.serve")
        r = subprocess.run(["bash", "-c", harmless + "echo ran; exit 0"], capture_output=True, text=True, timeout=30)
        self.assertEqual((r.returncode, r.stdout.split()), (0, ["ran", "deleted", "wiped"]))

    def test_pack_for_one_text_model_needs_no_media(self):
        """A pack made for a model that reads only text holds the same lines as the slim copy of the whole pack, and never opens a media file."""
        f = self.d / "s.gz"; cloud.slim([registry.model("gliner2.5-decide")], self.d / "pack/public.jsonl.gz", f)
        with mock.patch.object(Q, "media", lambda *a: self.fail("a media file was opened")):
            self.assertEqual(cloud.pack(self.d, self.T, self.d / "own", "public", quick={"row-1", "row-2"}, models=[registry.model("gliner2.5-decide")]), {"": 20})
        self.assertEqual(gzip.open(self.d / "own/public.jsonl.gz", "rt").read(), gzip.open(f, "rt").read()); self.assertEqual(len(gzip.open(self.d / "own/speed.jsonl.gz", "rt").readlines()), 2)


class Settings(unittest.TestCase):
    def test_every_gpu_model_has_an_engine(self): self.assertEqual({n for n, m in registry.load()["models"].items() if m["route"] == "gpu"}, set(engines.ENGINES))
    def test_commands(self):
        c = cloud.command([registry.model("laya"), registry.model("gliner2.5-decide")], 4, True); self.assertIn("--share 2", c); self.assertIn("--late /late", c); self.assertNotIn("HF_TOKEN", c)
        with self.assertRaises(AssertionError): cloud.command([registry.model("laya"), registry.model("kev-27b")], 4, True)


if __name__ == "__main__": unittest.main()
