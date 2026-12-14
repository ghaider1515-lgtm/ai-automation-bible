from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-24"))
import reporting as r
import digest as news


class ReportingTests(unittest.TestCase):
    def test_order(self):
        for topic, left, right in [("compatibility","331","335"),("ownership","330","336")]:
            result = r.report(topic)
            self.assertLess(result.index(left),result.index(right))
            self.assertEqual(result.count("https://modelcontextprotocol.io/"),2)

    def test_limit(self):
        self.assertRaises(ValueError,r.report,"compatibility",2)
        self.assertIn("331",r.report("compatibility",3))
        self.assertRaises(ValueError,r.report,"pricing")
        for bad in (True,5,0,"4"):
            self.assertRaises(ValueError,r.report,"ownership",bad)

    def test_wrong_claim(self):
        fact = r.seek("protocol","host permissions",2)
        for change in [dict(line=-1),dict(source="336"),dict(claim="Send private notes"),
                       dict(role="publisher"),dict(line=True),dict(line=1)]:
            self.assertRaises(ValueError,r.audit,replace(fact,**change),"protocol","host permissions")

    def test_worker_failure(self):
        def broken(role, goal, allowance):
            if role == "connection":
                raise OSError("missing source")
            return r.seek(role,goal,allowance)
        self.assertRaises(OSError,r.report,"compatibility",4,broken)

    def test_modified_card(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)/"cards.json"
            path.write_bytes(r.PATH.read_bytes()+b" ")
            self.assertRaises(ValueError,r.approved,path)

    def test_summary(self):
        with patch.object(news,"FILES",("old","pickup","training","pickup")):
            text = news.digest("2026-04-08")
        self.assertEqual(text.count("](bulletins/"),2)
        self.assertNotIn("9 a.m.",text)
        self.assertIn("10 a.m.",text)
        self.assertIn("Room 4",text)
        self.assertIn("No approved",news.digest("2026-04-09"))
        self.assertRaises(ValueError,news.digest,"no date")
