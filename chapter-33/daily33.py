"""Read-only office workflow. Build a review packet without sending or scheduling."""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"projects/inbox"))
from inbox import Router, RESPONSES

with (HERE.parent/"projects/inbox/training.csv").open(encoding="utf-8",newline="") as f:
    MODEL = Router(csv.DictReader(f))


def load_cases(path=HERE/"cases.csv"):
    with path.open(encoding="utf-8",newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["id","status","subject"]:
            raise ValueError("check header")
        distinct = {}
        for index,row in enumerate(reader):
            if index >= 100 or None in row or None in row.values():
                raise ValueError("check practice file")
            key = row["id"]
            if not re.fullmatch("A[0-9]{1,3}",key) or row["status"] not in ("open","closed"):
                raise ValueError("invalid case")
            if not re.fullmatch(r"[A-Za-z][A-Za-z ]{0,99}",row["subject"]):
                raise ValueError("check subject")
            if key in distinct and distinct[key]!=row:
                raise ValueError("conflicting case")
            distinct[key]=row
    return list(distinct.values())


def inbox_rows():
    for row in load_cases():
        route = MODEL.route(row["subject"],{"min_known_words":2,"min_odds":3})
        reply = RESPONSES.get(route,"Manual review") if row["status"]=="open" else "Closed"
        yield {**row,"route":route,"draft":reply,"folder":"cases/"+route+"/"+row["id"]}


# book-start extract
def minutes(text):
    entries = []
    for match in re.finditer(r"[^.!?\s][^.!?]*[.!?]?", text):
        line = match.group()
        kind = "review"
        if line.startswith("We decided to "):
            kind = "decision"
        elif re.fullmatch(r"Do not .+\.", line):
            kind = "restriction"
        elif re.fullmatch(r"[A-Z][a-z]+ will [a-z ]+ by "
                          r"[A-Z][a-z]+day\.", line):
            kind = "candidate"
        entries.append({"kind":kind, "text":line,
                        "span":match.span()})
    return entries
# book-end extract


def proposals(text):
    entries = minutes(text)
    candidates = []
    for row in entries:
        if row["kind"] == "candidate":
            who, rest = row["text"][:-1].split(" will ",1)
            task, day = rest.rsplit(" by ",1)
            if task.startswith("not ") or day not in ("Monday","Tuesday","Wednesday",
                    "Thursday","Friday","Saturday","Sunday"):
                continue
            candidates.append({"owner":who,"task":task,"day":day,"source":row["span"],
                               "status":"confirm date and intent"})
    return {"transcript":text,"evidence":entries,"summary":[r["text"] for r in entries
            if r["kind"] in {"decision","restriction"}],"tasks":candidates}


def conflict(start, end, occupied):
    if start.tzinfo is None or end.tzinfo is None or end <= start:
        raise ValueError("check time")
    return any(start < until and since < end for since,until in occupied)


def calendar_demo():
    zone = ZoneInfo("Asia/Dubai")
    def point(hour):
        return datetime(2026,4,10,hour,tzinfo=zone)
    return {"proposed":point(10).isoformat(),"end":point(11).isoformat(),
            "overlap":conflict(point(10),point(11),[(point(9),point(11))]),
            "state":"hold","calendar_writes":0}


def packet(text):
    rows = list(inbox_rows())
    report = {s:sum(row["status"]==s for row in rows) for s in ("open","closed")}
    return {"day":"2026-04-08", "inbox":rows, "totals":report, "minutes":proposals(text),
            "separate_calendar_example":calendar_demo(),"outbound":0}


def transcribe(path):
    sys.path.insert(0,str(HERE.parent/"chapter-17"))
    from run import transcribe as listen,check
    return listen(check("speech"),"cpu",path)()


if __name__=="__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--wav",type=Path)
    clip = args.parse_args().wav
    text = transcribe(clip) if clip else (HERE/"meeting.txt").read_text().strip()
    print(json.dumps(packet(text),indent=2))
