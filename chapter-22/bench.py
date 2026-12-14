"""Private, synthetic price catalog. Each process has its own temporary copy."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

BOOK = Path(__file__).with_name("handbook.txt")
PARTS = ("battery", "screen")


def price(part: str) -> int:
    if part not in PARTS:
        raise ValueError("unknown part")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "prices.db"
        with closing(sqlite3.connect(path)) as seed:
            seed.execute("CREATE TABLE prices(part TEXT PRIMARY KEY, cents INTEGER)")
            seed.executemany("INSERT INTO prices VALUES (?, ?)",
                             [("battery", 1850), ("screen", 4900)])
            seed.commit()
        return read_price(path, part)


# book-start price
def read_price(path: Path, part: str) -> int:
    uri = path.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=1)) as db:
        row = db.execute(
            "SELECT cents FROM prices WHERE part = ?", (part,)
        ).fetchone()
    if row is None or type(row[0]) is not int:
        raise ValueError("price unavailable")
    if not 1 <= row[0] <= 50000:
        raise ValueError("price outside catalog limits")
    return row[0]
# book-end price


def note(part: str) -> str:
    if part not in PARTS or BOOK.is_symlink():
        raise ValueError("unavailable")
    with BOOK.open(encoding="utf-8") as source:
        text = source.read(2049)
    if len(text) > 2048:
        raise ValueError("manual too long")
    prefix = part.title() + " | "
    hits = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
    if len(hits) != 1:
        raise ValueError("ambiguous or missing rule")
    return hits[0]


def multiply(cents: int, count: int) -> int:
    if type(cents) is not int or not 1 <= cents <= 50000:
        raise ValueError("check cents")
    if type(count) is not int or not 1 <= count <= 5:
        raise ValueError("check count")
    return cents * count


def checked(result, expected):
    if type(result) is not dict or set(result) != {"result"}:
        raise ValueError("unexpected result fields")
    value = result["result"]
    if type(value) is not type(expected) or value != expected:
        raise ValueError("unexpected result value")
    return value
