import json
import sqlite3
from contextlib import closing
from unittest import TestCase,main
from gateway32 import api,select
import hybrid32 as work


class HybridSDK(TestCase):
    def test_payload(self):
        captured = []
        def intercept(req):
            captured.append(json.loads(req.content))
            data = api.replay(req).json()
            data["output"][0]["content"][0]["text"] = '{"action":"inspect"}'
            return api.httpx2.Response(200,json=data)
        with api.connect(handler=intercept) as client, closing(sqlite3.connect(":memory:")) as db:
            work.setup(db)
            result = work.run(db,"B",gateway=lambda x:select(client,x),approve=lambda _:True)
            self.assertEqual(result,"approved locally")
            self.assertEqual(db.execute("SELECT micro FROM usage").fetchone(),(220,))
        sent, = captured
        self.assertFalse(sent["store"])
        self.assertEqual(json.loads(sent["input"]),{"department":"shipping","item_state":"damaged"})
        self.assertNotIn("example.invalid",str(sent))
        self.assertNotIn("late parcel",str(sent))

    def test_no_raw(self):
        self.assertRaises(ValueError,select,None,work.CASES["B"])


if __name__=="__main__":
    main(verbosity=2)
