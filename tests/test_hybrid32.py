from copy import deepcopy
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-32"))
import hybrid32 as h


class HybridTests(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/"test.db"
        self.db = sqlite3.connect(self.path)
        h.setup(self.db)
        self.addCleanup(self.db.close)
        self.cases = deepcopy(h.CASES)

    def test_boundary(self):
        remote = Mock()
        for case,expected in [("A","approved locally"),("C","cloud denied"),("D","manual classification")]:
            self.assertEqual(h.run(self.db,case,gateway=remote,approve=lambda x:True),expected)
        remote.assert_not_called()
        self.assertEqual(self.db.execute("SELECT * FROM results").fetchall(),[("A",1,"track")])

    def test_revoke(self):
        remote = Mock()
        self.assertEqual(h.run(self.db,"B",online=False),"queued locally")
        self.db.close()
        self.cases["B"]["external"] = False
        with sqlite3.connect(self.path) as reopened:
            self.addCleanup(reopened.close)
            self.assertEqual(h.run(reopened,"B",cases=self.cases,gateway=remote),"cloud denied")
            self.assertFalse(reopened.execute("SELECT * FROM pending").fetchall())
        remote.assert_not_called()

    def test_version(self):
        h.run(self.db,"B",online=False)
        self.cases["B"]["revision"] += 1
        self.assertEqual(h.run(self.db,"B",cases=self.cases),"stale queue entry")

    def test_failure(self):
        uncertain = Mock(side_effect=TimeoutError())
        self.assertEqual(h.run(self.db,"B",gateway=uncertain),"reconcile unknown usage")
        self.assertEqual(h.run(self.db,"B",gateway=uncertain),"already attempted")
        self.assertEqual(uncertain.call_count,1)
        self.assertEqual(self.db.execute("SELECT state,micro FROM usage").fetchone(),("reserved",2304))

    def test_hold(self):
        call = Mock()
        small = dict(h.SETTINGS,budget_micro_usd=2303)
        self.assertEqual(h.run(self.db,"B",gateway=call,settings=small),"budget hold")
        call.assert_not_called()

    def test_refusal(self):
        seen = []
        self.assertEqual(h.run(self.db,"B",approve=seen.append),"discarded")
        self.assertEqual(seen,[h.ACTIONS["inspect"]])
        self.assertEqual(self.db.execute("SELECT micro FROM usage").fetchone(),(220,))
        self.assertIsNone(self.db.execute("SELECT * FROM results").fetchone())

    def test_bad_fields(self):
        for i,reply in enumerate([{"action":"track"},{"action":"inspect","text":"send"},None]):
            self.cases["B"]["revision"] = i+1
            result = h.run(self.db,"B",cases=self.cases,gateway=lambda _: (reply,150,10),
                           approve=lambda _:True)
            self.assertEqual(result,"invalid response")
        self.assertFalse(self.db.execute("SELECT * FROM results").fetchall())
