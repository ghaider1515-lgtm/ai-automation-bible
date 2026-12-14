"""Loopback web app and classification API. No cloud identity on this process."""
from contextlib import contextmanager
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import re
import sys
import time
from threading import Thread

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "projects/inbox"))
from inbox import Router

TRAINING = {
    "invoice": ["invoice amount due payment", "invoice subtotal tax due", "total balance payable"],
    "dispatch": ["dispatch tracking parcel shipped", "delivery carrier parcel", "tracking delivery shipped"],
    "estimate": ["estimate repair quote parts", "estimate labor proposed", "repair quotation valid"],
}
MODEL = Router({"label": label, "message": text} for label, samples in {
    "billing": TRAINING["invoice"], "shipping": TRAINING["dispatch"],
    "repair": TRAINING["estimate"]}.items() for text in samples)
DOCS = {"billing":"invoice", "shipping":"dispatch", "repair":"estimate","review":"review"}


def classify(text):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 800:
        raise ValueError("bad text")
    label = MODEL.route(text, {"min_known_words": 2, "min_odds": 3})
    return {"suggestion": DOCS[label], "review_required": True}


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def log_message(self, *args):
        pass

    def permitted(self):
        local = "127.0.0.1:" + str(self.server.server_port)
        return (self.headers.get("Host") == local and
                self.headers.get("Origin", "http://" + local) == "http://" + local)

    def reply(self, status, value, mime="application/json"):
        body = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.permitted():
            return self.reply(403, "denied")
        routes = {"/": ("index.html","text/html; charset=utf-8"),
                  "/client.js": ("client.js","text/javascript"),
                  "/desk.css": ("../chapter-15/desk.css","text/css")}
        if self.path not in routes:
            return self.reply(404, "unknown path")
        path, mime = routes[self.path]
        self.reply(200, (HERE / path).read_bytes(), mime)

    def do_POST(self):
        if not self.permitted():
            return self.reply(403, "denied")
        if self.path != "/classify":
            return self.reply(404, "unknown path")
        if self.headers.get("Content-Type") != "application/json":
            return self.reply(415, "JSON required")
        lengths = self.headers.get_all("Content-Length", [])
        if ("Transfer-Encoding" in self.headers or len(lengths) != 1
                or not re.fullmatch("[0-9]{1,6}", lengths[0])):
            return self.reply(400, "check length")
        size = int(lengths[0])
        if size > 4096:
            return self.reply(413, "input too large")
        try:
            data = self.rfile.read(size)
            if len(data) != size:
                raise ValueError()
            fields = json.loads(data.decode(), object_pairs_hook=list)
            if (not data.lstrip().startswith(b"{") or len(fields) != 1
                    or fields[0][0] != "text"):
                raise ValueError()
            result = classify(fields[0][1])
        except (ValueError, RecursionError):
            return self.reply(400, "expected one short text field")
        if self.server.cold:
            self.server.cold = False
            return self.reply(502, "simulated initialization")
        self.reply(200, result)


@contextmanager
def desk(cold=False):
    with HTTPServer(("127.0.0.1",0),Handler) as server:
        server.cold = cold
        thread = Thread(target=server.serve_forever, args=(0.02,))
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--cold", action="store_true")
    args = parser.parse_args()
    with desk(args.cold) as port:
        print(f"Open http://127.0.0.1:{port}", flush=True)
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            pass
