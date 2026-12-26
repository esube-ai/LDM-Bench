"""The shared runner: its settings file, its rules and its loop, against a mock endpoint on this machine. Nothing leaves it."""
import argparse, gzip, json, os, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.environ["LB_WAIT"] = "0.01"
from ldm_bench.evaluate import hosted, registry, requests as Q, rules

ROW = {"id": "x-1", "task": "T-1", "modality": "text", "difficulty": {"tier": "easy"}, "state": {"note": "The light is red."}, "assets": [], "schema": "xl-row-1",
       "questions": [{"id": "decision", "type": "choice", "ask": "What now?", "instructions": "Follow the light.", "options": {"stop": "", "go": ""}, "option_order": ["stop", "go"], "gold": "stop", "rationale": ""}]}


class Mock(BaseHTTPRequestHandler):
    """Answers as the settings of the test say: `turn` maps the number of a request to a status or a kind of reply."""
    protocol_version = "HTTP/1.1"; seen = []; turn = {}; always = "good"; slow = {}; down = set()   # slow, down: by the host that a request names

    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); n = len(Mock.seen); Mock.seen.append((self.path, b)); k = Mock.turn.get(n, Mock.always)
        h = ((b.get("provider") or {}).get("only") or [None])[0]; time.sleep(Mock.slow.get(h, 0)); k = 404 if h in Mock.down else k
        good = {"stop": .9, "go": .1}
        if self.path.endswith(("/systemone", "/decisions")):
            R = {"model": b["model"], "answers": {i: {"type": "choice", "choice": "stop", "probabilities": good if k == "good" else {"stop": 2}} for i in b["questions"]}, "usage": {"input_tokens": 100, "output_tokens": 0, "cost": .001}}
            if k == "refusal": R["answers"] = {i: {"type": "refusal"} for i in b["questions"]}
        else: R = {"model": b["model"], "choices": [{"finish_reason": "length" if k == "cut" else "content_filter" if k == "filtered" else "stop", "message": {"content": "" if k in ("cut", "filtered") else json.dumps({"answers": {"decision": {"label": "stop", "probabilities": good}}})}}], "usage": {"prompt_tokens": 100, "completion_tokens": 0 if k == "filtered" else 10}}
        d = json.dumps(R if isinstance(k, str) else Mock.words["whole"] if isinstance(Mock.words, dict) and "whole" in Mock.words else {"error": Mock.words}).encode(); self.send_response(200 if isinstance(k, str) else k); self.send_header("Content-Length", str(len(d))); self.end_headers(); self.wfile.write(d)
    words = "no"

    def log_message(self, *a): pass


