import json
from pathlib import Path
import sys
from unittest.mock import patch
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "chapter-19"))
import private_desk as d


class PrivateTests(unittest.TestCase):
    def test_quote(self):
        self.assertEqual(d.dispatch("quote","duplicate invoice charge")["source"]["id"],"R2")
        for text in ["tracking screen","pens and pencils"]:
            self.assertIsNone(d.dispatch("quote",text)["source"])
        for wrong in [[1.0], [0.8,0.7,float("nan")]]:
            self.assertRaises(ValueError,d.quote,"request",lambda q:wrong)

    def test_template(self):
        with patch("socket.socket.connect",side_effect=AssertionError):
            self.assertEqual(d.dispatch("classify","duplicate invoice charge")["queue"],"billing")
            self.assertIsNone(d.dispatch("draft","unknown words")["draft"])
            self.assertTrue(d.dispatch("draft","cracked screen repair")["review"])
            self.assertRaises(ValueError,d.dispatch,"other","unknown")

    def test_engines(self):
        for engine,port,path in [("ollama",11434,"/api/chat"),("studio",1234,"/v1/chat/completions")]:
            with patch.dict(d.SETTINGS,{"studio":"practice"}), patch.object(d,"HTTPConnection") as client:
                conn = client.return_value
                resp = conn.getresponse.return_value
                resp.status = 200
                message = {"content":json.dumps({"draft":"Check the invoice?"})}
                result = ({"done":True, "done_reason":"stop", "message":message}
                          if engine=="ollama" else
                          {"choices":[{"message":message,"finish_reason":"stop"}]})
                resp.read.return_value = json.dumps(result).encode()
                draft = d.draft("duplicate invoice charge PRIVATEWORD",engine)
                self.assertEqual(draft["draft"],"Check the invoice?")
                client.assert_called_once_with("127.0.0.1",port,timeout=45)
                self.assertEqual(conn.request.call_args.args,("POST",path))
                sent = conn.request.call_args.kwargs["body"]
                self.assertNotIn(b"PRIVATEWORD",sent)
                self.assertFalse(json.loads(sent)["stream"])
                self.assertTrue("format" in json.loads(sent) if engine=="ollama"
                                else "response_format" in json.loads(sent))

    def test_fail_closed(self):
        with patch.dict(d.SETTINGS, {"ollama":"unapproved-cloud"}):
            self.assertRaises(ValueError,d.request,"ollama",[])
        with patch.object(d,"HTTPConnection") as client:
            response = client.return_value.getresponse.return_value
            response.status = 200
            for bad in [b'{"done":false}', b'{"done":true,"done_reason":"length"}',
                        b'{"done":true,"done_reason":"stop","message":{"tool_calls":[1]}}',
                        b'{"done":true,"done":false}', b"x"*66000]:
                response.read.return_value = bad
                self.assertRaises(ValueError,d.exchange,"ollama",[])
