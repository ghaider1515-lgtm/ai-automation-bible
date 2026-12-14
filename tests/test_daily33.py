from datetime import datetime,timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-33"))
import daily33 as d


class OfficeTests(unittest.TestCase):
    def test_packet(self):
        text=(d.HERE/"meeting.txt").read_text().strip()
        actual=d.packet(text)
        self.assertEqual(json.loads(json.dumps(actual)),json.loads((d.HERE/"expected.json").read_text()))
        self.assertEqual(actual["outbound"],0)
        self.assertEqual(actual["totals"],{"open":2,"closed":1})
        items=actual["minutes"]
        self.assertEqual(len(items["tasks"]),1)
        self.assertIn("Do not book a room.",items["summary"])
        for ev in items["evidence"]:
            self.assertEqual(text[slice(*ev["span"])],ev["text"])

    def test_no_task(self):
        for sentence in ("Sam will not check by Friday.","Will Sam check by Friday?",
                         "Do not book a room.","Sam will check by Cloudyday."):
            self.assertFalse(d.proposals(sentence)["tasks"])

    def test_conflicts(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/"cases.csv"
            for row in ["A1,closed,late parcel","A2,open,=unsafe","A2,open"]:
                path.write_text("id,status,subject\nA1,open,late parcel\n"+row+"\n")
                self.assertRaises(ValueError,d.load_cases,path)

    def test_boundary(self):
        def hour(n):
            return datetime(2026,4,10,n,tzinfo=timezone.utc)
        self.assertFalse(d.conflict(hour(11),hour(12),[(hour(9),hour(11))]))
        self.assertTrue(d.conflict(hour(10),hour(12),[(hour(9),hour(11))]))
        self.assertRaises(ValueError,d.conflict,hour(11),hour(11),[])
