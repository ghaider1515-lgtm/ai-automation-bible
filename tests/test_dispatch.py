import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chapter-12"))
import dispatch as d


class DispatchTests(unittest.TestCase):
    def test_signature(self):
        key = d.secrets.token_bytes(32)
        signature = d.sign(key, "600", b"{}")
        check = lambda **args: d.verified(**dict(
            dict(key=key, timestamp="600", body=b"{}", signature=signature, now=600),
            **args))
        self.assertTrue(check(now=690))
        self.assertFalse(check(now=691))
        self.assertFalse(check(now=509))
        self.assertFalse(check(timestamp="601"))
        self.assertFalse(check(signature="x"))
        self.assertFalse(check(body=b"{ }"))

    def test_shape(self):
        self.assertEqual(d.parse_event(json.dumps(d.EVENT).encode()), d.EVENT)
        for data in [b"{}", b"[]", b"\xff", b'{"id": "a", "id": "b"}',
                     json.dumps(dict(d.EVENT, ticket=7)).encode(),
                     json.dumps(dict(d.EVENT, kind="other")).encode()]:
            self.assertRaises(ValueError, d.parse_event, data)

    def test_inbox_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "db"
            d.prepare(path)
            self.assertEqual(d.store(path, d.EVENT), "queued")
            d.prepare(path)
            self.assertEqual(d.store(path, d.EVENT), "duplicate")
            self.assertEqual(d.store(path, dict(d.EVENT, ticket="012")), "conflict")
            self.assertEqual(d.store(path, d.EVENT), "duplicate")

    def test_budget(self):
        pauses = []
        def timeout():
            raise TimeoutError()
        self.assertRaises(TimeoutError, d.read_page, timeout, pauses.append, max)
        self.assertEqual(pauses, [0.25, 0.5])

    def test_hint(self):
        pauses = []
        steps = iter([(429, "1", None), (503, None, None), (200, None, "ok")])
        self.assertEqual(d.read_page(steps.__next__, pauses.append, max), "ok")
        self.assertEqual(pauses, [1.25, 0.5])
        for hint in ["3", "25", "date", "-1", ""]:
            self.assertRaises(TimeoutError, d.read_page, lambda: (429, hint, None), self.fail)
        self.assertRaises(ValueError, d.read_page, lambda: (403, None, None), self.fail)

    def test_pages(self):
        self.assertEqual(d.consume(d.PAGES.get), ["007", "009", "011"])
        for page in [{}, {"items": ["1"], "next": None}, {"items": [], "next": "b"},
                     {"items": [], "next": "https://example.invalid"},
                     {"items": ["003", "003"], "next": None}]:
            self.assertRaises(ValueError, d.consume, lambda path: page)
        pages = iter({"items": [], "next": c} for c in "abcdefghij")
        self.assertRaisesRegex(ValueError, "budget", d.consume, lambda path: next(pages))
