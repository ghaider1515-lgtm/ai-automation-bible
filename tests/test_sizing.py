import json
from pathlib import Path
import statistics
import sys
import unittest

lab = Path(__file__).resolve().parents[1] / "chapter-20"
sys.path.insert(0,str(lab))
import size_model as s
import latency as timing


class SizingTests(unittest.TestCase):
    def test_weights(self):
        self.assertEqual([s.weight_bytes(n*10**9,4)/10**9 for n in s.SIZES],
                         [0.5,1.5,3.5,4,7,16,35])
        self.assertEqual(s.weight_bytes(3,4),2)
        self.assertEqual(s.weight_bytes(70*10**9,32), 280*10**9)

    def test_cache(self):
        self.assertEqual(s.kv_bytes(32,8,128,4096,1,2), 2**29)
        self.assertEqual(s.kv_bytes(32,8,128,8192,4,2), 4*2**30)
        self.assertRaises(ValueError,s.kv_bytes,32,8,-1,4096,1,2)
        self.assertRaises(ValueError,s.weight_bytes,True,16)

    def test_times(self):
        self.assertEqual(timing.intervals(0,[0.25,0.50,0.75]),(250,4))
        for values in [[2],[2,2],[3,2]]:
            self.assertRaises(ValueError,timing.intervals,0,values)

    def test_measured(self):
        sample=json.loads((lab/"sample.json").read_text())
        self.assertEqual(len(sample["runs"]),6)
        self.assertTrue(sample["runs"][0]["warmup"])
        for row in sample["runs"]:
            self.assertEqual(len(row["ids"]),24)
            stamps=[t/1000 for t in row["timestamps_ms"]]
            first, rate=timing.intervals(0,stamps)
            self.assertAlmostEqual(first,row["first_ms"])
            self.assertAlmostEqual(rate,row["decode_tps"])
            self.assertGreaterEqual(row["elapsed_ms"],row["timestamps_ms"][-1])
        for name, median in sample["median"].items():
            self.assertEqual(median,statistics.median(
                row[name] for row in sample["runs"] if not row["warmup"]))
