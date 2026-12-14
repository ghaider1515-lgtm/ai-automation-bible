"""One trusted operator. No free text supplied to the hosted model."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"projects/inbox"))
from inbox import Router
with (HERE.parent/"projects/inbox/training.csv").open(encoding="utf-8",newline="") as f:
    LOCAL = Router(csv.DictReader(f))
CASES = json.loads((HERE/"cases.json").read_text())
SETTINGS = json.loads((HERE/"settings.json").read_text())
ACTIONS = {"track":"Show the tracking instructions.",
           "inspect":"Ask staff to check the damaged delivery."}


def setup(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS pending(job TEXT PRIMARY KEY, rev INTEGER);
        CREATE TABLE IF NOT EXISTS results(job TEXT, rev INTEGER, action TEXT, PRIMARY KEY(job,rev));
        CREATE TABLE IF NOT EXISTS usage(job TEXT, rev INTEGER, route TEXT, state TEXT,
            inputs INTEGER, outputs INTEGER, micro INTEGER, PRIMARY KEY(job,rev));
    """)


# book-start narrow
def minimize(label, case):
    if case["external"] is not True:
        raise ValueError("no transfer permission")
    if (label, case["state"]) != ("shipping", "damaged"):
        raise ValueError("unapproved evidence")
    return {"department":"shipping", "item_state":"damaged"}
# book-end narrow


def reserve(db, job, rev, settings):
    amount = (settings["input_allowance"] * settings["input_per_million"] +
              settings["max_output"] * settings["output_per_million"])
    if type(amount) is not int or amount <= 0:
        raise ValueError("check rate card")
    # book-start reserve
    with db:
        db.execute("BEGIN IMMEDIATE")
        spent, = db.execute(
            "SELECT COALESCE(SUM(micro), 0) FROM usage"
        ).fetchone()
        if spent + amount > settings["budget_micro_usd"]:
            return False
        db.execute(
            "INSERT INTO usage VALUES (?,?,?, ?,NULL,NULL,?)",
            (job, rev, "cloud", "reserved", amount)
        )
    return True
    # book-end reserve


def simulation(fields):
    return {"action":"inspect"},120,20


def run(db, job, *, cases=CASES, online=True, gateway=simulation, settings=SETTINGS,
        approve=lambda draft:False):
    if job not in cases:
        raise ValueError("unknown case")
    case = cases[job]
    rev = case["revision"]
    args = (job,rev)
    pending = db.execute("SELECT rev FROM pending WHERE job=?",(job,)).fetchone()
    if pending and pending != (rev,):
        return "stale queue entry"
    if db.execute("SELECT 1 FROM usage WHERE job=? AND rev=?",args).fetchone():
        return "already attempted"
    label = LOCAL.route(case["subject"], {"min_known_words":2,"min_odds":3})
    if label == "review":
        return "manual classification"
    if case["complex"] is False:
        if (label,case["state"]) != ("shipping","moving"):
            return "manual handling"
        action = "track"
        with db:
            db.execute("INSERT INTO usage VALUES (?,?,'local','checked',0,0,0)",args)
    else:
        try:
            public = minimize(label,case)
        except ValueError:
            with db:
                db.execute("DELETE FROM pending WHERE job=?",(job,))
            return "cloud denied"
        if not online:
            with db:
                db.execute("INSERT OR IGNORE INTO pending VALUES (?,?)",args)
            return "queued locally"
        if not reserve(db,job,rev,settings):
            return "budget hold"
        with db:
            db.execute("DELETE FROM pending WHERE job=?",(job,))
        try:
            reply, inputs, outputs = gateway(public)
        except Exception:
            return "reconcile unknown usage"
        if any(type(n) is not int or n<0 for n in (inputs,outputs)):
            return "reconcile unknown usage"
        amount = inputs*settings["input_per_million"] + outputs*settings["output_per_million"]
        valid = type(reply) is dict and reply == {"action":"inspect"}
        if inputs>settings["input_allowance"] or outputs>settings["max_output"]:
            valid = False
        with db:
            db.execute("UPDATE usage SET state=?, inputs=?, outputs=?, micro=? WHERE job=? AND rev=?",
                       ("checked" if valid else "rejected",inputs,outputs,amount,*args))
        if not valid:
            return "invalid response"
        action = reply["action"]
    if approve(ACTIONS[action]) is not True:
        return "discarded"
    with db:
        db.execute("INSERT INTO results VALUES (?,?,?)",(*args,action))
    return "approved locally"


def confirm(draft):
    print("Proposed local record",draft)
    return input("Type SAVE to store this version locally. ").strip()=="SAVE"


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("job",choices=CASES)
    cli.add_argument("--offline",action="store_true")
    cli.add_argument("--review",action="store_true")
    cli.add_argument("--paid",action="store_true")
    opts = cli.parse_args()
    adapter = simulation
    if opts.paid:
        from gateway32 import live
        adapter = live
    folder = Path.cwd()/".lab32"
    folder.mkdir(mode=0o700,exist_ok=True)
    with closing(sqlite3.connect(folder/("paid.db" if opts.paid else "demo.db"),timeout=2)) as conn:
        setup(conn)
        print(run(conn,opts.job,online=not opts.offline,gateway=adapter,
                  approve=confirm if opts.review else lambda draft:False))
        print("Usage",conn.execute("SELECT * FROM usage").fetchall())
        print("Approved",conn.execute("SELECT * FROM results").fetchall())
