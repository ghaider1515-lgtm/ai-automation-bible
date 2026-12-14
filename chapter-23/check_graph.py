"""Verify each transition in a new Python process, including a crash after commit."""
from contextlib import closing
from pathlib import Path
from subprocess import run
import sys
import sqlite3
from tempfile import TemporaryDirectory
import unittest

PROGRAM = Path(__file__).resolve().with_name("recovery.py")


class RestartTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.queue = self.folder / ".lab23" / "queue.db"

    def step(self, job, action, phrase, code=0):
        p = run([sys.executable, str(PROGRAM), job, action], cwd=self.folder, timeout=20,
                capture_output=True, text=True)
        self.assertEqual(p.returncode,code,p.stderr)
        self.assertIn(phrase,p.stderr if code else p.stdout)

    def rows(self):
        with closing(sqlite3.connect(self.queue)) as db:
            return db.execute("SELECT * FROM queue ORDER BY job").fetchall()

    def test_approval(self):
        self.step("S1","approve","does not match",1)
        self.step("S1","start","save locally")
        self.assertFalse(self.queue.exists())
        self.step("S1","approve","draft saved")
        self.step("S1","approve","does not match",1)
        self.assertEqual(len(self.rows()),1)

    def test_rejection(self):
        self.step("S1","start","save locally")
        self.step("S1","reject","needs review")
        self.step("S2","start","needs review")
        self.assertFalse(self.queue.exists())

    def test_replay(self):
        self.step("D2","fail","queue committed",1)
        self.assertEqual(self.rows(),[("D2","R50 2900")])
        self.step("D2","retry","record saved")
        self.assertEqual(self.rows(),[("D2","R50 2900")])
        self.step("D2","retry","does not match",1)

    def test_documents(self):
        self.step("D1","start","record saved")
        self.step("D3","start","needs review")
        self.assertEqual(self.rows(),[("D1","R48 2300")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
