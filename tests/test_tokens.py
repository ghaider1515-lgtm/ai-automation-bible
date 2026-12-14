import math
from pathlib import Path
import subprocess
import sys
import unittest

LAB = Path(__file__).resolve().parents[1] / 'chapter-03'
sys.path.insert(0, str(LAB))
import tokens


class TokenTests(unittest.TestCase):
    def test_round_trip(self):
        vocab = ('re', 'check', 'recheck', ' fee')
        pieces = tokens.segment('recheck fee', vocab)
        self.assertEqual(pieces, ['recheck', ' fee'])
        self.assertEqual(''.join(pieces), 'recheck fee')

    def test_reject_no_progress(self):
        for vocab in [('',), ('other',)]:
            with self.assertRaises(ValueError):
                tokens.segment('fee', vocab)

    def test_attention(self):
        weights, mixed = tokens.attend(1, [0, math.log(7), math.log(2)], [0, 10, 5])
        self.assertAlmostEqual(sum(weights), 1)
        self.assertAlmostEqual(mixed, 8)
        self.assertAlmostEqual(weights[1], 0.7)
        self.assertAlmostEqual(tokens.attend(0, [1,2,3], [0,10,5])[1], 5)
        with self.assertRaises(ValueError):
            tokens.attend(0, [1], [])

    def test_numerical_stability(self):
        self.assertEqual(tokens.softmax([5000,5000]), [0.5,0.5])
        for t in (-1, 0, float('nan')):
            with self.assertRaises(ValueError):
                tokens.softmax([0], t)
        self.assertGreater(tokens.softmax([1,0],0.5)[0], tokens.softmax([1,0])[0])

    def test_nucleus(self):
        dist = {'b':0.25,'c':0.15,'a':0.6}
        self.assertEqual(tokens.nucleus(dist, 0.6), {'a':1.0})
        self.assertAlmostEqual(tokens.nucleus(dist, 0.8)['b'], 5/17)
        with self.assertRaises(ValueError):
            tokens.nucleus({'a':0.8}, 1)

    def test_budget(self):
        self.assertEqual(tokens.room(2048,512,180,412,900),44)
        self.assertEqual(tokens.room(2048,512,180,412,900,80),-36)
        with self.assertRaises(ValueError):
            tokens.room(200,-1)

    def test_reader_command(self):
        actual = subprocess.check_output([sys.executable, LAB / 'tokens.py'], text=True)
        self.assertEqual(actual, (LAB / 'expected.md').read_text().split('~~~')[1].strip()+'\n')
