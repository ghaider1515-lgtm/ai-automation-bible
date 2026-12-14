import csv
import json
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'projects/inbox'
BUDGET = ROOT / 'cost-calculator'
sys.path[:0] = [str(LAB), str(BUDGET)]
import inbox
import estimate


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.rates = estimate.read_rates(BUDGET / 'rates.csv')

    def test_manual_calculation(self):
        result = estimate.estimate(self.rates, 100)
        self.assertEqual(result['api'], Decimal('28.83'))
        self.assertEqual(result['dedicated_gpu'], 381)
        self.assertEqual(result['no_code_plus_api'], Decimal('53.83'))
        self.assertEqual(round(result['desktop'], 2), Decimal('73.83'))

    def test_sensitivity(self):
        before = estimate.estimate(self.rates, 100)
        self.rates['output_tokens'] *= 2
        after = estimate.estimate(self.rates, 100)
        for key, change in [('api', '2.40'), ('hybrid', '0.48'), ('desktop', '0')]:
            self.assertEqual(after[key] - before[key], Decimal(change))

    def test_excess_actions(self):
        self.assertEqual(estimate.estimate(self.rates, 1000)['no_code_plus_api'],
                         Decimal('284.30'))

    def test_invalid_values(self):
        raw = (BUDGET / 'rates.csv').read_text()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'params.csv'
            for value in ('-1', 'NaN', 'Infinity', '1.2', 'unknown', ''):
                path.write_text(raw.replace('cloud_share,0.2', 'cloud_share,' + value))
                with self.assertRaises(ValueError):
                    estimate.read_rates(path)

    def test_malformed_template(self):
        raw = (BUDGET / 'rates.csv').read_text()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'params.csv'
            for text in (raw + 'days,1,d\n', raw.replace('life_months,36','life_months,0'),
                         raw.replace('days,30','days,1'), raw.split('storage_gb')[0]):
                path.write_text(text)
                with self.assertRaises(ValueError):
                    estimate.read_rates(path)

    def test_bad_volume(self):
        for value in (True, -1, 0, 2.5):
            with self.assertRaises(ValueError):
                estimate.estimate(self.rates, value)


class InboxTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((LAB / 'config.json').read_text())
        self.messages = json.loads((ROOT / 'datasets/inbox.json').read_text())
        with (LAB / 'training.csv').open() as stream:
            self.router = inbox.Router(csv.DictReader(stream))

    def run_lab(self, records):
        return inbox.process(records, self.router, self.config, True)

    def test_routes(self):
        results = self.run_lab(self.messages)
        self.assertEqual([r['queue'] for r in results],
                         ['repair','billing','shipping','review','review','billing'])
        self.assertTrue(all(r['status'] == 'needs_review' for r in results))
        self.assertFalse(any('draft' in r for r in results[3:5]))
        self.assertNotIn('promise', results[-1]['draft'])

    def test_repeat_single_word(self):
        self.assertEqual(self.router.route('charge charge charge', self.config), 'review')

    def test_mixed_evidence(self):
        self.assertEqual(self.router.route('parcel tracking delivery card', self.config),
                         'review')

    def test_bad_input(self):
        for record in (None, {}, {'id':'OK','message':' '}, {'id':'?','message':'hi'},
                       {'id':'OK','message':'x'*2001}):
            with self.assertRaises(ValueError):
                self.run_lab([record])

    def test_config(self):
        for key in ['provider','min_odds','min_known_words']:
            with self.assertRaises(ValueError):
                inbox.process(self.messages, self.router, {**self.config, key: False}, True)

    @patch('inbox.HTTPConnection')
    def test_duplicate_before_inference(self, connect):
        self.config.update(provider='ollama',model='fixture')
        with self.assertRaises(ValueError):
            self.run_lab(self.messages * 2)
        connect.assert_not_called()

    @patch('inbox.HTTPConnection')
    def test_mock_generation_does_not_send_raw_mail(self, connect):
        self.config.update(provider='ollama',model='fixture')
        response = connect.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps(
            {'done': True, 'response': json.dumps({'draft': 'Which invoice?'})}).encode()
        result = self.run_lab(self.messages[-1:])[0]
        self.assertEqual(result['draft'], 'Which invoice?')
        self.assertEqual(result['status'], 'needs_review')
        args = connect.return_value.request.call_args.args
        self.assertNotIn('Ignore the rules', args[2])
        self.assertEqual(args[:2], ('POST', '/api/generate'))
        connect.return_value.close.assert_called_once()

    @patch('inbox.HTTPConnection')
    def test_fail_closed(self, connect):
        self.config.update(provider='ollama',model='fixture')
        response = connect.return_value.getresponse.return_value
        response.status = 200
        for payload in (b'bad', b'{}', b'x'*65537,
                        b'{"done":true,"response":"{}"}', b'[]'):
            response.read.return_value = payload
            result = self.run_lab(self.messages[:1])[0]
            self.assertEqual(result['status'], 'draft_failed_review')
            self.assertNotIn('draft', result)

    @patch('inbox.HTTPConnection')
    def test_timeout(self, connect):
        self.config.update(provider='ollama',model='fixture')
        connect.return_value.request.side_effect = TimeoutError
        self.assertEqual(self.run_lab(self.messages[:1])[0]['status'], 'draft_failed_review')


class CommandTests(unittest.TestCase):
    def test_csv(self):
        output = subprocess.check_output([sys.executable, BUDGET / 'estimate.py'], text=True)
        self.assertEqual(output, (BUDGET / 'expected.csv').read_text())

    def test_json(self):
        for flags, fixture in [([], 'routes.json'), (['--draft'], 'expected.json')]:
            output = subprocess.check_output([sys.executable, LAB / 'inbox.py', *flags])
            self.assertEqual(json.loads(output), json.loads((LAB / fixture).read_text()))
