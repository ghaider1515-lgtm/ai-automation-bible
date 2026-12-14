import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from decimal import Decimal

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-30"))
import serving30 as api
import package30
from economics import estimate


class RankTests(unittest.TestCase):
    def test_batch(self):
        valid = {"query":"parcel","choices":["battery","tracking"]}
        self.assertEqual(api.parse(json.dumps(valid).encode()),["parcel","battery","tracking"])
        for change in ({"choices":["x"]},{"query":" "},{"query":"x"*161},
                       {"choices":["x"]*9},{"model":"other"}):
            self.assertRaises(ValueError,api.parse,json.dumps(dict(valid,**change)).encode())
        self.assertRaises(ValueError,api.parse,b'{"query":"x","query":"y","choices":["a","b"]}')

    def test_cost(self):
        args = ("90","1.20","0.12","0.08")
        self.assertEqual(estimate(*args,800),(Decimal("2"),Decimal("0.0025")))
        self.assertRaises(ValueError,estimate,*args,0)
        self.assertRaises(ValueError,estimate,"-1",*args[1:],4)

    def test_package(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)/"image"
            package30.package(dest)
            self.assertEqual({p.name for p in dest.iterdir()},
                {"ask30.py","serving30.py","prepare.py","gpu.txt","models.json","Dockerfile"})
            self.assertRaises(FileExistsError,package30.package,dest)
