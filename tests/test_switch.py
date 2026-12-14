import json
import os
from pathlib import Path
import secrets
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chapter-14"))
import switchboard as s


class ProviderTests(unittest.TestCase):
    def test_local(self):
        for name in s.HOST:
            config = dict(s.CONFIG, preferred=name, backup=None)
            result = [s.run(c, config)[0] for c in s.CASES]
            self.assertEqual(result, s.SIMULATED[name])
            self.assertEqual(sum(a == b["expected"] for a,b in zip(result, s.CASES)), 3)
        self.assertRaises(s.Hold, s.run, {"text": "outside"})

    def test_gates(self):
        self.assertEqual(s.run(s.CASES[0], dict(s.CONFIG, approved=[])), ("hold", []))
        self.assertEqual(s.run(s.CASES[0], task="send"), ("hold", []))

    def test_unavailable(self):
        def down(*args):
            raise s.Unavailable()
        for config, count in [(s.CONFIG, 2), (dict(s.CONFIG, backup="claude"), 1),
                              (dict(s.CONFIG, approved=["claude"]), 1)]:
            label, receipts = s.run(s.CASES[0], config, down)
            self.assertEqual(label, "hold")
            self.assertEqual(len(receipts), count)
            self.assertIsNone(receipts[0]["input"])

    def test_stop(self):
        for error in (TimeoutError, ValueError, s.Hold):
            def stop(*args):
                raise error("denied")
            result, ledger = s.run(s.CASES[0], send=stop)
            self.assertEqual(result, "hold")
            self.assertEqual(len(ledger), 1)

    def test_output(self):
        for response in ["garbage", '{"route":"go"}', '{"route":"review","tool":1}',
                         '{"route":"status","route":"review"}']:
            def malformed(*args):
                raw = s.mock(*args)
                raw["content"][0]["text"] = response
                return raw
            label, ledger = s.run(s.CASES[1], send=malformed)
            self.assertEqual(label, "hold")
            self.assertEqual(len(ledger), 1)
            self.assertEqual(ledger[0]["output"], 8)

    def test_aborted(self):
        for name, edit in [("claude", {"stop_reason": "refusal"}),
                           ("gemini", {"status": "incomplete"}),
                           ("gemini", {"steps": [{"type": "function_call"}]})]:
            def bad(*args):
                return {**s.mock(*args), **edit}
            label, ledger = s.run(s.CASES[1], dict(s.CONFIG, preferred=name), bad)
            self.assertEqual((label, len(ledger)), ("hold", 1))

    def test_transports(self):
        for name in s.HOST:
            key = secrets.token_hex(16)
            with patch.dict(os.environ, {s.KEY[name]: key}, clear=True), patch(
                    "http.client.HTTPSConnection") as factory:
                conn = factory.return_value
                response = conn.getresponse.return_value
                response.status = 200
                response.read.return_value = json.dumps(s.mock(name, None, "A")).encode()
                label, receipts = s.run(s.CASES[0], dict(s.CONFIG, preferred=name), s.live)
                self.assertEqual(label, "status")
                self.assertNotIn(key, json.dumps(receipts))
                factory.assert_called_once_with(s.HOST[name], timeout=15)
                method, path, body, headers = conn.request.call_args.args
                self.assertEqual(method, "POST")
                data = json.loads(body)
                self.assertNotIn(key, path + body.decode())
                if name == "claude":
                    self.assertEqual(headers["Authorization"], "Bearer " + key)
                    self.assertEqual(data["output_config"]["format"]["schema"], s.SCHEMA)
                    self.assertIsNone(receipts[0]["provider_total"])
                else:
                    self.assertEqual(headers["x-goog-api-key"], key)
                    self.assertEqual(data["response_format"]["schema"], s.SCHEMA)
                    self.assertFalse(data["store"])
                    self.assertEqual(receipts[0]["provider_total"], 95)
                conn.close.assert_called_once()

    def test_fallback(self):
        def outage(name, *args):
            if name == "claude":
                raise s.Unavailable()
            return s.mock(name, *args)
        result, ledger = s.run(s.CASES[2], send=outage)
        self.assertEqual(result, "status")
        self.assertEqual([r["state"] for r in ledger], ["unavailable", "valid"])
        self.assertIsNone(ledger[0]["input"])
        self.assertEqual(ledger[1]["reported"]["total_thought_tokens"], 6)

    def test_http_policy(self):
        with patch.dict(os.environ, {s.KEY[n]: secrets.token_hex(16) for n in s.HOST},
                        clear=True), patch("http.client.HTTPSConnection") as factory:
            response = factory.return_value.getresponse.return_value
            for code in (401, 403, 429, 500, 502, 503, 504):
                response.status = code
                result, ledger = s.run(s.CASES[0], send=s.live)
                self.assertEqual(result, "hold")
                self.assertEqual(len(ledger), 2 if code in (502,503,504) else 1)
