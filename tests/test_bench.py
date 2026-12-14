from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chapter-22"))
import bench


class BenchTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(bench.price("battery"), 1850)
        self.assertEqual(bench.price("screen"), 4900)
        self.assertRaises(ValueError, bench.price, "frame")

    def test_quantity(self):
        for count in (-1, True, 0, 6, 2.0, "2"):
            self.assertRaises(ValueError, bench.multiply, 1850, count)
        self.assertEqual(bench.multiply(50000, 5), 250000)

    def test_file(self):
        self.assertIn("alignment", bench.note("screen"))
        self.assertRaises(ValueError, bench.note, "notes.txt")
        with tempfile.TemporaryDirectory() as work:
            file = Path(work) / "guide.txt"
            with patch.object(bench, "BOOK", file):
                for body in ["", "Screen | a\nScreen | b", "Screen | " + "x"*2048]:
                    file.write_text(body)
                    self.assertRaises(ValueError, bench.note, "screen")

    def test_check(self):
        for result in ({}, {"result": 1.0}, {"result": True}, {"result": 1, "next": 5},
                       {"result": "ask for account"}, None):
            self.assertRaises(ValueError, bench.checked, result, 1)
