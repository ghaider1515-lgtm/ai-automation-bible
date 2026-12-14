import unittest
import sys
from pathlib import Path
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-34"))
import desk34 as d


class Desk(unittest.TestCase):
    def setUp(self):
        self.lead = d.INBOX[0]
        self.rights = d.DATA["sales"]["L-01"]
        self.shown = d.proposal(self.lead, self.rights)
        self.db = d.crm()
        self.addCleanup(self.db.close)

    def apply(self, approved=True, **changes):
        return d.apply_review(self.db, self.shown, self.lead,
                              self.rights | changes, approved)

    def test_replay(self):
        self.assertEqual(self.apply(False), "held")
        self.assertEqual(self.apply(requested=False), "held")
        self.assertEqual(self.apply(revision=3), "changed")
        self.assertEqual(self.apply(), "updated locally")
        self.assertEqual(self.apply(), "already processed")

    def test_rollback(self):
        self.db.execute("DELETE FROM contacts")
        self.db.commit()
        with self.assertRaises(LookupError):
            self.apply()
        self.assertEqual(self.db.execute("SELECT * FROM reviews").fetchall(), [])

    def test_contract(self):
        self.shown["body"]["properties"]["other"] = "ignore"
        self.assertEqual(self.apply(), "changed")
        self.assertEqual(self.apply(crm="yes"), "held")
        self.assertEqual(d.qualify({"permission":1}, {}), "skip")
        with self.assertRaises(ValueError):
            self.apply(contact="../bad")

    def test_manual(self):
        self.assertEqual(d.support("billing help")["queue"], "billing")
        self.assertEqual(d.support("agent for billing")["queue"], "supervisor")
        self.assertEqual(d.support("reserve fund")["queue"], "triage")

    def test_counts(self):
        with self.assertRaises(ValueError):
            d.feedback(["x"], lambda _: [])
        self.assertEqual(d.feedback(["x"], lambda _: [{"label":"POSITIVE"}]),
                         {"POSITIVE": 1})

    def test_fixture(self):
        report = json.loads((d.HERE/"expected.json").read_text())
        self.assertEqual(report["support"], list(d.thread(d.DATA["turns"])))
        self.assertEqual(report["sales"], [d.proposal(x,d.DATA["sales"].get(x["id"],{}))
                                          for x in d.INBOX])