class Loop(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Mock); threading.Thread(target=cls.srv.serve_forever, daemon=True).start(); cls.url = f"http://127.0.0.1:{cls.srv.server_port}"

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown(); cls.srv.server_close()

    def go(self, name, n=1, turn=None, always="good", words="no", split="public", cap=1, **k):
        Mock.seen, Mock.turn, Mock.always, Mock.words = [], turn or {}, always, words; m = registry.model(name) | (k.pop("settings", None) or {})
        T = [(split, {**ROW, "id": f"x-{i}"}) for i in range(n)]; d = k.pop("out", None) or tempfile.mkdtemp(); c, usd = hosted.run(m, T, d, d, cap, workers=k.pop("workers", 1), every=0, public_url=self.url, **k)
        return c, usd, [json.loads(l) for l in (Path(d) / f"{name}.jsonl").read_text().split("\n") if l] if (Path(d) / f"{name}.jsonl").exists() else [], d

    def test_each_route(self):
        for name, path in (("clef", "/systemone"), ("jev-1.16", "/alpha/decisions"), ("gpt-oss-120b", "/chat/completions")):
            c, usd, L, d = self.go(name); self.assertEqual(c, {"ok": 1}, name); p, b = Mock.seen[0]; self.assertTrue(p.endswith(path)); self.assertGreater(usd, 0); self.assertNotIn("x-0", json.dumps(b)); self.assertNotIn("rationale", json.dumps(b))
            self.assertEqual(len(gzip.open(Path(d) / f"{name}.raw.jsonl.gz").read().splitlines()), 1); self.assertIn("scores", L[0])

    def test_host_is_named(self):
        self.go("clef"); self.assertEqual(Mock.seen[0][1]["model"], "Cloudflare/clef:cloudflare")
        self.go("jev-1.16"); self.assertEqual(Mock.seen[0][1]["provider"], {"only": ["typesafe"], "allow_fallbacks": False, "data_collection": "deny"})

    def test_private_cases_need_leave(self):
        self.assertFalse(registry.model("gpt-6-luna-decisions")["private"])
        with self.assertRaises(AssertionError): self.go("gpt-6-luna-decisions", split="private")
        self.assertEqual(Mock.seen, []); self.assertEqual(hosted.hosts(registry.model("gemma-4-31b"), "private").keys(), {"deepinfra"})
        m = registry.model("jev-1.16"); self.assertIs(hosted.aim(m, {"model": "x"}, "typesafe", True)["provider"]["zdr"], True)

    def test_language_model_on_openrouter(self):   # the effort goes in `reasoning`, a null setting is not sent, one named host answers; these endpoints keep data for safety checks, so no private case goes there
        for name, host in (("gpt-6.3-astra", "azure"), ("gemini-4-argon", "google-vertex"), ("claude-opus-5.5", "anthropic"), ("claude-opus-5.6", "anthropic"), ("claude-fable-5.2", "anthropic")):
            c, usd, L, _ = self.go(name, split="public"); p, b = Mock.seen[0]; self.assertEqual((c, len(Mock.seen)), ({"ok": 1}, 1)); self.assertTrue(p.endswith("/v1/chat/completions")); self.assertGreater(usd, 0)
            self.assertEqual(b["reasoning"], {"effort": "low"}); self.assertNotIn("reasoning_effort", b); self.assertNotIn("temperature", b); self.assertEqual(b["max_tokens"], 6000)
            self.assertEqual(b["provider"], {"only": [host], "allow_fallbacks": False, "data_collection": "deny"}); m = registry.model(name); self.assertTrue(m["sample_only"])
            self.assertEqual(b.get("prompt_cache_options"), {"mode": "explicit"} if name == "gpt-6.3-astra" else None)   # no cache write is paid for a prompt that is sent once
            self.assertFalse(m["private"]); self.assertIn("safety retention", m["retention"]); self.assertEqual(hosted.hosts(m, "private"), {}); Mock.seen.clear()
            with self.assertRaises(AssertionError): self.go(name, split="private")   # asked for the private split, the run refuses
            self.assertEqual(Mock.seen, [])   # and nothing was sent
            self.assertEqual(hosted.aim(m, {"model": "x"}, host, True)["provider"]["zdr"], True)   # where an owner clears such a model, the demand for zero retention is still made
        b = Q.chat(".", registry.model("gpt-oss-120b"), "public", ROW, 6000); self.assertEqual((b["reasoning_effort"], b["temperature"]), ("low", 1.0)); self.assertNotIn("reasoning", b)   # the other route is as it was

    def test_trial_can_be_part_of_the_run_and_prices_the_rest(self):   # a costly model: the trial's cases are not asked again, and its bills price the other cases
        from ldm_bench.evaluate import __main__ as M
        m = registry.model("gemini-4-argon"); T = [("public", {**ROW, "id": f"x-{i}", "state": "s" * (200 * (i + 1))}) for i in range(8)]; d = tempfile.mkdtemp()
        Mock.seen, Mock.turn, Mock.always, Mock.words = [], {}, "good", "no"; c, usd = hosted.run(m, T[:4], d, d, 1, workers=1, every=0, public_url=self.url); self.assertEqual(c, {"ok": 4}); first = len(Mock.seen)
        doc = M.measured(m, T, ".", d); self.assertEqual((doc["measured_on"], doc["to_do"][0]["of"], doc["to_do"][0]["not_yet_asked"]), (4, 8, 4)); self.assertGreater(doc["to_do"][0]["usd_high"], doc["to_do"][0]["usd"]); self.assertGreater(doc["to_do"][0]["usd"], 0)
        self.assertAlmostEqual(doc["spent_usd"], usd, places=4); self.assertGreater(doc["tokens_per_character"], 0)
        rounds = Path(d) / "rounds.json"; rounds.write_text(json.dumps({"rounds": [{"public": ["x-0", "x-1", "x-4"]}, {"public": ["x-5", "x-6"]}]})); by = M.measured(m, T, ".", d, rounds)["to_do"]
        self.assertEqual([(g["cases"], g["of"], g["not_yet_asked"]) for g in by], [("rounds 1..1", 3, 1), ("rounds 1..2", 5, 3)]); self.assertGreater(by[1]["usd"], by[0]["usd"])
        c, _ = hosted.run(m, T, d, d, 1, workers=1, every=0, public_url=self.url); self.assertEqual(len(Mock.seen) - first, 4)   # the four finished cases were not asked again

    def test_speed_screens_the_hosts_and_the_fastest_answers_all(self):   # as the first models were timed: a few cases on every host at the model's price, one request at a time, then all cases on the fastest
        from ldm_bench.evaluate import __main__ as cli
        m = registry.model("claude-opus-5.6"); T = [("public", {**ROW, "id": f"x-{i}"}) for i in range(6)]; self.assertEqual(cli.speed_hosts(m), ["anthropic", "google-vertex", "azure", "claude-on-aws"])

        def go(**k):
            d = tempfile.mkdtemp(); (Path(d) / "screen.json").write_text(json.dumps(["x-0", "x-1"])); Mock.seen, Mock.turn, Mock.always = [], {}, "good"
            a = argparse.Namespace(**{"out": d, "data": d, "cap": 5.0, "again": False, "host": None, "screen": str(Path(d) / "screen.json"), **k}); Mock.slow, Mock.down = {"anthropic": .06, "google-vertex": .06}, {"claude-on-aws"}
            try: return cli.speed(m, T, a, hosted, public_url=self.url), [b["provider"]["only"][0] for _, b in Mock.seen], Path(d)
            finally: Mock.slow, Mock.down = {}, set()
        c, asked, d = go()
        self.assertEqual(asked, ["anthropic"] * 2 + ["google-vertex"] * 2 + ["azure"] * 2 + ["claude-on-aws"] + ["azure"] * 4)   # two cases on each host in turn; the host that is down gets one request; the winner's two cases are not asked again
        self.assertEqual((c["host"], c["full"]["answered"], c["screen"]["claude-on-aws"]["answered"]), ("azure", 6, 0)); self.assertGreater(c["screen"]["anthropic"]["median"], c["screen"]["azure"]["median"])
        self.assertEqual(json.loads((d / "speed-hosts.json").read_text())["claude-opus-5.6"]["host"], "azure"); L = hosted.lines(d / "claude-opus-5.6.speed.repeat-azure.jsonl"); self.assertEqual((len(L), {x["host"] for x in L}), (6, {"azure"}))
        self.assertAlmostEqual(c["usd"], sum(x["usd"] for h in ("anthropic", "google-vertex", "azure") for x in hosted.lines(d / f"claude-opus-5.6.speed.repeat-{h}.jsonl")), places=4); self.assertGreater(c["usd"], 0)
        c, asked, _ = go(host="google-vertex", screen=None); self.assertEqual((asked, c["host"], c["screen"]), (["google-vertex"] * 6, "google-vertex", {}))   # a named host: no screen
        c, asked, _ = go(cap=.0005); self.assertEqual((asked, c["full"]["answered"]), ([], 0))   # the cap is for all of the model's speed files together: too small for one request, nothing is sent
        once = hosted.lines(d / "claude-opus-5.6.speed.repeat-anthropic.jsonl")[0]["usd"]; c, asked, _ = go(cap=2.5 * once + .2); self.assertLessEqual(c["usd"], 2.5 * once + .2)   # a cap that runs out in the screen stops the rest

    def test_too_many_requests_is_not_a_failure(self): self.assertEqual(self.go("clef", turn={0: 429, 1: 429})[0], {"ok": 1})
    def test_server_fault_is_tried_again(self): c, _, L, _ = self.go("clef", turn={0: 500, 1: 502}); self.assertEqual((c, L[0]["tries"]), ({"ok": 1}, 3))
    def test_refused_key_stops_at_once(self): c, *_ = self.go("clef", n=50, always=402, workers=4); self.assertEqual(c, {}); self.assertLessEqual(len(Mock.seen), 4)
    def test_blocked_host_stops_at_once(self): c, *_ = self.go("jev-1.16", n=50, always=404, workers=4); self.assertEqual(c, {}); self.assertLessEqual(len(Mock.seen), 4)
    def test_a_request_blocked_by_the_hosts_filter_fails_its_case_and_the_run_goes_on(self):   # Google answers such a request with 403 (12-26): six tries as for a reply that a filter cut short, the account's id is not kept
        body = {"whole": {"error": {"message": "Gemini blocked the request: safety", "code": 403, "metadata": {"provider_name": "Google", "provider_error_code": "safety"}}, "user_id": "user_ABC123"}}
        c, usd, L, d = self.go("gemini-4-argon", n=3, turn={i: 403 for i in range(6)}, words=body)
        self.assertEqual(c, {"failed": 1, "ok": 2}); self.assertEqual(len(Mock.seen), 8); x = L[0]; self.assertEqual((x["status"], x["tries"], [a["status"] for a in x["attempts"]]), ("failed", 6, ["403"] * 6))
        self.assertIn("blocked the request: safety", x["why"]); self.assertNotIn("user_", (Path(d) / "gemini-4-argon.jsonl").read_text()); self.assertFalse(x["scores"][0]["correct"]); self.assertEqual(usd, sum(y["usd"] for y in L[1:]))
        c, *_ = self.go("gemini-4-argon", n=50, always=403, workers=4, words="Forbidden"); self.assertEqual(c, {}); self.assertLessEqual(len(Mock.seen), 4)   # any other 403 still stops the run at once

    def test_a_case_that_one_hosts_filter_cut_can_be_asked_on_another_host(self):   # GPT-6.3 Astra on Azure, 12-26: the failed record stays in the file, and the later one counts for every reader
        c, _, L, d = self.go("gpt-6.3-astra", always="filtered"); self.assertEqual(c, {"failed": 1}); self.assertEqual(({a["host"] for a in L[0]["attempts"]}, len(L[0]["attempts"])), ({"azure"}, 6))
        c, _, L, d = self.go("gpt-6.3-astra", out=d); self.assertEqual((c, len(Mock.seen)), ({}, 0))   # failed after its tries: not asked again by a plain launch
        c, _, L, d = self.go("gpt-6.3-astra", out=d, again=True, one_host="openai"); self.assertEqual(c, {"ok": 1}); self.assertEqual(Mock.seen[-1][1]["provider"]["only"], ["openai"])
        self.assertEqual([(x["status"], x.get("host")) for x in L], [("failed", None), ("ok", "openai")])
        c, *_ = self.go("gpt-6.3-astra", out=d, again=True, one_host="openai"); self.assertEqual((c, len(Mock.seen)), ({}, 0))   # answered: not asked again

    def test_refusal_is_an_answer(self):   # the model says no: asked once, scored as unanswered, not a fault of the run
        c, usd, L, _ = self.go("gpt-6-luna-decisions", always="refusal"); self.assertEqual((c, len(Mock.seen), L[0]["refused"], L[0]["scores"][0]["label"], L[0]["scores"][0]["correct"]), ({"ok": 1}, 1, ["decision"], None, False)); self.assertGreater(usd, 0)
    def test_unusable_reply_is_kept_and_paid(self): c, usd, _, d = self.go("jev-1.16", always="bad"); self.assertEqual(c, {"failed": 1}); self.assertGreater(usd, .002); self.assertEqual(len((Path(d) / "jev-1.16.spent.jsonl" if (Path(d) / "jev-1.16.spent.jsonl").exists() else Path(d) / "jev-1.16.spent").read_text().splitlines()), registry.load()["defaults"]["tries"])
    def test_moderation_fault_is_tried_again(self): self.assertEqual(self.go("gpt-6-luna-decisions", turn={i: 400 for i in range(4)}, words="This request requires moderation")[0], {"ok": 1})
    def test_moderation_fault_as_a_403_is_tried_again_and_does_not_stop_the_run(self):   # OpenRouter, 12-26, on Anthropic's endpoint: the check that comes and goes answered 403 and stopped two launches. Now the case is asked again and the other cases go on
        words = {"message": "claude-fable-5.2 requires moderation on Anthropic. Your input was flagged. No credits were charged.", "code": 403}
        self.assertEqual(self.go("claude-fable-5.2", turn={i: 403 for i in range(3)}, words=words)[0], {"ok": 1}); self.assertEqual(len(Mock.seen), 4)
        c, _, L, d = self.go("claude-fable-5.2", n=3, always=403, words=words, workers=1)   # turned down at every try: each case fails and counts 0, with the host's words as the reason, and no launch is stopped
        self.assertEqual(c, {"failed": 3}); self.assertTrue(all("requires moderation" in x["why"] and x["status"] == "failed" for x in L)); self.assertGreater(len(Mock.seen), 3)
        c, *_ = self.go("claude-fable-5.2", n=50, always=403, words={"message": "Key is not allowed to use this model", "code": 403}, workers=4); self.assertEqual(c, {}); self.assertLessEqual(len(Mock.seen), 4)   # any other 403 still stops at once
    def test_long_option_names(self):   # one host takes names up to 128 characters: a shorter one is sent and the real one is put back
        A, B = "a" * 150, "a" * 149 + "b"; m = registry.model("gemini-decision-2"); q = {**ROW["questions"][0], "options": {A: "first", B: "second", "c": "third"}, "option_order": [A, B, "c"], "gold": A}; r = {**ROW, "questions": [q]}
        sent = Q.decision("", m, "public", r)["questions"][q["id"]]["criteria"]; self.assertEqual((sorted(sent.values()), max(map(len, sent)) <= 128, len(sent)), (["first", "second", "third"], True, 3))
        back = Q.full_names(m, [q], {q["id"]: {"choice": next(k for k, v in sent.items() if v == "second"), "probabilities": {k: 1 / 3 for k in sent}}})[q["id"]]; self.assertEqual((back["choice"], set(back["probabilities"])), (B, {A, B, "c"}))
        self.assertEqual(set(Q.decision("", registry.model("jev-1.16"), "public", r)["questions"][q["id"]]["criteria"]), {A, B, "c"})
    def test_too_long(self): self.assertEqual(self.go("bison-1", always=400, words="input is too long")[0], {"too long": 1}); self.assertEqual(len(Mock.seen), 1)
    def test_failures_stop_the_run(self): c, *_ = self.go("bison-1", n=60, always="bad"); self.assertEqual(c, {"failed": 10})
    def test_cap(self): c, usd, *_ = self.go("jev-1.16", n=50, cap=.0105); self.assertLessEqual(usd, .0105); self.assertLess(c["ok"], 50)

    def test_nothing_is_asked_twice(self):
        *_, d = self.go("clef", n=5); c, _, L, _ = self.go("clef", n=8, out=d); self.assertEqual((len(Mock.seen), len(L)), (3, 8))

    def test_cut_off_reply_gets_more_room(self): c, _, L, _ = self.go("gpt-oss-120b", turn={0: "cut"}); self.assertEqual(c, {"ok": 1}); self.assertGreater(Mock.seen[1][1]["max_tokens"], Mock.seen[0][1]["max_tokens"]); self.assertEqual(L[0]["attempts"][0]["status"], "unusable reply")

    def test_a_reply_cut_at_the_last_limit_is_asked_again_as_often_as_set(self):   # a costly model, 12-26: three limits, then the case is failed, marked, and not asked again; --again asks once more at the last limit
        rooms = lambda: [b["max_tokens"] for _, b in Mock.seen]
        c, _, L, d = self.go("gpt-oss-120b", always="cut", settings={"cut_tries": 1}); self.assertEqual((c, rooms(), L[0]["cut"], L[0]["status"]), ({"failed": 1}, [6000, 16000, 32000], 32000, "failed")); self.assertIn("cut at the last token limit", L[0]["why"])
        self.assertEqual([x["limit"] for x in L[0]["attempts"]], [6000, 16000, 32000]); self.assertEqual(len((Path(d) / "gpt-oss-120b.spent").read_text().split("\n")) - 1, 3)
        self.go("gpt-oss-120b", always="cut", settings={"cut_tries": 1}, out=d); self.assertEqual(rooms(), [])
        c, _, L, _ = self.go("gpt-oss-120b", settings={"cut_tries": 1}, out=d, again=True); self.assertEqual((c, rooms(), L[-1]["status"]), ({"ok": 1}, [32000], "ok")); self.assertIn(Q.BRIEF, json.dumps(Mock.seen[0][1]))
        c, _, L, _ = self.go("gpt-oss-120b", always="cut"); self.assertEqual((c, rooms(), L[0]["cut"]), ({"failed": 1}, [6000, 16000] + [32000] * 6, 32000))   # unless set: the model's tries

    def test_one_size_of_room_and_no_more(self):   # the frontier models, 12-26: every case gets one request with the same room; a reply that does not fit fails its case, which is then not asked again
        c, _, L, d = self.go("claude-opus-5.6", n=2, turn={0: "cut"}, settings={"limits": [2000], "cut_tries": 1}); self.assertEqual((c, [b["max_tokens"] for _, b in Mock.seen]), ({"failed": 1, "ok": 1}, [2000, 2000]))
        bad = [x for x in L if x["status"] == "failed"][0]; self.assertEqual((bad["cut"], bad["tries"], len(bad["scores"])), (2000, 1, 1)); self.go("claude-opus-5.6", n=2, settings={"limits": [2000], "cut_tries": 1}, out=d); self.assertEqual(Mock.seen, [])
        c, _, L, _ = self.go("claude-opus-5.6", n=30, always="cut", settings={"limits": [2000], "cut_tries": 1, "room_is_rule": True}); self.assertEqual((c, len(Mock.seen), {x["cut"] for x in L}), ({"failed": 30}, 30, {2000}))   # the launch set the room: replies that do not fit are results, and the run goes on
        c, _, L, _ = self.go("claude-opus-5.6", n=30, always="cut", settings={"limits": [2000], "cut_tries": 1}); self.assertEqual((c, len(Mock.seen)), ({"failed": 10}, 10))   # a model's own last limit: ten such failures stop the run, as before

    def test_the_same_answers_under_a_smaller_room(self):   # room.py: one run with a large room, scored under a smaller one as a launch with that room would have left it
        from ldm_bench.evaluate import room
        _, _, cut, _ = self.go("claude-opus-5.6", always="cut", settings={"limits": [2000], "cut_tries": 1, "room_is_rule": True}); c, _, L, d = self.go("claude-opus-5.6", n=3)
        f = Path(d) / "claude-opus-5.6.jsonl"; L[1]["out"] = 2001; L[2]["out"] = 2000; f.write_text("".join(json.dumps(x) + "\n" for x in L)); self.assertEqual(room.longer(d, "claude-opus-5.6", 2000), {("public", L[1]["id"])})
        to = tempfile.mkdtemp(); y = room.apply(d, to, "claude-opus-5.6", {("public", L[1]["id"]): {**ROW, "id": L[1]["id"]}}, 2000); N = [json.loads(l) for l in (Path(to) / "claude-opus-5.6.jsonl").read_text().split("\n") if l]
        self.assertEqual((y["replies_longer_than_the_room"], y["answered"], y["by_task"], N[0], N[2]), (1, 3, {"T-1": 1}, L[0], L[2])); self.assertEqual(f.read_text(), "".join(json.dumps(x) + "\n" for x in L))   # the run's own file is untouched
        self.assertEqual((N[1]["status"], N[1]["cut"], N[1]["scores"], N[1]["why"], N[1]["usd"], N[1]["after_the_run"]["reply_tokens"]), ("failed", 2000, cut[0]["scores"], cut[0]["why"], L[1]["usd"], 2001))   # as the launch with that room wrote it, and the reply stays paid for
        with self.assertRaises(AssertionError): room.apply(d, d, "claude-opus-5.6", {}, 2000)

    def test_a_cut_of_an_earlier_launch_is_not_paid_for_twice(self):   # the launch was stopped after a cut reply: the case starts at the next limit, with the reminder that follows a cut
        d = tempfile.mkdtemp(); (Path(d) / "gpt-oss-120b.spent").write_text(json.dumps({"id": "x-0", "usd": .001, "finish": "length", "limit": 6000}) + "\n" + json.dumps({"id": "x-1", "usd": .001, "finish": "stop", "limit": 6000}) + "\n")
        c, usd, L, _ = self.go("gpt-oss-120b", n=2, out=d); self.assertEqual((c, sorted(b["max_tokens"] for _, b in Mock.seen)), ({"ok": 2}, [6000, 16000]))
        self.assertEqual([Q.BRIEF in json.dumps(b) for _, b in sorted(Mock.seen, key=lambda x: x[1]["max_tokens"])], [False, True]); self.assertGreater(usd, .002)   # the earlier bills stay in the total

    def test_not_readable_is_not_sent(self):
        Mock.seen = []; d = tempfile.mkdtemp(); c, _ = hosted.run(registry.model("clef"), [("public", {**ROW, "modality": "audio"})], d, d, 1, 1, every=0, public_url=self.url); self.assertEqual((c, Mock.seen), ({"unreadable": 1}, []))


