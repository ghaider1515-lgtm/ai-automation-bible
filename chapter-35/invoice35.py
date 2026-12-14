"""Constrained fixture intake. No bank, payment or accounting interfaces."""
import argparse
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import subprocess

HERE = Path(__file__).resolve().parent
DIGEST = "685910dd4c82fe6b55cc62b454d9e6bdf7d0b5fbf2d1390ecc4d8e45d0d8dcad"
LIMIT = 64 * 1024
MONEY = ("Parts", "Delivery", "Tax", "Total")


def verify(raw):
    if len(raw) > LIMIT or sha256(raw).hexdigest() != DIGEST:
        raise ValueError("only the supplied synthetic PDF is permitted")


def extract(raw):
    verify(raw)
    from pypdf import PdfReader
    doc = PdfReader(BytesIO(raw), strict=True)
    if len(doc.pages) != 1:
        raise ValueError("expected one page")
    return doc.pages[0].extract_text()


def fields(text):
    rows = text.strip().splitlines()
    if not rows or rows[0] != "Synthetic Invoice":
        raise ValueError("unexpected header")
    record = {}
    for line in rows[1:]:
        key, value = line.split(maxsplit=1)
        if key in record:
            raise ValueError("duplicate field")
        record[key] = value
    if set(record) != {"Vendor", "Number", "Currency", *MONEY}:
        raise ValueError("unexpected fields")
    if record["Vendor"] != "Birch" or record["Currency"] != "USD":
        raise ValueError("check vendor and currency")
    if not re.fullmatch("BX-[0-9]{3}", record["Number"]):
        raise ValueError("check invoice number")
    return record


# book-start total
def check_total(record):
    amounts = []
    for key in MONEY:
        value = record[key]
        if not re.fullmatch(r"(0|[1-9][0-9]{0,5})\.[0-9]{2}", value):
            raise ValueError("check amount format")
        amounts.append(Decimal(value))
    parts, delivery, tax, total = amounts
    if parts + delivery + tax != total or total <= 0:
        raise ValueError("check invoice arithmetic")
# book-end total


def connect(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS bills (
        vendor TEXT, number TEXT, payload TEXT NOT NULL, status TEXT NOT NULL,
        PRIMARY KEY(vendor,number))""")
    return db


def serialize(record):
    return json.dumps(record, sort_keys=True)


def ingest(db, text):
    record = fields(text)
    check_total(record)
    key = (record["Vendor"], record["Number"])
    with db:
        saved = db.execute("INSERT INTO bills VALUES (?,?,?,'pending') "
                           "ON CONFLICT(vendor,number) DO NOTHING",
                           (*key,serialize(record)))
        if saved.rowcount == 1:
            return "pending"
        previous, = db.execute("SELECT payload FROM bills WHERE vendor=? AND number=?",
                               key).fetchone()
        return "duplicate" if previous == serialize(record) else "conflict"


# book-start decision
def decide(db, shown, choice):
    if choice not in ("accepted", "rejected"):
        return "held"
    with db:
        changed = db.execute(
            "UPDATE bills SET status=? "
            "WHERE vendor=? AND number=? "
            "AND payload=? AND status='pending'",
            (choice, shown["Vendor"], shown["Number"],
             serialize(shown)))
        return choice if changed.rowcount == 1 else "stale"
# book-end decision


def export(db, output):
    table = csv.writer(output)
    table.writerow(["vendor","number","currency","total","status"])
    for payload, status in db.execute("SELECT payload,status FROM bills ORDER BY number"):
        row = json.loads(payload)
        table.writerow([row[k] for k in ("Vendor","Number","Currency","Total")] + [status])


def clause(text):
    hits = [(n,line) for n,line in enumerate(text.splitlines(),1)
            if line.startswith("Service ends ")]
    if len(hits) != 1:
        return None
    number, quote = hits[0]
    match = re.fullmatch(r"Service ends ([0-9]{4}-[0-9]{2}-[0-9]{2})\.", quote)
    if not match:
        return None
    try:
        end = date.fromisoformat(match[1])
    except ValueError:
        return None
    return {"line": number, "quote": quote, "candidate": str(end)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ocr", action="store_true")
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    with (HERE / "invoice.pdf").open("rb") as source:
        text = extract(source.read(LIMIT+1))
    record = fields(text)
    if args.ocr:
        scanned = subprocess.run(["swift","read35.swift"],cwd=HERE,check=True,
                                 capture_output=True,text=True,timeout=180).stdout
        print(scanned)
        if fields(scanned) != record:
            raise ValueError("check OCR against original")
        print("OCR agrees on all seven fields")
        text = scanned
    print(json.dumps(record, indent=2))
    print("Contract:", clause((HERE/"contract.txt").read_text()))
    db = connect("practice35.sqlite")
    try:
        status = ingest(db, text)
        print(status)
        if status == "conflict":
            return
        if args.review:
            print(decide(db, record, input("Record only (accepted/rejected/hold) > ")))
        with open("review35.csv","w",encoding="utf-8",newline="") as output:
            export(db,output)
    finally:
        db.close()


if __name__ == "__main__":
    main()
