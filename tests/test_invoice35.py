import io
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-35"))
import invoice35 as inv
import receipts35 as receipt

TEXT = """Synthetic Invoice
Vendor Birch
Number BX-784
Currency USD
Parts 72.50
Delivery 5.00
Tax 3.25
Total 80.75"""


class Intake(unittest.TestCase):
    def setUp(self):
        self.db = inv.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_file(self):
        inv.verify((inv.HERE/"invoice.pdf").read_bytes())
        for bad in (b"%PDF-", b"x"*(inv.LIMIT+1)):
            with self.assertRaises(ValueError):
                inv.extract(bad)

    def test_reject(self):
        for changed in (TEXT+"\nTotal 80.75",TEXT.replace("80.75","80.76"),
                        TEXT.replace("USD","GBP"), TEXT.replace("Birch","=1"),
                        TEXT.replace("5.00","5.0"),TEXT.replace("72.50","7Z.50"),
                        TEXT.replace("80.75","NaN"),TEXT.replace("BX-784","BX-78A")):
            with self.assertRaises(ValueError):
                inv.ingest(self.db, changed)
        self.assertEqual(self.db.execute("SELECT count(*) FROM bills").fetchone(),(0,))

    def test_replay(self):
        self.assertEqual(inv.ingest(self.db, TEXT),"pending")
        self.assertEqual(inv.ingest(self.db, TEXT),"duplicate")
        changed = TEXT.replace("72.50","73.50").replace("80.75","81.75")
        self.assertEqual(inv.ingest(self.db, changed),"conflict")
        self.assertEqual(inv.decide(self.db,inv.fields(changed),"accepted"),"stale")
        self.assertEqual(inv.decide(self.db,inv.fields(TEXT),"hold"),"held")
        self.assertEqual(inv.decide(self.db,inv.fields(TEXT),"accepted"),"accepted")
        self.assertEqual(inv.decide(self.db,inv.fields(TEXT),"rejected"),"stale")
        output = io.StringIO()
        inv.export(self.db,output)
        self.assertEqual(output.getvalue().splitlines()[1:],
                         ["Birch,BX-784,USD,80.75,accepted"])

    def test_rejected(self):
        inv.ingest(self.db,TEXT)
        self.assertEqual(inv.decide(self.db,inv.fields(TEXT),"rejected"),"rejected")
        self.assertEqual(inv.ingest(self.db,TEXT),"duplicate")

    def test_contract(self):
        self.assertEqual(inv.clause((inv.HERE/"contract.txt").read_text())["line"],3)
        self.assertIsNone(inv.clause("Service ends 2027-02-30."))
        self.assertIsNone(inv.clause("Service ends 2027-02-28.\nService ends 2027-03-01."))

    def test_categories(self):
        for row in receipt.RECEIPTS:
            self.assertEqual(receipt.classify(row["description"]),row["expected"])
        self.assertEqual(receipt.classify("paper", lambda _: [[1],[0],[1]]),"review")
