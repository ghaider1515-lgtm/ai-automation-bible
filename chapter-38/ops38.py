"""One-machine operator console for the Chapter 37 practice service."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import random
import sqlite3
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"chapter-37"))
import shop37 as shop

LIMIT = 3
DB = Path("practice37.sqlite")


# book-start recover
def recover(db, now):
    with db:
        expired = db.execute(
            "UPDATE jobs SET lease=NULL, due=?, "
            "state=CASE WHEN attempts>=? THEN 'dead' "
            "ELSE 'retry' END "
            "WHERE state='running' AND due<=?",
            (now, LIMIT, now))
        return expired.rowcount
# book-end recover


def tick(db, provider=shop.local, clock=time.time, jitter=random.randint):
    started = clock()
    now = int(started)
    expired = recover(db,now)
    job = shop.claim(db,now)
    if not job:
        return {"event":"idle","recovered":expired}
    identity = [job["tenant"],job["token"]]
    trace = sha256(json.dumps(identity).encode()).hexdigest()[:16]
    output, due = None, 0
    try:
        output = shop.catalog(shop.SHOPS[job["tenant"]],provider)
        state = "done"
    except TimeoutError:
        state = "dead"
        if job["attempts"] < LIMIT:
            state = "retry"
            due = int(clock()) + 2**job["attempts"] + jitter(0,2)
    except (ValueError,KeyError):
        state = "dead"
    if not shop.finish(db,job,state,output,due,int(clock())):
        state = "lost lease"
    return {"event":state, "trace":trace, "attempt":job["attempts"],
            "elapsed_ms":round((clock()-started)*1000), "recovered":expired}


def snapshot(db, now, threshold=60):
    rows = db.execute("SELECT state,count(*) AS n,min(created) AS oldest,"
                      "sum(attempts) AS tries FROM jobs GROUP BY state").fetchall()
    counts = {s:0 for s in ("queued","retry","running","done","dead")}
    ages = [0]
    attempts = 0
    for row in rows:
        counts[row["state"]] = row["n"]
        attempts += row["tries"]
        if row["state"] in ("running","queued","retry"):
            ages.append(now-row["oldest"])
    alerts = []
    if max(ages) >= threshold:
        alerts.append("old work")
    if counts["dead"]:
        alerts.append("inspect dead jobs")
    return {"sampled":now,"counts":counts,"oldest_open_s":max(ages),
            "attempts":attempts,"alerts":alerts}


def backup(db, dest):
    with dest.open("xb"):
        pass
    with closing(sqlite3.connect(dest)) as copy:
        db.backup(copy)
        if copy.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("check snapshot")


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["worker","monitor","check","backup"])
    parser.add_argument("--db",type=Path,default=DB)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    if not args.db.is_file():
        raise SystemExit("initialize the Chapter 37 shop first")
    with closing(shop.connect(args.db)) as db:
        if args.mode == "backup":
            if not args.out:
                parser.error("supply a new --out path")
            backup(db,args.out)
            return
        while True:
            if args.mode == "worker":
                event = tick(db)
                if event["event"] != "idle":
                    print(json.dumps(event),flush=True)
                else:
                    time.sleep(.25)
            else:
                event = snapshot(db,int(time.time()))
                print(json.dumps(event),flush=True)
                if args.mode == "check":
                    raise SystemExit(2 if event["alerts"] else 0)
                time.sleep(5)


if __name__ == "__main__":
    run()
