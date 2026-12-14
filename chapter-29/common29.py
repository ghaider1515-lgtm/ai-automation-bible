"""Provider-independent intake. No credentials, network calls or logging."""
from base64 import b64decode
from hashlib import sha256
import json
import re
from processor28 import classify


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate fields")
    return dict(pairs)


def unwrap(body):
    raw = body["message"]["data"]
    if type(raw) is not str or len(raw)>3000:
        raise ValueError("invalid payload")
    return b64decode(raw,validate=True)


def plan(payload: bytes):
    if not isinstance(payload,bytes) or not 0 < len(payload) <= 2048:
        raise ValueError("check message size")
    data = json.loads(payload.decode("utf-8"),object_pairs_hook=unique)
    if type(data) is not dict or set(data) != {"schema","job","revision","note"}:
        raise ValueError("check fields")
    if type(data["schema"]) is not int or data["schema"] != 1:
        raise ValueError("unsupported schema")
    job, revision, note = data["job"],data["revision"],data["note"]
    if type(job) is not str or not re.fullmatch(r"J[0-9]{3}",job):
        raise ValueError("bad job")
    if type(revision) is not int or not 1 <= revision <= 9999:
        raise ValueError("bad revision")
    if type(note) is not str or not re.fullmatch("[A-Za-z ]{1,200}",note) or not note.strip():
        raise ValueError("check note")
    # book-start common
    key = f"reviews/{job}-{revision}.json"
    result = {"route": classify(note), "review": True,
              "job": job, "revision": revision,
              "digest": sha256(note.encode()).hexdigest()}
    return key, json.dumps(result, sort_keys=True).encode()
    # book-end common
