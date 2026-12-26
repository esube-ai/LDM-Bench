"""Cases written out as files for a model reached through an app, and its answers read back: the same request, the same reader, the same scores. Nothing leaves this machine."""
import base64, gzip, json, tempfile, unittest
from pathlib import Path

from ldm_bench.evaluate import handover as H, registry, requests as Q

ROW = {"id": "x-1", "task": "T-1", "modality": "text", "difficulty": {"tier": "easy"}, "state": {"note": "The light is red."}, "assets": [], "schema": "xl-row-1",
       "questions": [{"id": "decision", "type": "choice", "ask": "What now?", "instructions": "Follow the light.", "options": {"stop": "", "go": ""}, "option_order": ["stop", "go"], "gold": "stop", "rationale": ""}]}
GOOD = json.dumps({"answers": {"decision": {"label": "stop", "probabilities": {"stop": .9, "go": .1}}}})


class Handover(unittest.TestCase):
    def setUp(self): self.m = registry.model("claude-opus-5.6"); self.T = [("public", {**ROW, "id": f"x-{i}"}) for i in range(5)]; self.d = Path(tempfile.mkdtemp()); self.key = self.d / "elsewhere" / "key.json"

    def write(self): return H.write(self.m, self.T, self.d, self.d / "shared", self.key, "s")

    def test_files_hold_the_request_and_no_answer(self):
        n, pictures, size = self.write(); self.assertEqual((n, pictures), (5, 0)); order = json.loads((self.d / "shared/order.json").read_text()); self.assertEqual(len(order), 5)
        b = Q.chat(self.d, self.m, "public", self.T[0][1], self.m["limits"][0]); c = json.loads((self.d / "shared/cases" / order[0] / "case.json").read_text())
        self.assertEqual(c["instructions"], b["messages"][0]["content"]); self.assertEqual(c["parts"], [{"text": b["messages"][1]["content"]}])   # word for word what the API request carries
        everything = "".join(p.read_text() for p in (self.d / "shared").rglob("*") if p.is_file())
        for secret in ("x-0", "x-4", '"gold"', "rationale", "T-1"): self.assertNotIn(secret, everything)   # no row id, no answer key, no task name
        K = json.loads(self.key.read_text()); self.assertEqual([K[o]["id"] for o in order], [f"x-{i}" for i in range(5)]); self.assertNotIn("shared", str(self.key.parent))
        self.assertEqual(self.write()[0], 5); self.assertEqual(json.loads((self.d / "shared/order.json").read_text()), order)   # written again: the same numbers

    def test_a_picture_becomes_a_file(self):
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="); (self.d / "v2-public/a").mkdir(parents=True); (self.d / "v2-public/a/p.png").write_bytes(png)
        self.T = [("public", {**ROW, "modality": "image", "assets": [{"path": "a/p.png", "mime_type": "image/png"}]})]; n, pictures, _ = self.write(); self.assertEqual((n, pictures), (1, 1))
        o = json.loads((self.d / "shared/order.json").read_text())[0]; c = json.loads((self.d / "shared/cases" / o / "case.json").read_text()); self.assertEqual(c["parts"][-1], {"picture": "1.png"}); self.assertEqual((self.d / "shared/cases" / o / "1.png").read_bytes(), png)

    def test_answers_come_back_scored_like_api_replies(self):
        self.write(); order = json.loads((self.d / "shared/order.json").read_text()); A = self.d / "shared/answers" / self.m["name"]; A.mkdir(parents=True)
        (A / f"{order[0]}.json").write_text(GOOD); (A / f"{order[1]}.json").write_text("Here is my answer:\n```json\n" + GOOD + "\n```")   # prose around the JSON is read as on the API
        (A / f"{order[2]}.json").write_text("I cannot tell."); (A / f"{order[3]}.json").write_text("no"); (A / f"{order[3]}.2.json").write_text(GOOD)   # a second answer after an unusable first
        out = self.d / "run"; c = H.read(self.m, self.T, self.d / "shared", self.key, out); self.assertEqual(c, {"ok": 3, "failed": 0, "to ask again": 1, "left unanswered": 0, "not asked": 1, "kept from before": 0})
        L = [json.loads(l) for l in (out / f"{self.m['name']}.jsonl").read_text().split("\n") if l]; self.assertEqual([x["id"] for x in L], ["x-0", "x-1", "x-3"]); self.assertEqual({x["status"] for x in L}, {"ok"})
        for x in L: self.assertTrue(x["scores"][0]["correct"]); self.assertIsNone(x["usd"]); self.assertIsNone(x["secs"]); self.assertEqual((x["host"], x["effort"]), ("app", "low"))
        self.assertEqual(L[2]["tries"], 2); self.assertEqual(json.loads((out / f"{self.m['name']}.again.json").read_text()), [order[2]])
        c = H.read(self.m, self.T, self.d / "shared", self.key, out, final=True); self.assertEqual(c, {"ok": 0, "failed": 1, "to ask again": 0, "left unanswered": 0, "not asked": 1, "kept from before": 3})   # still unusable at the end: failed, and scored 0
        L = [json.loads(l) for l in (out / f"{self.m['name']}.jsonl").read_text().split("\n") if l]; self.assertEqual((L[-1]["id"], L[-1]["status"], L[-1]["scores"][0]["correct"]), ("x-2", "failed", False)); self.assertEqual(len(L), 4)   # the case never asked is not recorded
        self.assertEqual(len(gzip.open(out / f"{self.m['name']}.raw.jsonl.gz").read().splitlines()), 5)

    def test_portions_and_a_case_left_without_an_answer(self):
        H.write(self.m, self.T, self.d, self.d / "shared", self.key, "s", portion=2, place="/somewhere/else/"); S = self.d / "shared"; order = json.loads((S / "order.json").read_text())
        P = json.loads((S / "portions.json").read_text()); self.assertEqual(list(P.values()), [order[:2], order[2:4], order[4:]]); self.assertEqual(json.loads((S / "portions/p0002.json").read_text()), order[2:4]); self.assertEqual(json.loads((S / "portions/single" / f"{order[3]}.json").read_text()), [order[3]])
        how = (S / "HOW-TO-ANSWER.md").read_text(); self.assertIn("/somewhere/else/portions/PORTION.json", how); self.assertIn("at most 2", how); self.assertNotIn("{", how.replace("{place}", ""))
        H.write(self.m, self.T, self.d, S, self.key, "s", portion=5); self.assertEqual([p.name for p in (S / "portions").glob("*.json")], ["p0001.json"])   # cut again: no portion of the old cut is left
        H.write(self.m, self.T, self.d, S, self.key, "s", portion=2); A = S / "answers" / self.m["name"]; A.mkdir(parents=True); (A / f"{order[0]}.json").write_text(GOOD); (A / f"{order[2]}.json").write_text(GOOD)
        out = self.d / "run"; c = H.read(self.m, self.T, S, self.key, out); self.assertEqual(c, {"ok": 2, "failed": 0, "to ask again": 0, "left unanswered": 2, "not asked": 1, "kept from before": 0})
        c = H.read(self.m, self.T, S, self.key, out, final=True); self.assertEqual(c, {"ok": 0, "failed": 2, "to ask again": 0, "left unanswered": 0, "not asked": 1, "kept from before": 2})
        L = [json.loads(l) for l in (out / f"{self.m['name']}.jsonl").read_text().split("\n") if l]; self.assertEqual([(x["id"], x["status"]) for x in L], [("x-0", "ok"), ("x-2", "ok"), ("x-1", "failed"), ("x-3", "failed")])   # the case of the portion nobody was given is not there
        self.assertEqual(L[2]["attempts"], [{"host": "app", "status": "no answer written"}]); self.assertFalse(L[2]["scores"][0]["correct"])
        self.assertEqual(json.loads((out / f"{self.m['name']}.runs.jsonl").read_text().split("\n")[0])["portion"], 2)


    def test_a_session_that_did_not_open_everything(self):
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="); (self.d / "v2-public/a").mkdir(parents=True); (self.d / "v2-public/a/p.png").write_bytes(png)
        self.T = [("public", {**ROW, "id": f"x-{i}", **({"modality": "image", "assets": [{"path": "a/p.png", "mime_type": "image/png"}]} if i in (1, 2, 4) else {})}) for i in range(5)]; S = self.d / "shared"
        H.write(self.m, self.T, self.d, S, self.key, "s", portion=2); o = json.loads((S / "order.json").read_text()); (S / "log").mkdir(); L = S / "log" / f"{self.m['name']}.txt"; name = self.m["name"]
        def line(*x): L.write_text((L.read_text() if L.exists() else "") + " | ".join(("2026-01-01T00:00:00Z",) + x) + "\n")
        # a portion needs 1 call for itself and, a case, 2 and 1 for each picture: 6, 6 and 4 here. The second session made one call too few, the third one too many
        line("p0001", "tool_uses 6", "duration_ms 9", "Model, 2 answer files written."); line("p0002", "tool_uses 5", "duration_ms 9", "Model, 2 answer files written."); line("p0003", "tool_uses 5", "duration_ms 9", "Model, 1 answer file written."); line("a note without a count")
        R = H.opened(S, name); self.assertEqual(R["helpers"], 3); self.assertEqual(R["portions"], {"checked": 3, "more": 1, "short": {"p0002": {"made": 5, "needs": 6, "cases": [o[2]]}}, "several helpers": {}, "no line": []})
        self.assertEqual(R["cases"], [o[2]]); self.assertEqual(R["single"], {"checked": 0, "more": 0, "short": {}})   # only the case with a picture is given again
        line(o[2], "tool_uses 3", "duration_ms 9", "Model, 1 answer file written."); R = H.opened(S, name); self.assertEqual(R["single"], {"checked": 1, "more": 0, "short": {o[2]: {"made": 3, "needs": 4}}}); self.assertEqual(R["cases"], [o[2]])   # given alone, and again one call too few
        line(o[2] + " (second answer)", "tool_uses 4", "duration_ms 9", "Model, 1 answer file written."); R = H.opened(S, name); self.assertEqual(R["cases"], []); self.assertEqual(R["single"]["short"], {}); self.assertIn("p0002", R["portions"]["short"])   # its last line decides
        # a portion that was cut into single cases counts by the lines of its cases; one with a second session is listed for a look by hand; one without a line is named
        line("p0001", "cut into single cases"); line(o[0], "tool_uses 3", "duration_ms 9", "Model, 1 answer file written."); line(o[1], "tool_uses 3", "duration_ms 9", "Model, 1 answer file written."); line("p0003", "tool_uses 4", "duration_ms 9", "Model, 1 answer file written.")
        R = H.opened(S, name); self.assertEqual(R["portions"]["checked"], 1); self.assertEqual(R["portions"]["several helpers"], {"p0003": [5, 4]}); self.assertEqual(R["cases"], [o[1]]); self.assertEqual(R["single"]["checked"], 3)
        L.write_text("2026-01-01T00:00:00Z | p0002 | tool_uses 6 | duration_ms 9 | Model\n"); self.assertEqual(H.opened(S, name)["portions"]["no line"], ["p0001", "p0003"])
        # a portion without a picture: all its cases are given again
        self.T = [("public", {**ROW, "id": f"x-{i}"}) for i in range(2)]; H.write(self.m, self.T, self.d, S, self.key, "s", portion=2); o = json.loads((S / "order.json").read_text()); L.write_text("t | p0001 | tool_uses 4 | duration_ms 9 | Model\n"); self.assertEqual(H.opened(S, name)["cases"], o)


if __name__ == "__main__": unittest.main()
