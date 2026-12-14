from pathlib import Path
import sys
import unittest
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-39"))
import policy39 as p


class Policy(unittest.TestCase):
    def test_missing(self):
        for actor in ({},p.BASE | {"tenant":None},p.BASE | {"role":"viewer"}):
            self.assertEqual(p.gate(actor,p.CASE,p.REQUEST),"deny")
        self.assertEqual(p.gate(p.BASE,p.CASE,p.REQUEST|{"recipient":"sample"}),"deny")

    def test_scope(self):
        self.assertEqual(p.gate(p.BASE,p.CASE|{"purpose":"marketing"},p.REQUEST),"deny")
        for revision in [True,4.0,3,None]:
            self.assertEqual(p.gate(p.BASE,p.CASE,{"action":"draft","revision":revision}),"hold")

    def test_retention(self):
        day = p.date(2027,3,1)
        for hold in [True,None,"no"]:
            self.assertEqual(p.retention({"expires":"2027-01-01","hold":hold},day),"check hold")
        self.assertEqual(p.retention({"hold":False},day),"check schedule")
        self.assertEqual(p.retention({"expires":"2027-03-02","hold":False},day),"keep")

    def test_drill(self):
        expected = json.loads(Path(p.__file__).with_name("expected.json").read_text())
        self.assertEqual(p.drill(),expected)
        with self.assertRaises(ValueError):
            p.parity([{"set":"plain","correct":1}])
