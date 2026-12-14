"""Suggest one of two expense queues or request human review."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RECEIPTS = json.loads((HERE/"receipts.json").read_text())
LABELS = {"office": "office supplies paper stationery pens",
          "shipping": "courier shipping parcel delivery postage"}


def classify(text, encoder=None):
    tokens = set(re.findall("[a-z]+", text.lower()))
    hits = [k for k, desc in LABELS.items() if tokens.intersection(desc.split())]
    if len(hits) != 1:
        return "review"
    if encoder is not None:
        item, first, second = encoder([text, *LABELS.values()])
        scores = [sum(x*y for x,y in zip(item, vec, strict=True))
                  for vec in (first, second)]
        best = list(LABELS)[scores.index(max(scores))]
        if not (max(scores) >= .45 and abs(scores[0]-scores[1]) >= .15
                and hits == [best]):
            return "review"
    return hits[0]


def models():
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    sys.path.insert(0, str(HERE.parent/"chapter-17"))
    from prepare import check
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(str(check("similarity")), device="cpu",
                                local_files_only=True, trust_remote_code=False)
    return lambda texts: model.encode(texts, normalize_embeddings=True).tolist()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",action="store_true")
    enc = models() if parser.parse_args().model else None
    for row in RECEIPTS:
        print(row["id"], classify(row["description"], enc), "expected", row["expected"])
