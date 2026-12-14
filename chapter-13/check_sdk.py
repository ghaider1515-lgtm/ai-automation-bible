"""Integration tests use actual package objects and synthetic network replies."""
import json
import os
import secrets
import unittest
from unittest.mock import patch
import frontdesk as f
import speech as s


def modified(change):
    def serve(request):
        data = f.replay(request).json()
        change(data)
        return f.httpx2.Response(200, json=data)
    return serve


class SDKTests(unittest.TestCase):
    def test_route(self):
        ledger = []
        with f.connect() as client:
            self.assertEqual(f.route(client, ledger), "status")
        self.assertEqual(ledger[0]["output"], 20)

    def test_unsupported(self):
        def change(data):
            data["output"][0]["content"][0]["text"] = json.dumps(
                {"category": "status", "quote": "Approved for pickup."})
            data["usage"] = None
        ledger = []
        with f.connect(handler=modified(change)) as client:
            self.assertEqual(f.route(client, ledger), "review")
        self.assertIsNone(ledger[0]["input"])

    def test_hold(self):
        for change in [
            lambda data: data.update(status="incomplete"),
            lambda data: data["output"][0].update(
                content=[{"type": "refusal", "refusal": "declined"}]),
            lambda data: data["output"][0]["content"][0].update(text="not JSON")
        ]:
            with f.connect(handler=modified(change)) as client:
                self.assertRaises(ValueError, f.route, client, [])

    def test_rejected_tool(self):
        for change in [
            lambda data: data["output"][0].update(name="other"),
            lambda data: data["output"][0].update(arguments='{"ticket":"009"}'),
            lambda data: data.update(output=data["output"] * 2),
        ]:
            with f.connect(handler=modified(change)) as client:
                self.assertRaises(ValueError, f.lookup, client, [])

    def test_history(self):
        sent = []
        def inspect(request):
            sent.append(json.loads(request.content))
            return f.replay(request)
        ledger = []
        with f.connect(handler=inspect) as client:
            self.assertTrue(f.lookup(client, ledger)["source"]["ready"])
        self.assertEqual(len(ledger), 2)
        self.assertTrue(all(row["store"] is False for row in sent))
        self.assertNotIn("tools", sent[1])
        first, second = sent[1]["input"][-2:]
        self.assertEqual(first["call_id"], second["call_id"])
        self.assertTrue(json.loads(second["output"])["ready"])

    def test_rate_limit(self):
        calls = []
        def limit(request):
            calls.append(1)
            return f.httpx2.Response(429, json={"error": {"message": "slow down"}})
        with f.connect(handler=limit) as client:
            self.assertRaises(f.openai.RateLimitError, f.route, client, [])
        self.assertEqual(len(calls), 1)

    def test_missing_key(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertRaises(ValueError, f.connect, True)
            self.assertRaises(ValueError, s.realtime, "sample")

    def test_socket(self):
        events = [{"type": "session.created"}, *s.fixture()]
        with patch.dict(os.environ, {"OPENAI_API_KEY": secrets.token_hex(12)}):
            with patch("websockets.sync.client.connect") as connect:
                socket = connect.return_value.__enter__.return_value
                socket.recv.side_effect = [json.dumps(event) for event in events]
                pcm, usage = s.realtime(s.SCRIPTS["hold"])
                self.assertEqual(len(pcm), 12000)
                request = json.loads(socket.send.call_args.args[0])
                self.assertEqual(request, s.request(s.SCRIPTS["hold"]))
                self.assertEqual(usage["total_tokens"], 48)


if __name__ == "__main__":
    unittest.main(verbosity=2)
