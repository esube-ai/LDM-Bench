"""Fastino GLiDE (System One) and GLiNER 2.5 Decide (chat completions), with HTTP mocked. No model is called."""
import json
import unittest
from unittest.mock import MagicMock, patch

from decision_bench import adapters, fastino, openai_compat, runner
from decision_bench.errors import CallError
from decision_bench.scoring import normalize_answers
from test_adapters import CASE, args

import fixtures

KEY = "synthetic-fastino-key"


def opener_for(body):
    response = MagicMock(status=200)
    response.read.return_value = json.dumps(body).encode()
    response.__enter__.return_value = response
    opener = MagicMock()
    opener.open.return_value = response
    return opener


def settings(values):
    return patch.object(fastino, "env_value", side_effect=values.get)


class GLiDE(unittest.TestCase):
    MODEL = {"id": "fastino-glide", "provider": "fastino-glide", "model": "fastino/GLiDE", "vision": True}
    BODY = {"model": "glide", "answers": {"q": {"type": "choice", "choice": "billing", "confidence": 0.8,
                                                "probabilities": {"billing": 0.9, "technical": 0.1}}},
            "usage": {"input_tokens": 42, "output_tokens": 1}, "token_usage": 43, "debug": KEY}

    def call(self, model, case=CASE, env=None, images=()):
        opener = opener_for(self.BODY)
        with settings(env or {"FASTINO_API_KEY": KEY}), \
                patch.object(adapters.urllib.request, "build_opener", return_value=opener), \
                patch.object(fastino, "image_assets", return_value=list(images)):
            out = adapters.call(model, case, 10)
        return out, opener.open.call_args.args[0]

    def test_text_request_follows_fastino_protocol(self):
        out, req = self.call(self.MODEL)
        sent = json.loads(req.data)
        self.assertEqual(req.full_url, "https://api.fastino.ai/v1/systemone")
        self.assertEqual(req.headers["Authorization"], "Bearer " + KEY)
        self.assertEqual(req.get_header("X-fastino-wait-for-model"), "true")
        self.assertEqual(sent["model"], "fastino/GLiDE")
        self.assertIs(sent["store"], False)
        self.assertEqual(sent["state"], CASE["state"])
        self.assertEqual(sent["questions"]["q"]["criteria"], {"billing": "Billing", "technical": "Technical"})
        self.assertNotIn("PRIVATE_GOLD", req.data.decode())
        self.assertEqual(out["source"], "native")
        self.assertEqual(out["images_sent"], 0)
        self.assertNotIn(KEY, json.dumps(out))
        answers = normalize_answers(out["response"], CASE, out["source"])
        self.assertEqual(answers["q"]["label"], "billing")

    def test_images_travel_inside_state_and_are_not_stored(self):
        out, req = self.call(self.MODEL, images=[("image/png", b"\x89PNG-bytes")])
        state = json.loads(req.data)["state"]
        self.assertEqual(state[0], {"type": "text", "text": json.dumps(CASE["state"])})
        self.assertTrue(state[1]["image_url"]["url"].startswith("data:image/png;base64,"))
        self.assertNotIn("images", json.loads(req.data))
        self.assertEqual(out["images_sent"], 1)
        self.assertIn("base64 omitted", json.dumps(out["payload"]))

    def test_text_only_sizes_never_send_images(self):
        model = {**self.MODEL, "model": "fastino/GLiDE-9B", "vision": False}
        out, req = self.call(model, images=[("image/png", b"\x89PNG")])
        self.assertEqual(json.loads(req.data)["state"], CASE["state"])
        self.assertEqual(out["images_sent"], 0)

    def test_image_limits_fail_before_sending(self):
        for images in ([("image/png", b"x")] * 5, [("image/tiff", b"x")], [("image/png", b"x" * 4_000_000)]):
            with self.subTest(n=len(images)), self.assertRaises(CallError) as cm:
                self.call(self.MODEL, images=images)
            self.assertEqual(cm.exception.status, "config_invalid")

    def test_self_hosted_server(self):
        out, req = self.call(self.MODEL, env={"FASTINO_BASE_URL": "http://localhost:8000"})
        self.assertEqual(req.full_url, "http://localhost:8000/v1/systemone")
        self.assertNotIn("Authorization", req.headers)
        for base in ("http://gpu.example/v1", "https://u:p@gpu.example/v1", "https://gpu.example/v2"):
            with self.subTest(base=base), settings({"FASTINO_BASE_URL": base}), self.assertRaises(CallError) as cm:
                fastino.glide_endpoint()
            self.assertEqual(cm.exception.status, "config_invalid")

    def test_hosted_needs_key(self):
        with settings({}), self.assertRaises(CallError) as cm:
            fastino.api_key(fastino.glide_endpoint())
        self.assertEqual(cm.exception.status, "auth_missing")

    def test_preflight_and_endpoint_id(self):
        with fixtures.repo({"FASTINO_API_KEY": KEY}):
            with patch("decision_bench.config.load_models", return_value=[self.MODEL]):
                _, _, cfg, _ = runner.prepare(args(model="fastino-glide", run_id=None))
        self.assertEqual(cfg["endpoint_id"], openai_compat.endpoint_id("https://api.fastino.ai/v1/systemone"))


