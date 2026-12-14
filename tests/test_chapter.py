import csv
from pathlib import Path
import subprocess
import sys
import unittest


class PolicyTests(unittest.TestCase):
    def test_policy_contrast(self):
        lab = Path(__file__).resolve().parents[1] / 'chapter-02'
        output = subprocess.check_output([sys.executable, lab / 'compare.py'], text=True)
        self.assertEqual(output, (lab / 'expected.csv').read_text())
        rows = list(csv.DictReader(output.splitlines()))
        self.assertEqual([row['case'] for row in rows if row['result'] != 'match'], ['B','G'])
        self.assertEqual(rows[-1]['result'], 'missed exception')
