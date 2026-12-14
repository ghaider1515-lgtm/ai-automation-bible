"""Plan one immutable public snapshot. Download only with an explicit switch."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

HERE = Path(__file__).resolve().parent
MODELS = json.loads((HERE / "models.json").read_text())
CACHE = Path(os.environ.get("BOOK_MODEL_DIR", HERE / ".models"))
SUFFIXES = {".safetensors", ".json", ".txt", ".model", ".jinja"}


class HubRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        dest = urlparse(newurl)
        host = dest.hostname or ""
        if (dest.scheme != "https" or dest.username or dest.port not in (443, None)
                or not (host == "huggingface.co" or host.endswith(".huggingface.co")
                        or host.endswith(".hf.co"))):
            raise ValueError("unapproved redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def folder(task):
    row = MODELS[task]
    if not re.fullmatch("[a-f0-9]{40}", row["revision"]):
        raise ValueError("invalid commit")
    if row["gated"] is not False or not re.fullmatch(r"[\w.-]+/[\w.-]+", row["repo"]):
        raise ValueError("unreviewed source")
    for filename in row["files"]:
        path = Path(filename)
        if (not re.fullmatch(r"(1_Pooling/)?[\w.-]+", filename)
                or path.suffix not in SUFFIXES):
            raise ValueError("unexpected file type")
    return CACHE / task / row["revision"]


def verify(path, record):
    size = record["size"]
    if not path.is_file() or path.is_symlink() or path.stat().st_size != size:
        raise ValueError("missing or wrong size: " + path.name)
    if record["sha256"]:
        digest = hashlib.sha256()
    else:
        digest = hashlib.sha1(f"blob {size}\0".encode(), usedforsecurity=False)
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    expected = record["sha256"] or record["git_blob"]
    if digest.hexdigest() != expected:
        raise ValueError("digest mismatch: " + path.name)


def check(task):
    target = folder(task)
    for name, record in MODELS[task]["files"].items():
        verify(target / name, record)
    actual = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
    if actual != set(MODELS[task]["files"]):
        raise ValueError("unexpected files")
    return target


def download(task):
    row = MODELS[task]
    target = folder(task)
    target.mkdir(parents=True, exist_ok=True)
    needed = sum(r["size"] for r in row["files"].values() if r["size"] > 0)
    if needed > 500_000_000 or shutil.disk_usage(target).free < needed * 2:
        raise ValueError("review size and free space")
    client = build_opener(ProxyHandler({}), HubRedirect())
    for name, record in row["files"].items():
        path = target / name
        if path.exists():
            verify(path, record)
            continue
        path.parent.mkdir(exist_ok=True)
        url = f"https://huggingface.co/{row['repo']}/resolve/{row['revision']}/{name}"
        print(name, record["size"], flush=True)
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            partial = Path(tmp) / name.split("/")[-1]
            remaining = record["size"]
            with client.open(url, timeout=40) as response, partial.open("xb") as out:
                for block in iter(lambda: response.read(1024 * 1024), b""):
                    remaining -= len(block)
                    if remaining < 0:
                        raise ValueError("unexpected length")
                    out.write(block)
            verify(partial, record)
            partial.replace(path)
    return check(task)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=MODELS)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    record = MODELS[args.task]
    print(record["repo"], record["revision"], record["license_tag"], flush=True)
    print(sum(r["size"] for r in record["files"].values()), "bytes", flush=True)
    if args.download:
        print(download(args.task))
