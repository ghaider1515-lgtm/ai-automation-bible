from io import BytesIO
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import Mock
HERE = Path(__file__).resolve().parents[1]/"chapter-28"
sys.path.insert(0,str(HERE))
import processor28 as worker
import build28


class DocumentTests(unittest.TestCase):
    def test_routing(self):
        self.assertEqual(worker.classify("late parcel tracking"),"delivery")
        self.assertEqual(worker.classify("broken battery repair"),"repair")
        self.assertEqual(worker.classify("needs advice"),"review")

    def test_scope(self):
        event = json.loads((HERE/"event28.json").read_text())
        record = event["Records"][0]
        for part, replacement in [("inbox/","reviews/"),("v1","null"),("A1","../other"),
                                  ("book-example","different")]:
            bad = {"Records":[{"body":record["body"].replace(part,replacement)}]}
            client = Mock()
            self.assertRaises(ValueError,worker.process,bad,client,"book-example")
            client.get_object.assert_not_called()

    def test_size(self):
        for n in (0,4097):
            self.assertRaises(ValueError,worker.read_bytes,{"Body":BytesIO(b"a"*n),"ContentLength":n})

    def test_version(self):
        self.assertNotEqual(worker.identity("b","k","1"),worker.identity("b","k","2"))

    def test_template(self):
        spec = build28.build()
        self.assertEqual(spec,json.loads((HERE/"stack.json").read_text()))
        props = {k:v["Properties"] for k,v in spec["Resources"].items()}
        self.assertEqual(props["Poll"]["BatchSize"],1)
        self.assertGreaterEqual(props["Jobs"]["VisibilityTimeout"],6*props["Process"]["Timeout"])
        policy = props["Worker"]["Policies"][0]["PolicyDocument"]["Statement"]
        self.assertTrue(all(rule["Resource"]!="*" for rule in policy))
        self.assertNotIn("s3:Delete",json.dumps(policy))
        self.assertEqual(props["Arrivals"]["EventPattern"]["detail"]["object"]["key"],
                         [{"prefix":"inbox/"}])
