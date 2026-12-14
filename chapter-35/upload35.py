"""One synthetic PDF upload over a temporary loopback connection."""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from invoice35 import HERE, LIMIT, connect, extract, ingest


class Intake(BaseHTTPRequestHandler):
    def do_POST(self):
        self.connection.settimeout(3)
        try:
            lengths = self.headers.get_all("Content-Length", [])
            if (self.path != "/practice" or len(lengths) != 1 or
                    self.headers.get("Transfer-Encoding") is not None or
                    self.headers.get("Content-Type") != "application/pdf"):
                raise ValueError
            size = int(lengths[0])
            if not 0 < size <= LIMIT:
                raise ValueError
            text = extract(self.rfile.read(size))
            db = connect("practice35.sqlite")
            try:
                status = ingest(db, text)
            finally:
                db.close()
        except (ValueError, OSError):
            self.send_error(400)
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(status.encode())

    def log_message(self, *args):
        pass


def upload(data):
    with HTTPServer(("127.0.0.1", 0), Intake) as server:
        server.timeout = 5
        thread = Thread(target=server.handle_request)
        thread.start()
        client = HTTPConnection(*server.server_address,timeout=5)
        try:
            client.request("POST", "/practice", data, {"Content-Type":"application/pdf"})
            response = client.getresponse()
            return response.status, response.read().decode() if response.status == 200 else "blocked"
        finally:
            client.close()
            thread.join()


if __name__ == "__main__":
    print(upload((HERE/"invoice.pdf").read_bytes()))
    print(upload(b"changed file"))