class Decide(unittest.TestCase):
    MODEL = {"id": "fastino-gliner2.5-decide", "provider": "fastino-decide", "model": "fastino/GLiNER-2.5-Decide"}

    def call(self, content, case=CASE):
        body = {"model": "fastino/GLiNER-2.5-Decide", "debug": KEY,
                "choices": [{"message": {"role": "assistant", "content": json.dumps(content)}}],
                "usage": {"prompt_tokens": 30, "completion_tokens": 10}}
        opener = opener_for(body)
        with settings({"FASTINO_API_KEY": KEY}), \
                patch.object(fastino.urllib.request, "build_opener", return_value=opener):
            out = adapters.call(self.MODEL, case, 10)
        return out, opener.open.call_args.args[0]

    def test_option_texts_are_labels_and_scores_become_probabilities(self):
        out, req = self.call({"decision": {"label": "Billing", "confidence": 0.9},
                              "scores": [{"label": "Billing", "confidence": 0.6},
                                         {"label": "Technical", "confidence": 0.2}]})
        sent = json.loads(req.data)
        self.assertEqual(req.full_url, "https://api.fastino.ai/v1/chat/completions")
        self.assertIs(sent["store"], False)
        tasks = sent["schema"]["classifications"]
        self.assertEqual([t["labels"] for t in tasks], [["Billing", "Technical"]] * 2)
        self.assertEqual((tasks[1]["multi_label"], tasks[1]["cls_threshold"]), (True, 0))
        self.assertIn("Choose a team.", sent["messages"][0]["content"])
        self.assertNotIn("PRIVATE_GOLD", req.data.decode())
        self.assertEqual(out["source"], "native-renormalized")
        answers = normalize_answers(out["response"], CASE, out["source"])
        self.assertEqual(answers["q"]["label"], "billing")
        self.assertAlmostEqual(answers["q"]["probabilities"]["billing"], 0.75)
        self.assertEqual(out["usage"]["input_tokens"], 30)
        self.assertNotIn(KEY, json.dumps(out))

    def test_missing_scores_fall_back_to_label_only(self):
        out, _ = self.call({"decision": {"label": "Technical", "confidence": 0.7}})
        self.assertEqual(out["source"], "label-only")
        self.assertEqual(normalize_answers(out["response"], CASE, out["source"])["q"]["label"], "technical")

    def test_label_outside_options_is_invalid(self):
        with self.assertRaises(CallError) as cm:
            self.call({"decision": {"label": "Sales", "confidence": 0.9}})
        self.assertEqual(cm.exception.status, "invalid_output")

    def test_duplicate_option_texts_fall_back_to_keys(self):
        self.assertEqual(fastino.decide_labels({"a": "Same", "b": "Same"}), {"a": "a", "b": "b"})


if __name__ == "__main__":
    unittest.main()
