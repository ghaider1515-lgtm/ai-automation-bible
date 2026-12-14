"""Check a small, trusted UTF-8 parts export. Write one JSON document."""
import csv
import json
import os
from pathlib import Path
import sys


# book-start record
def normalize(row):
    if None in row or None in row.values():
        raise ValueError("wrong column count")
    ticket = row["ticket"].strip()
    part = row["part"].strip()
    raw = row["units"].strip()
    if not ticket or not part:
        raise ValueError("missing ticket or part")
    if not (raw.isascii() and raw.isdecimal() and len(raw) <= 3):
        raise ValueError("use one to three digits")
    units = int(raw)
    if units == 0:
        raise ValueError("zero units")
    return {"ticket": ticket, "part": part, "units": units}
# book-end record


# book-start batch
def convert(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != ["ticket", "part", "units"]:
        raise ValueError("unexpected header")
    accepted, issues = [], []
    seen = set()
    for number, row in enumerate(reader, start=1):
        try:
            item = normalize(row)
            ticket = item["ticket"]
            if ticket in seen:
                raise ValueError("repeated ticket")
        except ValueError as error:
            issues.append({"record": number, "reason": str(error)})
            continue
        seen.add(ticket)
        accepted.append(item)
    return {"accepted": accepted, "issues": issues}
# book-end batch


# book-start main
def main():
    sample = Path(__file__).with_name("parts.csv")
    source = os.getenv("PARTS_FILE", str(sample))
    try:
        with open(source, encoding="utf-8-sig", newline="") as f:
            result = convert(f)
    except (OSError, ValueError, csv.Error) as error:
        reason = type(error).__name__
        print("Batch stopped:", reason, file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
# book-end main
