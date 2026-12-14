from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-27"))
import hosting27 as h


class HostingTests(unittest.TestCase):
    def test_profiles(self):
        for row, target in zip(h.PLAN["rows"],[(1,"8.60","28.00"),(4,"48.00","88.00"),
                                                (20,"488.00","408.00")]):
            ans = h.estimate(row)
            self.assertEqual((ans["workers"],ans["usage_usd"],ans["fixed_usd"]),target)

    def test_steps(self):
        self.assertEqual(h.workers(60,4,60),4)
        self.assertEqual(h.workers(61,4,60),5)
        self.assertEqual(h.workers(5,4,10),3)
        self.assertRaises(ValueError,h.workers,1,11,10)
        self.assertRaises(ValueError,h.workers,True,1,1)

    def test_crossover(self):
        row = dict(h.PLAN["rows"][1],jobs=200000)
        result = h.estimate(row)
        self.assertEqual(result["fixed_usd"],result["usage_usd"])
        self.assertRaises(ValueError,h.estimate,row,dict(h.PLAN,request="0"))
