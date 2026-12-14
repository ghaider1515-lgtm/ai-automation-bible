import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

LAB=Path(__file__).resolve().parents[1]/'chapter-10'
sys.path.insert(0,str(LAB))
import choose


class OfficeTests(unittest.TestCase):
    def setUp(self):
        with (LAB/'choices.csv').open(newline='') as f:
            self.rows=list(csv.DictReader(f))

    def test_estimate(self):
        self.assertEqual([choose.assess(r) for r in self.rows],
                         [600,'hold: approved','hold: owner',690])
        self.assertEqual(choose.assess(self.rows[0],months=3),choose.assess(self.rows[3],months=3))

    def test_gates(self):
        self.assertEqual(choose.assess({'approved':'yes','owner':'yes'}),'hold: export_test')
        with self.assertRaises(ValueError):
            choose.assess(self.rows[0],hourly='NaN')

    @unittest.skipUnless(shutil.which('node'),'Node unavailable')
    def test_native_logic(self):
        with (LAB/'sample.csv').open() as f:
            rows=list(csv.reader(f))[1:]
        js = (LAB/'Code.gs').read_text()
        js += '\nconst rows='+json.dumps(rows)+';\n'
        js += """
const assert = require('node:assert/strict');
assert.deepEqual(BENCHROUTE(rows).flat(),['Repair','Shift lead','Hold locally','Check service','Repair']);
assert.deepEqual(BENCHROUTE([rows[0],rows[0]]).flat(),['Check ID','Check ID']);
assert.deepEqual(BENCHROUTE([['','','','']]),[['']]);
assert.throws(()=>BENCHROUTE([['x']]));
assert.throws(()=>BENCHROUTE(Array(201).fill(rows[0])));
"""
        subprocess.run(['node','-e',js],check=True,timeout=10)
