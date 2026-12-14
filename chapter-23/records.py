"""Only synthetic fixture identifiers can enter these demonstration threads."""
from contextlib import closing
from pathlib import Path
import sqlite3

REQUESTS = {"S1":"parcel tracking delay", "S2":"invoice payment duplicate"}
DOCUMENTS = {"D1":"ticket=R48\nparts=2300", "D2":"ticket=R50",
             "D3":"ticket=R51\nparts=4400\nparts=3300"}
SUPPLEMENT = {"R50": "2900"}
REPLY = "Please check the tracking link in your dispatch email."


def extract(doc: str, field: str) -> str:
    if field not in ("ticket", "parts") or doc not in DOCUMENTS:
        raise ValueError("not permitted")
    values = [line.split("=",1)[1] for line in DOCUMENTS[doc].splitlines()
              if line.startswith(field+"=")]
    if len(values) > 1:
        return "conflict"
    return values[0] if values else ""


def choose(state: dict) -> str:
    if state["reads"] >= 2 and not state.get("parts"):
        return "hold"
    if "ticket" not in state:
        return "read"
    if state["ticket"] not in ("R48","R50","R51") or state["parts"] == "conflict":
        return "hold"
    if state["parts"] == "":
        return "supplement"
    return "store" if valid(state) else "hold"


def valid(state: dict) -> bool:
    amount = state["parts"]
    return (type(amount) is str and amount.isascii() and amount.isdigit()
            and 1 <= len(amount) <= 5 and 1 <= int(amount) <= 50000)


def save(folder: Path, key: str, body: str) -> None:
    if key not in REQUESTS and key not in DOCUMENTS:
        raise ValueError("unknown thread")
    with closing(sqlite3.connect(folder / "queue.db", timeout=2)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS queue(job TEXT PRIMARY KEY, body TEXT NOT NULL)")
        # book-start once
        db.execute(
            "INSERT INTO queue VALUES (?, ?) "
            "ON CONFLICT(job) DO NOTHING", (key, body)
        )
        old = db.execute(
            "SELECT body FROM queue WHERE job = ?", (key,)
        ).fetchone()
        if old != (body,):
            raise ValueError("same job, different content")
        # book-end once
