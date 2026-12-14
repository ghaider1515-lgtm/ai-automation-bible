import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

lab = Path(__file__).resolve().parents[1] / "chapter-11"
sys.path.insert(0, str(lab))
from convert import convert

header = "ticket,part,units\n"


class PartsTests(unittest.TestCase):
    def run_lab(self, source):
        return subprocess.run(
            [sys.executable, lab / "convert.py"], capture_output=True,
            env={**os.environ, "PARTS_FILE": str(source)}, text=True)

    def test_sample(self):
        run = self.run_lab(lab / "parts.csv")
        self.assertEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout),
                         json.loads((lab / "expected.json").read_text(encoding="utf-8")))

    def test_default(self):
        env = os.environ.copy()
        env.pop("PARTS_FILE", None)
        raw = subprocess.check_output([sys.executable, lab / "convert.py"], env=env)
        self.assertEqual(json.loads(raw)["accepted"][1]["part"], "Café sign")

    def test_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "sample.csv"
            for contents in [None, b"bad\n", b"\xff", (header + 'A,"x,1').encode()]:
                if contents is not None:
                    source.write_bytes(contents)
                run = self.run_lab(source)
                self.assertEqual(run.returncode, 1)
                self.assertFalse(run.stdout)
                self.assertNotIn(str(source), run.stderr)

    def test_retry_bad_row(self):
        batch = convert(io.StringIO(header + 'A,X,0\n A , X ,003\nA,Y,2\n'))
        self.assertEqual(batch["accepted"], [{"ticket":"A", "part":"X", "units":3}])
        self.assertEqual([i["record"] for i in batch["issues"]], [1, 3])

    def test_invalid(self):
        for row in ["A,B,1,2", "A,B", ",B,1", "A, ,2", "A,B,-1",
                    "A,B,1.1", "A,B,１２", "A,B,0000", "A,B,1_2"]:
            data = convert(io.StringIO(header + row))
            self.assertEqual(len(data["issues"]), 1)
            self.assertEqual(data["accepted"], [])

    def test_numbering(self):
        batch = convert(io.StringIO(header + 'A,"B\nC",999\n\nD,E,0\n'))
        self.assertEqual(batch["accepted"][0]["part"], "B\nC")
        self.assertEqual(batch["issues"][0]["record"], 2)
        self.assertRaises(csv.Error, convert, io.StringIO(header + 'A,"B,1'))

    def test_summary(self):
        from summary import summarize
        with (lab / "parts.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(summarize(convert(f)), {"records": 6, "units": 6})
        self.assertEqual(summarize(convert(io.StringIO(header))),
                         {"records": 0, "units": 0})
