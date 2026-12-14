"""A private HTTP exchange with temporary credentials and synthetic records."""
from contextlib import closing, contextmanager
import hashlib
import hmac
from http.client import HTTPConnection, RemoteDisconnected
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import random
import re
import secrets
import sqlite3
import tempfile
import threading
import time

HOST = "127.0.0.1"
LIMIT = 4096
PAGES = {
    "/parts": {"items": ["007", "009"], "next": "b"},
    "/parts?cursor=b": {"items": ["011"], "next": None},
}
EVENT = {"id": "evt-42", "ticket": "007", "kind": "part.ready"}


# book-start sign
def sign(key, timestamp, body):
    message = timestamp.encode("ascii") + b"." + body
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def verified(key, timestamp, body, signature, now):
    if not re.fullmatch(r"[0-9]{1,12}", timestamp):
        return False
    if abs(now - int(timestamp)) > 90:
        return False
    if not re.fullmatch(r"[0-9a-f]{64}", signature):
        return False
    expected = sign(key, timestamp, body)
    return hmac.compare_digest(expected, signature)
# book-end sign


def prepare(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS inbox("
                   "id TEXT PRIMARY KEY, ticket TEXT NOT NULL)")


# book-start store
def store(path, event):
    with closing(sqlite3.connect(path)) as db, db:
        args = (event["id"], event["ticket"])
        result = db.execute(
            "INSERT INTO inbox(id, ticket) VALUES (?, ?) "
            "ON CONFLICT(id) DO NOTHING", args)
        if result.rowcount:
            return "queued"
        prior = db.execute(
            "SELECT ticket FROM inbox WHERE id = ?", args[:1]
        ).fetchone()
        return "duplicate" if prior == args[1:] else "conflict"
# book-end store


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def parse_event(body):
    event = json.loads(body.decode("utf-8"), object_pairs_hook=unique)
    if not (isinstance(event, dict) and set(event) == set(EVENT)
            and all(isinstance(v, str) for v in event.values())
            and re.fullmatch("evt-[0-9]{1,10}", event["id"])
            and re.fullmatch("[0-9]{3}", event["ticket"])
            and event["kind"] == "part.ready"):
        raise ValueError("invalid event")
    return event


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(2)

    def log_message(self, *args):
        pass  # No headers or event bodies in access logs.

    def reply(self, status, value, retry=None):
        data = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        if retry is not None:
            self.send_header("Retry-After", str(retry))
        self.end_headers()
        self.wfile.write(data)

    def single(self, name):
        values = self.headers.get_all(name, [])
        return values[0] if len(values) == 1 else ""

    def do_GET(self):
        auth = self.single("Authorization")
        if not auth.isascii() or not hmac.compare_digest(
                auth, "Bearer " + self.server.token):
            return self.reply(403, "denied")
        if self.path not in PAGES:
            return self.reply(404, "missing")
        self.server.reads += 1
        if self.server.reads == 1:
            return self.reply(429, "slow down", retry=1)
        self.reply(200, PAGES[self.path])

    def do_POST(self):
        if self.path != "/events":
            return self.reply(404, "missing")
        if self.single("Content-Type") != "application/json":
            return self.reply(415, "use JSON")
        length = self.single("Content-Length")
        if "Transfer-Encoding" in self.headers or not re.fullmatch("[0-9]{1,6}", length):
            return self.reply(400, "invalid framing")
        if int(length) > LIMIT:
            return self.reply(413, "too large")
        body = self.rfile.read(int(length))
        if len(body) != int(length) or not verified(
                self.server.key, self.single("X-Time"), body,
                self.single("X-Signature"), int(time.time())):
            return self.reply(403, "unverified")
        try:
            result = store(self.server.db, parse_event(body))
        except (ValueError, RecursionError):
            return self.reply(400, "invalid event")
        except sqlite3.Error:
            return self.reply(503, "storage unavailable")
        self.reply(409 if result == "conflict" else 200, result)


@contextmanager
def desk(path):
    prepare(path)
    with HTTPServer((HOST, 0), Handler) as server:
        server.db = path
        server.reads = 0
        server.key = secrets.token_bytes(32)
        server.token = secrets.token_urlsafe(24)
        worker = threading.Thread(target=server.serve_forever, args=(0.02,))
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join()


def exchange(port, method, path, headers, body=None):
    with closing(HTTPConnection(HOST, port, timeout=2)) as client:
        client.request(method, path, body=body, headers=headers)
        response = client.getresponse()
        data = response.read(LIMIT + 1)
        if len(data) > LIMIT or response.getheader("Content-Type") != "application/json":
            raise ValueError("response outside lab contract")
        return response.status, response.getheader("Retry-After"), json.loads(data)


# book-start retry
def read_page(fetch, pause=time.sleep, draw=random.uniform):
    for attempt in range(3):
        try:
            status, hint, data = fetch()
        except (TimeoutError, RemoteDisconnected):
            status, hint = 503, None
        if status == 200:
            return data
        if status not in {429, 502, 503, 504}:
            raise ValueError(f"read failed with {status}")
        if attempt == 2:
            break
        if hint is not None and not re.fullmatch("[0-2]", hint):
            raise TimeoutError("defer to a later run")
        delay = int(hint or 0) + draw(0, 0.25 * 2**attempt)
        pause(delay)
    raise TimeoutError("retry budget spent")
# book-end retry


def consume(read):
    tickets, seen = [], set()
    path = "/parts"
    for _ in range(10):
        page = read(path)
        if (not isinstance(page, dict) or set(page) != {"items", "next"}
                or not isinstance(page["items"], list)):
            raise ValueError("bad page")
        for item in page["items"]:
            if not isinstance(item, str) or not re.fullmatch("[0-9]{3}", item):
                raise ValueError("bad ticket")
            if item in tickets:
                raise ValueError("overlap requires reconciliation")
            tickets.append(item)
        cursor = page["next"]
        if cursor is None:
            return tickets
        if (not isinstance(cursor, str) or not re.fullmatch("[a-z]{1,8}", cursor)
                or cursor in seen):
            raise ValueError("unexpected cursor")
        seen.add(cursor)
        path = "/parts?cursor=" + cursor
    raise ValueError("page budget spent")


def collect(server, pause=time.sleep):
    headers = {"Authorization": "Bearer " + server.token}
    port = server.server_port
    return consume(lambda path: read_page(
        lambda: exchange(port, "GET", path, headers), pause))


def deliver(server, event, offset=0):
    body = json.dumps(event).encode()
    timestamp = str(int(time.time()) + offset)
    headers = {"Content-Type": "application/json", "X-Time": timestamp,
               "X-Signature": sign(server.key, timestamp, body)}
    return exchange(server.server_port, "POST", "/events", headers, body)


def main():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "desk.db"
        with desk(path) as server:
            print("Tickets", collect(server))
            print("GET attempts", server.reads)
            for offset in (0, 0, -600):
                status, _, message = deliver(server, EVENT, offset)
                print(status, message)
        with closing(sqlite3.connect(path)) as db:
            print("Inbox", db.execute("SELECT * FROM inbox").fetchall())


if __name__ == "__main__":
    main()
