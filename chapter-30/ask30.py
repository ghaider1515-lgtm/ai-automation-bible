from http.client import HTTPConnection
import json
import os
from pathlib import Path

SAMPLE = {"query":"Where is my parcel?",
          "choices":["Replace the screen.","Track my shipment."]}


def ask(token, body, port=8020):
    link = HTTPConnection("127.0.0.1",port,timeout=15)
    try:
        link.request("POST","/rank",body=body,headers={
            "Content-Type":"application/json","Authorization":"Bearer "+token})
        reply = link.getresponse()
        return reply.status,json.loads(reply.read(4096))
    finally:
        link.close()


if __name__ == "__main__":
    token = Path(os.environ["RANK_TOKEN_FILE"]).read_text().strip()
    print(ask(token,json.dumps(SAMPLE).encode()))
