"""Read pinned public model metadata. The optional refresh fetches no weights."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
import time

HERE = Path(__file__).resolve().parent
CANDIDATES = json.loads((HERE / "candidates.json").read_text())
LIMIT = 2_000_000


def metadata(repo):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("check identifier")
    with closing(HTTPSConnection("huggingface.co", timeout=12)) as conn:
        conn.request("GET", "/api/models/" + repo + "?blobs=true",
                     headers={"Accept": "application/json", "User-Agent": "book-inventory/1.0"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"metadata unavailable for {repo}: {response.status}")
        body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise ValueError("metadata too large")
        return json.loads(body)


def summarize(repo, info):
    revision = info["sha"]
    if info["id"] != repo or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("identity mismatch")
    files = {}
    for item in info["siblings"]:
        name = item["rfilename"]
        if ("/" not in name and name in {
                "README.md", "LICENSE", "LICENSE.md", "config.json", "model.safetensors",
                "tokenizer.json", "model.safetensors.index.json", "preprocessor_config.json"}):
            files[name] = {"bytes": item.get("size"),
                           "sha256": (item.get("lfs") or {}).get("sha256")}
    return {"repo": repo, "revision": revision, "task": info.get("pipeline_tag"),
            "license_tag": (info.get("cardData") or {}).get("license"),
            "gated": info.get("gated"), "selected_files": files,
            "source": "https://huggingface.co/api/models/" + repo + "?blobs=true",
            "observed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}


# book-start compare
def compare(before, after):
    if before["repo"] != after["repo"]:
        raise ValueError("different repositories")
    fields = ("revision", "task", "license_tag", "gated",
              "selected_files")
    return [key for key in fields if before[key] != after[key]]
# book-end compare


def refresh():
    results = []
    for repo in CANDIDATES:
        results.append(summarize(repo, metadata(repo)))
        time.sleep(0.3)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    baseline = json.loads((HERE / "snapshot.json").read_text())
    if args.refresh:
        for old, new in zip(baseline, refresh(), strict=True):
            print(new["repo"], compare(old, new), new["revision"])
    else:
        for item in baseline:
            print(item["repo"], item["task"], item["license_tag"], item["revision"])


if __name__ == "__main__":
    main()
