from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-26"))
import recall26 as lab
import tune


class RecallTests(unittest.TestCase):
    def test_expiry(self):
        memory = lab.Memory()
        memory.remember("A","1","loan",0)
        self.assertIsNone(memory.recall("B","1",1))
        self.assertIsNone(memory.recall("A","2",1))
        self.assertEqual(memory.recall("A","1",14),"loan")
        self.assertIsNone(memory.recall("A","1",15))
        self.assertFalse(memory.entries)

    def test_sweep(self):
        memory = lab.Memory()
        memory.remember("A","1","loan",0)
        memory.remember("B","1","returns",7)
        memory.sweep(15)
        self.assertEqual(list(memory.entries),[("B","1")])
        self.assertRaises(ValueError,memory.remember,"A","1","private",22)

    def test_rewrite(self):
        self.assertIn("loan-v1, sentence 1",lab.search(next(iter(lab.REWRITES))))
        self.assertFalse(lab.search("When is lunch?"))

    def test_split(self):
        for split, n in [("train",8), ("dev",2), ("test",4)]:
            for label in tune.LABELS:
                count = sum(r["split"]==split and r["label"]==label for r in tune.dataset())
                self.assertEqual(count,n)
