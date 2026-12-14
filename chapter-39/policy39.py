"""Offline policy rehearsal. No connector or action execution."""
from datetime import date
from pathlib import Path
import json

BASE = {"tenant":"birch","role":"reviewer","scope":"support"}
CASE = {"tenant":"birch","purpose":"support","revision":4,"verified":True}
REQUEST = {"action":"draft","revision":4}


# book-start policy
def gate(actor, record, request):
    if actor.get("role") != "reviewer":
        return "deny"
    if actor.get("tenant") not in ("birch","cedar"):
        return "deny"
    if actor["tenant"] != record.get("tenant"):
        return "deny"
    if actor.get("scope") != "support":
        return "deny"
    if record.get("purpose") != "support":
        return "deny"
    if type(request) is not dict or set(request) != {
            "action", "revision"}:
        return "deny"
    if request["action"] != "draft":
        return "deny"
    if record.get("verified") is not True:
        return "hold"
    if type(request["revision"]) is not int:
        return "hold"
    if request["revision"] != record.get("revision"):
        return "hold"
    return "staff review"
# book-end policy


def retention(row, today):
    if row.get("hold") is not False:
        return "check hold"
    try:
        expiry = date.fromisoformat(row["expires"])
    except (KeyError, TypeError, ValueError):
        return "check schedule"
    return "review removal" if today >= expiry else "keep"


def parity(rows):
    out = {}
    for row in rows:
        if type(row["correct"]) is not bool:
            raise ValueError("require human label")
        group = out.setdefault(row["set"], {"errors":0,"cases":0})
        group["cases"] += 1
        group["errors"] += int(not row["correct"])
    return out


def drill():
    rows = json.loads(Path(__file__).with_name("evaluation.json").read_text())
    return {"current":gate(BASE,CASE,REQUEST),
            "different_shop":gate(BASE,CASE | {"tenant":"cedar"},REQUEST),
            "unverified":gate(BASE,CASE | {"verified":False},REQUEST),
            "side_effect":gate(BASE,CASE,REQUEST | {"action":"send"}),
            "expired":retention({"expires":"2027-03-01","hold":False},date(2027,3,1)),
            "evaluation":parity(rows)}


if __name__ == "__main__":
    print(json.dumps(drill(),indent=2))
