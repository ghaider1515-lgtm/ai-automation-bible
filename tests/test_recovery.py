import sqlite3
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chapter-23"))
import records


class DecisionTests(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(records.choose({"reads":0}), "read")
        for parts, route in [("","supplement"),("2300","store"),("conflict","hold"),
                             ("50001","hold"),("2.5","hold"),("0","hold"),("0050","store")]:
            self.assertEqual(records.choose(dict(reads=1,ticket="R50",parts=parts)),route)

    def test_exhausted(self):
        self.assertEqual(records.choose(dict(reads=2,ticket="R50",parts="")),"hold")

    def test_collision(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            records.save(path, "D1", "A")
            records.save(path, "D1", "A")
            self.assertRaises(ValueError,records.save,path,"D1","B")
            db = sqlite3.connect(path/"queue.db")
            try:
                self.assertEqual(db.execute("SELECT * FROM queue").fetchall(),[("D1","A")])
            finally:
                db.close()

    def test_conflict(self):
        self.assertEqual(records.extract("D3","parts"),"conflict")
        self.assertRaises(ValueError,records.extract,"other","parts")
