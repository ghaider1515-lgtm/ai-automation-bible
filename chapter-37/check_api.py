from pathlib import Path
import secrets
import tempfile
from server37 import create_app, store

with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp)/"test.sqlite"
    store.init(db)
    keys = {k:secrets.token_urlsafe(32) for k in store.SHOPS}
    client = create_app(db,keys).test_client()
    def call(path, shop=None, body=None):
        headers = {"Authorization": "Bearer " + keys[shop]} if shop else {}
        return client.open("/api/"+path,method="POST" if body else "GET",json=body,
                           headers=headers,base_url="http://127.0.0.1")
    sample = {"id":"request1","sku":"TR-4"}
    assert call("plan").status_code == 401
    assert call("jobs","birch",sample | {"tenant":"cedar"}).status_code == 400
    assert call("jobs","birch",sample).status_code == 202
    assert call("jobs/request1","cedar").status_code == 404
    assert call("jobs/request1","birch").status_code == 200
    assert call("plan","birch").json["used"] == 1
    assert call("plan","cedar").json["used"] == 0
    print("API checks passed. Authentication, request schema, scoped lookup and individual usage.")
