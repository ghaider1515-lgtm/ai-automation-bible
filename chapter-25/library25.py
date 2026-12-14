"""Search approved sentence windows. All output is intended for a reviewer."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
GUIDE_HASH = "bd2d3235689fd520597fa38b263d37562c97f4ec60855f0fe6f0dbd046e85e2d"
QUESTIONS = json.loads((HERE/"questions.json").read_text())
STOP = set("the what when where which is a on at in do does are how for to of can i we".split())
HOLD = {"status":"needs review","citation":None}


@dataclass(frozen=True)
class Chunk:
    source: str
    start: int
    sentences: tuple[str, ...]

    @property
    def text(self):
        return " ".join(self.sentences)


# book-start windows
def windows(source: str, text: str):
    lines = re.split(r"(?<=\.)\s+", " ".join(text.split()))
    if not lines or any(not s.endswith(".") for s in lines):
        raise ValueError("check sentence boundaries")
    return [Chunk(source, i, tuple(lines[i:i+2]))
            for i in range(max(1, len(lines)-1))]
# book-end windows


def policies():
    rows = json.loads((HERE/"policies.json").read_text())
    return [chunk for row in rows
            if row["role"] == "desk" and row["current"] is True
            for chunk in windows(row["id"], row["text"])]


def pages():
    from pypdf import PdfReader
    raw = (HERE/"guide.pdf").read_bytes()
    if sha256(raw).hexdigest() != GUIDE_HASH:
        raise ValueError("unreviewed PDF")
    doc = PdfReader(BytesIO(raw), strict=True)
    chunks = []
    for number, page in enumerate(doc.pages, 1):
        lines = page.extract_text().splitlines()
        if len(lines) < 3 or lines[1] != f"Fictional field guide / edition 3 / page {number}":
            raise ValueError("check text layer")
        chunks.extend(windows(f"guide-v3 p. {number}", " ".join(lines[2:])))
    return chunks


def terms(text):
    return set(re.findall("[a-z0-9]+", text.lower())) - STOP


def normalized(vector):
    if not vector or not all(type(n) in (float,int) and math.isfinite(n) for n in vector):
        raise ValueError("bad vector")
    size = math.hypot(*vector)
    if not math.isfinite(size) or size == 0:
        raise ValueError("empty vector")
    return [n/size for n in vector]


def semantic(encoder, question, chunks):
    batch = [question] + [c.text for c in chunks]
    vectors = [normalized(v) for v in encoder(batch)]
    if len(vectors) != len(batch) or len(set(map(len,vectors))) != 1:
        raise ValueError("inconsistent embeddings")
    return [sum(a*b for a,b in zip(vectors[0],v)) for v in vectors[1:]]


# book-start fusion
def fuse(rankings):
    points = {}
    for ranking in rankings:
        for rank, key in enumerate(ranking, 1):
            points[key] = points.get(key, 0) + 1 / (60 + rank)
    return sorted(points, key=points.get, reverse=True)
# book-end fusion


def retrieve(question, chunks, encoder=None):
    words = terms(question)
    if not 2 <= len(words) <= 12 or not chunks or len(question) > 160:
        return []
    counts = [len(terms(c.text) & words) for c in chunks]
    keys = range(len(chunks))
    lexical = sorted((i for i in keys if counts[i]), key=counts.__getitem__, reverse=True)
    rankings = [lexical]
    if encoder is not None:
        scores = semantic(encoder, question, chunks)
        rankings.append(sorted(keys, key=scores.__getitem__, reverse=True))
    return [chunks[i] for i in fuse(rankings)[:4]]


def answer(question, chunks, encoder=None, generate=None):
    candidates = retrieve(question, chunks, encoder)
    # Collapse duplicate sentence locations introduced by overlap.
    ranked = {}
    for chunk in candidates:
        for offset, sentence in enumerate(chunk.sentences):
            key = (chunk.source, chunk.start + offset + 1)
            coverage = len(terms(question) & terms(sentence))
            ranked[key] = (coverage, sentence)
    full = [(key, line) for key, (count, line) in ranked.items()
            if count == len(terms(question))]
    if len(full) != 1:
        return dict(HOLD)
    (source, line), evidence = full[0]
    if generate is not None:
        proposed = generate(question, evidence)
        if proposed != evidence:
            return dict(HOLD)
    return {"status":"review draft","answer":evidence,"citation":f"{source}, sentence {line}"}
