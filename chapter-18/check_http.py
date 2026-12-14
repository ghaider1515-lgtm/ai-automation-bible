from contextlib import closing
from http.client import HTTPConnection
import json
import unittest
from service import desk


def post(port, body):
    with closing(HTTPConnection("127.0.0.1",port,timeout=2)) as conn:
        conn.request("POST","/classify",body,{"Content-Type":"application/json"})
        response = conn.getresponse()
        return response.status, json.loads(response.read())


class DocsTests(unittest.TestCase):
    def test_cold(self):
        body = b'{"text":"invoice total due"}'
        with desk(cold=True) as port:
            self.assertEqual(post(port, body)[0],502)
            self.assertEqual(post(port, body),(200,{"suggestion":"invoice","review_required":True}))

    def test_validate(self):
        with desk() as port:
            for bad in [b"null", b"[]", b"\xff", b'{"text":4}', b'{"text":"quote","text":"x"}']:
                self.assertEqual(post(port,bad)[0],400)
            self.assertEqual(post(port,b"x"*4100)[0],413)


if __name__ == "__main__":
    unittest.main(verbosity=2)