class Rules(unittest.TestCase):
    def test_picture_bounds(self):
        import base64, io
        from PIL import Image
        size = lambda x: Image.open(io.BytesIO(base64.b64decode(x["image_url"]["url"].split(",")[1]))).size
        def made(w, h): b = io.BytesIO(); Image.new("RGB", (w, h), "red").save(b, "PNG"); return Q.picture(b.getvalue(), "image/png")
        x = made(500, 400); self.assertIs(Q.in_bounds(x, 300, 1568), x); self.assertEqual(size(Q.in_bounds(made(128, 128), 300, 1568)), (300, 300)); self.assertEqual(size(Q.in_bounds(made(3136, 1568), 300, 1568)), (1568, 784)); self.assertEqual(size(Q.in_bounds(made(4000, 100), 300, 1568)), (1568, 300))

    def test_documents(self):
        s = ["text", {"type": "image_url"}]; J = registry.load(); get = lambda n: registry.model(n, J)
        for n in ("kev-27b", "nimble-v4.1-max", "gliner2.5-decide", "decibel-30b", "laya"): self.assertEqual(rules.shown(get(n), [], s), "text", n)
        for n in ("glide-27b", "d1-omni-2b"): self.assertEqual(rules.shown(get(n), [], s), s, n)
        self.assertEqual(rules.shown(get("laya"), ["image"], s), s); self.assertFalse(rules.fits(get("dialog-dcn-1-30b"), [])); self.assertTrue(rules.fits(get("dialog-dcn-1-30b"), ["audio"])); self.assertFalse(rules.fits(get("clef"), ["audio"]))

    def test_stop(self): self.assertFalse(rules.must_stop({"failed": 9})); self.assertTrue(rules.must_stop({"failed": 10, "ok": 400})); self.assertFalse(rules.must_stop({"failed": 10, "ok": 600}))
    def test_rounds(self):   # a small sample that grows: a round adds one case per task and split, the cases named first are all in round 1, a task outside the score gives only those, and nothing repeats
        from ldm_bench.evaluate import rounds as R
        T = [(sp, {"id": f"{sp}-{t}-{i}", "task": t}) for sp in ("public", "private") for t in ("A", "B", "C") for i in range(2 if t == "C" else 5)]; first = ["public-A-3", "public-A-1", "public-A-4", "public-B-0"]
        got = R.rounds(T, "s", 4, first, leave_out={"B"}); flat = [i for r in got for v in r.values() for i in v]; self.assertEqual(len(flat), len(set(flat))); self.assertEqual(got, R.rounds(T[::-1], "s", 4, first, leave_out={"B"}))
        self.assertEqual([i for i in got[0]["public"] if i in first], first); self.assertEqual(len(got[0]["public"]), 5); self.assertEqual(sorted(i[:9] for i in got[0]["private"]), ["private-A", "private-C"])
        held = lambda j, sp, t: sum(i.startswith(f"{sp}-{t}-") for r in got[:j] for i in r.get(sp, []))
        for j in range(1, 5): self.assertEqual([held(j, "public", "A"), held(j, "public", "B"), held(j, "public", "C"), held(j, "private", "A"), held(j, "private", "B"), held(j, "private", "C")], [max(j, 3), 1, min(j, 2), j, 0, min(j, 2)])
        self.assertNotEqual(R.order(T, "s")[("private", "A")], R.order(T, "another seed")[("private", "A")])
        self.assertEqual(R.rounds(T, "s", 2, first, leave_out={"B"}), got[:2])   # drawing more rounds later leaves the earlier ones as they were

    def test_rounds_record_holds_no_ids(self):   # the record for the repository says what each round holds and carries hashes, never a row id
        from ldm_bench.evaluate import rounds as R
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); rows = {sp: [{"id": f"{sp}-{t}-{i}", "task": t, "modality": "text", "state": "s", "questions": [], "assets": []} for t in ("A", "B") for i in range(4)] for sp in ("public", "private")}
            for sp, L in rows.items(): (d / f"v2-{sp}").mkdir(); (d / f"v2-{sp}" / "manifest.json").write_text("{}"); (d / f"v2-{sp}" / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L))
            ids = d / "ids.json"; ids.write_text(json.dumps([r["id"] for L in rows.values() for r in L])); first = d / "first.json"; first.write_text(json.dumps(["public-A-2"]))
            sample = R.Q.sample; R.Q.sample = lambda data, splits, ids=None: [(sp, r) for sp in splits for r in rows[sp] if r["id"] in ids]
            try: table = R.write([{"name": "m", "reads": []}], d, ("public", "private"), ids, first, 3, "s", set(), d / "out")
            finally: R.Q.sample = sample
            rec = (d / "out" / "record.json").read_text(); full = json.loads((d / "out" / "rounds.json").read_text()); self.assertNotIn("public-A-", rec); self.assertNotIn("private-", rec.replace("private cases so far", "").replace('"private"', ""))
            rec = json.loads(rec); self.assertEqual(rec["sha256_rounds"], R.sha(full["rounds"])); self.assertEqual([r["sha256"] for r in rec["table"]], [R.sha(r) for r in full["rounds"]]); self.assertEqual(table[-1]["private cases so far"], 6)
            self.assertEqual(sorted(json.loads((d / "out" / "upto-3.json").read_text())), sorted(i for r in full["rounds"] for v in r.values() for i in v))

    def test_settings_are_complete(self): self.assertEqual(len(registry.load()["models"]), 39); self.assertIn("hosts is missing: {host: [dollars per million tokens in, out]}", registry.problems("x", {"kind": "decision", "route": "openrouter", "id": "a", "reads": [], "private": False}, registry.load()["routes"]))


if __name__ == "__main__": unittest.main()
