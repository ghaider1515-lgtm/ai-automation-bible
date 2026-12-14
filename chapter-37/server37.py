"""Local practice deployment. Print no tokens to service logs."""
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import sys
import time
from contextlib import closing
from flask import Flask, abort, request, send_from_directory
import shop37 as store

DB = Path("practice37.sqlite")
KEYS = Path(".practice37.json")


def configure():
    keys = {shop:secrets.token_urlsafe(32) for shop in store.SHOPS}
    with open(KEYS,"x",opener=lambda path,flags: os.open(path,flags,0o600)) as out:
        json.dump(keys,out)
    store.init(DB)
    print("Read .practice37.json privately. Use only on this computer.")


def create_app(path=DB, keys=None):
    if keys is None:
        keys = json.loads(KEYS.read_text())
    if (set(keys) != set(store.SHOPS) or len(set(keys.values())) != len(keys)
            or not all(x.isascii() and len(x) >= 40 for x in keys.values())):
        raise ValueError("check lab keys")
    app = Flask(__name__,static_folder=None)
    app.config.update(MAX_CONTENT_LENGTH=1024,TRUSTED_HOSTS=["127.0.0.1"])

    @app.before_request
    def local_only():
        if request.headers.get("Origin",request.host_url.rstrip("/")) != request.host_url.rstrip("/"):
            abort(403)

    @app.after_request
    def headers(response):
        response.headers.update({"Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
             "Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'; base-uri 'none'"})
        return response

    def identify():
        auth = request.headers.get("Authorization","")
        if auth.isascii():
            for tenant,key in keys.items():
                if hmac.compare_digest(auth, "Bearer " + key):
                    return tenant
        abort(401)

    @app.get("/")
    def index():
        return send_from_directory(store.HERE,"index.html")

    @app.get("/<name>")
    def asset(name):
        if name not in ("shop.css","shop.js"):
            abort(404)
        return send_from_directory(store.HERE,name)

    @app.get("/api/plan")
    def plan():
        tenant = identify()
        with closing(store.connect(path)) as db:
            return {"shop":tenant, **store.invoice(db,tenant)}

    @app.post("/api/jobs")
    def enqueue():
        tenant = identify()
        data = request.get_json()
        if (type(data) is not dict or set(data) != {"id","sku"}
                or not all(type(v) is str for v in data.values())):
            abort(400)
        try:
            with closing(store.connect(path)) as db:
                return store.submit(db,tenant,data["id"],data["sku"]),202
        except PermissionError:
            return {"error":"Check plan or allowance"}, 429
        except ValueError:
            abort(400)

    @app.get("/api/jobs/<token>")
    def status(token):
        tenant = identify()
        with closing(store.connect(path)) as db:
            return store.lookup(db,tenant,token) or abort(404)

    @app.errorhandler(sqlite3.OperationalError)
    def retry(error):
        return {"error":"Temporarily unavailable"},503
    return app


if __name__ == "__main__":
    mode, = sys.argv[1:]
    if mode == "init":
        configure()
    elif mode == "worker":
        with closing(store.connect(DB)) as db:
            while True:
                if not store.work(db):
                    time.sleep(.25)
    elif mode == "web":
        create_app().run(host="127.0.0.1",port=8037,debug=False)
    else:
        raise SystemExit("choose init, worker or web")
