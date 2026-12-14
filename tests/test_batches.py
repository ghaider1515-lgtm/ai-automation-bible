from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'chapter-08'))
import batches


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.batch = batches.load('leads.json')
        self.rows = batches.load('samples.json')
        self.expected = batches.load('expected.json')

    def test_permission_check_before_call(self):
        calls = []
        def label(key, scope):
            calls.append(key)
            return batches.load('answers.json').get(key)
        result = batches.qualify(self.batch,label)
        self.assertEqual(calls,['L-01','L-03','L-04'])
        self.assertEqual(result,self.expected['requests'])
        self.assertEqual(sum(map(len,result['groups'].values())),4)

    def test_deny_ambiguous_permission(self):
        for value in (1,'true',None):
            self.batch['requests'][0]['permission'] = value
            result = batches.qualify(self.batch,lambda k,s:'unknown')
            self.assertIn('L-01',result['groups']['no processing'])

    def test_timeout_survives(self):
        def fail(key,scope):
            if key=='L-03':
                raise TimeoutError()
            return 'unexpected'
        groups = batches.qualify(self.batch,fail)['groups']
        self.assertEqual(groups['retry pending'],['L-03'])
        self.assertEqual(groups['review'],['L-01','L-04'])

    def test_duplicates(self):
        self.batch['requests'] *= 2
        with self.assertRaises(ValueError):
            batches.qualify(self.batch,lambda k,s:self.fail('called before validation'))

    def test_invoice(self):
        good,bad = self.rows['invoices']
        self.assertEqual(batches.check_invoice(good),'approval pending')
        self.assertEqual(batches.check_invoice(bad),'check arithmetic')
        good['fields']['subtotal'] = '1.01'
        self.assertEqual(batches.check_invoice(good),'check source')
        good['fields']['subtotal'] = 'NaN'
        self.assertEqual(batches.check_invoice(good),'check extraction')

    def test_planner(self):
        rows = self.rows['content']
        self.assertEqual([batches.plan(r) for r in rows],['editor review','needs facts'])
