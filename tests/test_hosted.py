from pathlib import Path
from types import SimpleNamespace as Object
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-18"))
import cloud
import service


class HostedTests(unittest.TestCase):
    def test_document(self):
        for text, label in [("parcel shipped tracking","dispatch"),("invoice subtotal","invoice"),
                            ("estimate proposed","estimate"),("invoice repair quote","review"),
                            ("ordinary text","review")]:
            self.assertEqual(service.classify(text), {"suggestion":label,"review_required":True})
        for text in [None, 77," ","x"*801]:
            self.assertRaises(ValueError,service.classify,text)

    def test_draft(self):
        self.assertTrue(cloud.draft(cloud.connect("chat",False))["needs_review"])
        for reason, message in [("length","partial"),("stop",""),("stop","x"*501)]:
            reply = Object(choices=[Object(finish_reason=reason,message=Object(content=message))])
            self.assertRaises(ValueError, cloud.draft, Object(chat_completion=lambda **k:reply))
