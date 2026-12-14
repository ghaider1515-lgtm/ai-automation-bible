import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-36"))
import studio36 as s


class Studio(unittest.TestCase):
    def test_packet(self):
        report = s.build(s.BRIEF)
        self.assertEqual(report,json.loads((s.HERE/"expected.json").read_text()))
        self.assertEqual(report["publications"],0)
        self.assertFalse(report["audio"]["publish"])
        self.assertEqual([r["date"] for r in report["calendar"]],
                         ["2027-02-08","2027-02-10","2027-02-12"])

    def test_change(self):
        changed = s.BRIEF | {"revision":4}
        for row in s.build(s.BRIEF)["locales"].values():
            self.assertEqual(s.valid_version(changed,row),"stale")
            self.assertFalse(row["flags"])
            self.assertEqual(row["state"],"bilingual review")
        with self.assertRaises(ValueError):
            s.build(changed)

    def test_visual(self):
        xml = ET.fromstring(s.diagram(s.BRIEF))
        self.assertEqual(len(xml.findall(".//{*}g/{*}rect")),4)

    def test_bad_generation(self):
        report = s.build(s.BRIEF,lambda _: "es es es")
        row = report["locales"]["de-DE"]
        self.assertIn("repetition on line 3",row["flags"])
        self.assertIn("material",row["flags"])
        self.assertIn("numbers on line 2",row["flags"])
        self.assertNotIn("es es es",str(report["calendar"]))

    def test_audio(self):
        with self.assertRaises(ValueError):
            s.build(s.BRIEF,clip=Path("missing.wav"))
        with self.assertRaises(ValueError):
            s.audio(s.SCRIPT.replace("not ",""),True)
        with self.assertRaises(ValueError):
            s.audio(s.SCRIPT,False)
