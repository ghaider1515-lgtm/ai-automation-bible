import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-40"))
from business40 import INPUT, model


class Business(unittest.TestCase):
    def test_base(self):
        r = model(INPUT)
        self.assertEqual((r["gross_profit"],r["break_even"],r["buyer_roi_pct"]),
                         ("2800.00",6,"25.00"))
        self.assertEqual(r["acquisition"],"200.00")

    def test_scenarios(self):
        self.assertEqual(model(INPUT | {"reusable":"0.5"})["buyer_roi_pct"],"-16.67")
        self.assertEqual(model(INPUT | {"support_hours":"4"})["break_even"],8)
        self.assertEqual(model(INPUT | {"support_hours":"5"})["break_even"],10)
        self.assertIsNone(model(INPUT | {"monthly_fee":"120"})["break_even"])

    def test_undefined(self):
        r = model(INPUT | {"accounts":0,"customers_won":0,"buyer_setup":"0","monthly_fee":"0"})
        for key in ("buyer_roi_pct","acquisition","gross_margin_pct"):
            self.assertIsNone(r[key])

    def test_inputs(self):
        for change in ({"cases":True},{"reusable":"1.01"},{"support_hours":"-1"},
                       {"per_attempt":"NaN"},{"accounts":1.5}):
            with self.assertRaises(ValueError):
                model(INPUT | change)
