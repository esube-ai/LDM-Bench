"""The full model list: every configured model loads, its provider is wired up, and it fails cleanly without keys.

These tests make no network calls and run no model."""
import contextlib
import importlib
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from decision_bench import adapters, config, corpus, runner
from decision_bench.errors import CallError

CLI_PROVIDERS = {"claude-cli", "codex-cli"}


class ModelCatalog(unittest.TestCase):
    def setUp(self):
        self.models = config.load_models()

    def test_at_least_seventy_models_are_configured(self):
        self.assertGreaterEqual(len(self.models), 70)

    def test_every_provider_is_known(self):
        self.assertLessEqual({m["provider"] for m in self.models}, config.PROVIDERS)

    def test_models_doc_is_current(self):
        proc = subprocess.run([sys.executable, str(corpus.ROOT / "scripts/models_doc.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_without_keys_every_http_model_stops_before_any_request(self):
        """Preflight names the missing setting for every model; nothing is sent anywhere."""
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ, {}, clear=True))
            # Ignore a local .env too, wherever a module imported env_value by name.
            for name in ("config", "adapters", "openai_compat", "openrouter_decisions", "sage", "tev1",
                         "kev", "sieve", "prism", "quyet", "drex"):
                module = importlib.import_module(f"decision_bench.{name}")
                if hasattr(module, "env_value"):
                    stack.enter_context(patch.object(module, "env_value", return_value=None))
            stack.enter_context(patch.object(adapters.urllib.request, "build_opener",
                                             side_effect=AssertionError("network")))
            for m in self.models:
                if m["provider"] in CLI_PROVIDERS:
                    continue
                with self.subTest(model=m["id"]), self.assertRaises(CallError) as caught:
                    runner.preflight(m)
                self.assertIn(caught.exception.status, {"auth_missing", "config_missing", "config_invalid"})


if __name__ == "__main__":
    unittest.main()
