"""Explicit loopback tests, separate from offline unit tests."""
from pathlib import Path
import tempfile
import unittest
import dispatch as d


class LoopbackTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "store.db"

    def test_client(self):
        with d.desk(self.path) as s:
            self.assertEqual(s.server_address[0], "127.0.0.1")
            self.assertEqual(d.exchange(s.server_port, "GET", "/parts", {})[0], 403)
            delays = []
            self.assertEqual(d.collect(s, delays.append), ["007", "009", "011"])
            self.assertEqual(s.reads, 3)
            self.assertTrue(1 <= delays[0] <= 1.25)

    def test_restart(self):
        with d.desk(self.path) as s:
            self.assertEqual(d.deliver(s, d.EVENT)[2], "queued")
        with d.desk(self.path) as s:
            self.assertEqual(d.deliver(s, d.EVENT)[2], "duplicate")
            self.assertEqual(d.deliver(s, dict(d.EVENT, ticket="012"))[0], 409)
            self.assertEqual(d.deliver(s, d.EVENT, offset=-600)[0], 403)
            self.assertEqual(d.deliver(s, {})[0], 400)
            self.assertEqual(d.deliver(s, {"long": "x" * 4096})[0], 413)
            self.assertEqual(d.deliver(s, dict(d.EVENT, id="evt-43"))[2], "queued")

    def test_change_bytes(self):
        with d.desk(self.path) as s:
            ts = str(int(d.time.time()))
            headers = {"Content-Type": "application/json", "X-Time": ts,
                       "X-Signature": d.sign(s.key, ts, b"{}")}
            reply = d.exchange(s.server_port, "POST", "/events", headers, b"{ }")
            self.assertEqual(reply[0], 403)

    def test_challenge(self):
        with d.desk(self.path) as s:
            events = [d.EVENT, dict(d.EVENT, id="evt-43", ticket="009"),
                      d.EVENT, dict(d.EVENT, ticket="011")]
            self.assertEqual([d.deliver(s, event)[2] for event in events],
                             ["queued", "queued", "duplicate", "conflict"])
        with d.closing(d.sqlite3.connect(self.path)) as db:
            rows = db.execute("SELECT * FROM inbox ORDER BY id").fetchall()
        self.assertEqual(rows, [("evt-42", "007"), ("evt-43", "009")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
