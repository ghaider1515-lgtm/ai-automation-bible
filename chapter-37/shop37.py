"""Synthetic shops. SQLite holds queued work and one fictional billing period."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "projects/inbox"))
from inbox import Router
with (HERE.parent/"projects/inbox/training.csv").open(newline="") as stream:
    ROUTER = Router(csv.DictReader(stream))
SHOPS = json.loads((HERE/"shops.json").read_text())
PLANS = {"studio":(3,1200), "basic":(1,500)}
KINDS = {"tray":"storage", "labels":"stationery"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS plans(
 tenant TEXT PRIMARY KEY, active INTEGER NOT NULL, cap INTEGER NOT NULL,
 cents INTEGER NOT NULL, used INTEGER NOT NULL CHECK(used BETWEEN 0 AND cap));
CREATE TABLE IF NOT EXISTS jobs(
 tenant TEXT, token TEXT, sku TEXT, state TEXT, created INTEGER,
 attempts INTEGER DEFAULT 0, due INTEGER DEFAULT 0, lease TEXT, output TEXT,
 PRIMARY KEY(tenant,token), FOREIGN KEY(tenant) REFERENCES plans(tenant));
CREATE INDEX IF NOT EXISTS ready ON jobs(state,due);
"""


def connect(path):
    db = sqlite3.connect(path, timeout=3)
    db.execute("PRAGMA foreign_keys=ON")
    db.row_factory = sqlite3.Row
    return db


def init(path):
    with closing(connect(path)) as db, db:
        db.executescript(SCHEMA)
        for tenant, shop in SHOPS.items():
            db.execute("INSERT OR IGNORE INTO plans VALUES (?,1,?,?,0)",
                       (tenant,*PLANS[shop["plan"]]))


def local(text):
    return ROUTER.route(text, {"min_known_words":2,"min_odds":3})


def catalog(shop, provider=local):
    counts = Counter(provider(text) for text in shop["reviews"])
    if set(counts) - {"billing","shipping","repair","review"}:
        raise ValueError("unexpected category")
    available = shop["stock"] - shop["reserved"]
    if available < 0:
        raise ValueError("inspect inventory")
    return {"description":shop["item"] + " · " + shop["fact"],
            "category":KINDS.get(shop["type"], "review"),
            "available":available, "topics":dict(counts),
            "status":"staff review"}


def invoice(db, tenant):
    row = db.execute("SELECT * FROM plans WHERE tenant=?", (tenant,)).fetchone()
    return {"period":"2027-02", "sandbox_usd_cents":row["cents"],
            "used":row["used"],"limit":row["cap"],"active":bool(row["active"])}


def lookup(db, tenant, token):
    row = db.execute("SELECT state,output FROM jobs WHERE tenant=? AND token=?",
                     (tenant,token)).fetchone()
    if row is None:
        return None
    return {"id":token,"state":row["state"],
            "report":json.loads(row["output"]) if row["output"] else None}


# book-start reserve
def submit(db, tenant, token, sku):
    if sku != SHOPS[tenant]["sku"]:
        raise ValueError("unknown product")
    if not re.fullmatch("[a-zA-Z0-9-]{8,64}", token):
        raise ValueError("bad key")
    with db:
        db.execute("BEGIN IMMEDIATE")
        prior = lookup(db, tenant, token)
        if prior:
            return prior
        saved = db.execute(
            "UPDATE plans SET used=used+1 "
            "WHERE tenant=? AND active=1 AND used<cap",
            (tenant,))
        if saved.rowcount != 1:
            raise PermissionError("check plan or allowance")
        db.execute(
            "INSERT INTO jobs(tenant,token,sku,state,created) "
            "VALUES (?,?,?,'queued',?)",
            (tenant,token,sku,int(time.time())))
        return lookup(db, tenant, token)
# book-end reserve


def claim(db, now, seconds=30):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM jobs WHERE state IN ('queued','retry') "
                         "AND due<=? ORDER BY created,rowid LIMIT 1", (now,)).fetchone()
        if row is None:
            return None
        lease = secrets.token_hex(16)
        db.execute("UPDATE jobs SET state='running', attempts=attempts+1, "
                   "lease=?,due=? WHERE tenant=? AND token=?",
                   (lease,now+seconds,row["tenant"],row["token"]))
        return dict(row) | {"lease":lease,"attempts":row["attempts"]+1,"due":now+seconds}


def finish(db, job, state, output=None, due=0, now=None):
    if now is None:
        now = int(time.time())
    with db:
        saved = db.execute(
            "UPDATE jobs SET state=?,output=?,lease=NULL,due=? "
            "WHERE tenant=? AND token=? AND state='running' AND lease=? AND due>?",
            (state,json.dumps(output) if output else None,due,
             job["tenant"],job["token"],job["lease"],now))
        return saved.rowcount == 1


def work(db, provider=local):
    job = claim(db, int(time.time()))
    if job is None:
        return False
    try:
        result = catalog(SHOPS[job["tenant"]],provider)
    except (TimeoutError,ValueError,KeyError):
        finish(db,job,"dead")
    else:
        finish(db,job,"done",result)
    return True


if __name__ == "__main__":
    print(json.dumps({name:catalog(shop) for name, shop in SHOPS.items()},indent=2))
