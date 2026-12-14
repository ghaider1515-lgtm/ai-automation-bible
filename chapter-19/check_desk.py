"""Check the three API paths over loopback. Optionally include MiniLM."""
from contextlib import closing
from http.client import HTTPConnection
import json
import sys
from threading import Thread
import private_desk as app

score = app.neural_search() if "--semantic" in sys.argv else app.local_scores
with app.server(score, "template") as server:
    worker = Thread(target=server.serve_forever,args=(0.02,))
    worker.start()
    try:
        for action,text,field,expected in [
            ("quote","parcel tracking code","source",app.RULES[0]),
            ("classify","duplicate invoice charge","queue","billing"),
            ("draft","duplicate invoice charge","draft",app.RESPONSES["billing"]),
            ("draft","ambiguous","draft",None),
            ("send","invoice","error",400)]:
            with closing(HTTPConnection(app.HOST,server.server_port,timeout=10)) as conn:
                conn.request("POST","/"+action,json.dumps({"text":text}),
                             {"Content-Type":"application/json"})
                result = conn.getresponse()
                value = json.loads(result.read())
                if field=="error":
                    assert result.status == expected
                else:
                    assert result.status == 200 and value[field] == expected
                assert value["review"] is True
                print(action,"passed")
    finally:
        server.shutdown()
        worker.join()
