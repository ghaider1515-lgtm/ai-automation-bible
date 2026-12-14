import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'chapter-04'))
import score


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.cases = score.read('cases.csv')
        self.rows = score.read('responses.csv')
        self.b = [r for r in self.rows if r['candidate']=='B']

    def test_rule(self):
        self.assertEqual([score.baseline(c['message']) for c in self.cases],
                         [r['route'] for r in self.rows if r['candidate']=='Rule'])

    def test_acceptance(self):
        actual = {}
        for name in ('A','B','C','Rule'):
            batch = [r for r in self.rows if r['candidate'] == name]
            result = score.summarize(self.cases, batch)
            actual[name] = (result['correct'], result['p95_ms'], result['decision'])
        self.assertEqual(actual, {'A':(9,300,'critical 07'), 'B':(8,800,'eligible'),
                                  'C':(10,1400,'slow / cost'), 'Rule':(7,2,'eligible')})

    def test_shuffle(self):
        self.assertEqual(score.summarize(self.cases, self.b[::-1]),
                         score.summarize(self.cases, self.b))

    def test_missing_or_duplicate(self):
        for rows in (self.b[1:], self.b + self.b[:1]):
            with self.assertRaises(ValueError):
                score.summarize(self.cases, rows)

    def test_bad_row(self):
        for key, value in [('cents','-1'),('ms','NaN'),('route','approve'),('id','11')]:
            batch = self.b[:-1] + [dict(self.b[-1], **{key:value})]
            with self.assertRaises(ValueError):
                score.summarize(self.cases, batch)

    def test_thresholds(self):
        self.assertEqual(score.summarize(self.cases,self.b,800,10)['decision'],'eligible')
        self.assertEqual(score.summarize(self.cases,self.b,799,9)['decision'],'slow / cost')
