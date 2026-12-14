from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sys
import tempfile
import unittest
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-37"))
import shop37 as s


class Shop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"practice.sqlite"
        s.init(self.path)
        self.db = s.connect(self.path)
        self.addCleanup(self.db.close)

    def test_products(self):
        self.assertEqual(json.loads((s.HERE/"expected.json").read_text()),
                         {k:s.catalog(v) for k,v in s.SHOPS.items()})
        with self.assertRaises(ValueError):
            s.catalog(s.SHOPS["birch"] | {"stock":0})
        with self.assertRaises(ValueError):
            s.catalog(s.SHOPS["birch"],lambda _: "bad")

    def test_identity(self):
        for name in ["birch","cedar"]:
            s.submit(self.db,name,"same-key","TR-4")
            s.work(self.db)
        self.assertNotEqual(s.lookup(self.db,"birch","same-key")["report"],
                            s.lookup(self.db,"cedar","same-key")["report"])

    def test_plan(self):
        s.submit(self.db,"cedar","request1","TR-4")
        s.submit(self.db,"cedar","request1","TR-4")
        self.assertEqual(s.invoice(self.db,"cedar")["used"],1)
        with self.assertRaises(PermissionError):
            s.submit(self.db,"cedar","request2","TR-4")
        with self.db:
            self.db.execute("UPDATE plans SET active=0")
        with self.assertRaises(PermissionError):
            s.submit(self.db,"birch","request2","TR-4")

    def test_last_unit(self):
        def attempt(i):
            with closing(s.connect(self.path)) as db:
                try:
                    s.submit(db,"cedar",f"request{i}","TR-4")
                except PermissionError:
                    return 0
                return 1
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(attempt,range(8))),1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM jobs").fetchone()[0],1)

    def test_failure(self):
        s.submit(self.db,"cedar","request1","TR-4")
        self.assertTrue(s.work(self.db, lambda _: "nonsense"))
        self.assertEqual(s.lookup(self.db,"cedar","request1")["state"],"dead")
        self.assertFalse(s.work(self.db))
