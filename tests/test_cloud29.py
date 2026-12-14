from base64 import b64encode
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
HERE = Path(__file__).resolve().parents[1]
for n in ("28","29"):
    sys.path.insert(0,str(HERE/("chapter-"+n)))
from common29 import plan, unwrap
from stage29 import stage

SAMPLE = (HERE/"chapter-29/sample.json").read_bytes()


class TwinTests(unittest.TestCase):
    def test_wrapping(self):
        raw = unwrap({"message":{"data":b64encode(SAMPLE).decode()}})
        key,body = plan(raw)
        self.assertEqual(key,"reviews/J001-2.json")
        record = json.loads(body)
        self.assertEqual(len(record.pop("digest")),64)
        self.assertEqual(record,dict(job="J001",revision=2,route="delivery",review=True))
        self.assertNotEqual(body,plan(raw.replace(b"late ",b""))[1])

    def test_bad(self):
        self.assertRaises(ValueError,unwrap,{"message":{"data":"!!"}})
        for change in [{"schema":True},{"revision":0},{"job":"./a"},{"extra":5}]:
            self.assertRaises(ValueError,plan,json.dumps(dict(json.loads(SAMPLE),**change)).encode())
        self.assertRaises(ValueError,plan,b'{"job":1,"job":2}')

    def test_stage(self):
        with TemporaryDirectory() as temp:
            for target in ("google","azure"):
                folder = Path(temp)/target
                stage(target,folder)
                self.assertTrue((folder/"requirements.txt").is_file())
                self.assertFalse((folder/".env.example").exists())
                self.assertRaises(FileExistsError,stage,target,folder)
