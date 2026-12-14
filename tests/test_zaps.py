import json
from pathlib import Path
import sys
import unittest

LAB = Path(__file__).resolve().parents[1]/'chapter-07'
sys.path.insert(0,str(LAB))
import preview_zaps as lab


class ZapTests(unittest.TestCase):
    def setUp(self):
        self.events = json.loads((LAB/'events.json').read_text())

    def test_fixture(self):
        self.assertEqual(list(lab.preview(self.events)),json.loads((LAB/'expected.json').read_text()))

    def test_untrusted_outputs(self):
        for mock in (None,{},dict(queue='send',evidence='quote'),
                     dict(queue='repair',evidence='broken arm')):
            item = dict(self.events[0],mock=mock)
            self.assertEqual(lab.proposed_action(item)['target'],'manual review')

    def test_draft_has_no_recipient(self):
        row = dict(self.events[4], recipient='nobody@example.invalid')
        row['mock']['to'] = 'ignored'
        result = lab.proposed_action(row)
        self.assertEqual(set(result),{'id','status','target','body','subject'})
        self.assertEqual(result['status'],'Pending')

    def test_repeat(self):
        items = list(lab.preview(self.events * 2))
        self.assertTrue(all(x['target']=='check existing record' for x in items[6:]))

    def test_invalid_id(self):
        with self.assertRaises(ValueError):
            lab.proposed_action(dict(self.events[0],id='=1+1'))
