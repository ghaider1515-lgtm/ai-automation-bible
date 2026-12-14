"""Private demonstration backend. TLS is required even on loopback."""
import argparse
import csv
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import ssl
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"projects/inbox"))
from inbox import Router

with (HERE.parent/"projects/inbox/training.csv").open(encoding="utf-8",newline="") as source:
    model = Router(csv.DictReader(source))
FIXTURES = {"A":"Late parcel tracking","B":"Cracked screen repair","C":"Need advice"}


def predict(raw: bytes):
    pairs = json.loads(raw.decode("utf-8"), object_pairs_hook=lambda items: items)
    if not isinstance(pairs,list) or len(pairs)!=1 or type(pairs[0]) is not tuple:
        raise ValueError("check payload")
    name, key = pairs[0]
    if name != "sample" or type(key) is not str or key not in FIXTURES:
        raise ValueError("expected a sample letter")
    label = model.route(FIXTURES[key],{"min_known_words":2,"min_odds":3})
    return {"sample":key,"route":{"shipping":"delivery","repair":"repair"}.get(label,"review")}


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_POST(self):
        try:
            if self.path != "/route" or self.headers.get_content_type()!="application/json":
                raise ValueError
            size = int(self.headers.get("Content-Length","0"))
            if not 1 <= size <= 64 or "Transfer-Encoding" in self.headers:
                raise ValueError
            body = json.dumps(predict(self.rfile.read(size))).encode()
        except (ValueError,TypeError):
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class LocalServer(HTTPServer):
    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(5)
        try:
            return self.context.wrap_socket(connection,server_side=True),address
        except OSError:
            connection.close()
            raise


def serve(cert,key,port):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert,key)
    server = LocalServer(("127.0.0.1",port), Handler)
    server.context = context
    return server


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cert")
    parser.add_argument("key")
    args = parser.parse_args()
    with serve(args.cert,args.key,8443) as server:
        server.serve_forever()
