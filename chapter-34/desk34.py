"""Single operator, fictional records, no transport or customer messaging."""
from collections import Counter
import argparse
import json
from pathlib import Path
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "chapter-25"))
from library25 import policies, answer

DATA = json.loads((HERE / "cases.json").read_text())
INBOX = json.loads((HERE.parent / "chapter-08/leads.json").read_text())["requests"]
SERVICES = {"screen replacement", "cracked glass"}


def support(text, encoder=None):
    words = set(re.findall("[a-z]+", text.lower()))
    if words & {"person", "human", "agent", "supervisor"}:
        return {"queue": "supervisor"}
    if words & {"payment", "charged", "billing", "charge"}:
        return {"queue": "billing"}
    result = answer(text, policies(), encoder)
    if result["status"] != "review draft":
        return {"queue": "triage"}
    response = result["answer"]
    if "supervisor" in response.lower():
        return {"queue": "supervisor", **result}
    return {"queue": "desk", **result}


def thread(turns, encoder=None):
    for number, text in enumerate(turns, 1):
        yield {"thread": "T7", "turn": number, **support(text, encoder)}


def feedback(lines, classifier):
    labels = classifier(lines)
    if len(labels) != len(lines) or any(
            item["label"] not in ("POSITIVE", "NEGATIVE") for item in labels):
        raise ValueError("check model contract")
    return dict(Counter(item["label"] for item in labels))


# book-start qualify
def qualify(lead, rights):
    if lead.get("permission") is not True:
        return "skip"
    if lead["scope"] not in SERVICES:
        return "specialist"
    if rights.get("requested") is not True:
        return "no follow-up"
    if rights.get("crm") is not True:
        return "no CRM"
    return "review"
# book-end qualify


def proposal(lead, rights):
    status = qualify(lead, rights)
    if status != "review":
        return {"id": lead["id"], "status": status}
    contact = rights["contact"]
    if not isinstance(contact, str) or not re.fullmatch("[1-9][0-9]{0,15}", contact):
        raise ValueError("invalid contact")
    if type(rights["revision"]) is not int or rights["revision"] < 1:
        raise ValueError("invalid revision")
    return {"id": lead["id"], "status": status, "revision": rights["revision"],
            "draft": f'Thanks for asking about {lead["scope"]}. Which model needs service?',
            "method": "PATCH", "path": "/crm/objects/2026-09/contacts/" + contact,
            "body": {"properties": {"desk_interest": lead["scope"]}}}


def crm():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE contacts(id TEXT PRIMARY KEY, interest TEXT)")
    db.execute("CREATE TABLE reviews(id TEXT PRIMARY KEY, revision INTEGER)")
    db.execute("INSERT INTO contacts VALUES ('701', NULL)")
    db.commit()
    return db


# book-start accept
def apply_review(db, shown, lead, current, approved):
    fresh = proposal(lead, current)
    if approved is not True or fresh["status"] != "review":
        return "held"
    if fresh != shown:
        return "changed"
    with db:
        saved = db.execute(
            "INSERT INTO reviews VALUES (?, ?) "
            "ON CONFLICT(id) DO NOTHING",
            (lead["id"], fresh["revision"]))
        if not saved.rowcount:
            return "already processed"
        result = db.execute(
            "UPDATE contacts SET interest=? WHERE id=?",
            (lead["scope"], current["contact"]))
        if result.rowcount != 1:
            raise LookupError("missing contact")
    return "updated locally"
# book-end accept


def local_models():
    import os
    os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    sys.path.insert(0, str(HERE.parent / "chapter-17"))
    from prepare import check
    from sentence_transformers import SentenceTransformer
    from transformers import pipeline
    model = SentenceTransformer(str(check("similarity")), device="cpu",
                                local_files_only=True, trust_remote_code=False)
    classifier = pipeline("text-classification", model=str(check("sentiment")),
                          device="cpu", trust_remote_code=False,
                          model_kwargs={"use_safetensors": True})
    return lambda texts: model.encode(texts).tolist(), classifier


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", action="store_true")
    parser.add_argument("--chat", action="store_true")
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    encode, classify = local_models() if args.models else (None, None)
    if args.chat:
        print("Fictional questions only. Type /done to quit.")
        for reply in thread(iter(lambda: input("T7 > "), "/done"), encode):
            print(json.dumps(reply))
        return
    sales = DATA["sales"]
    plans = [proposal(row, sales.get(row["id"], {})) for row in INBOX]
    report = {"support": list(thread(DATA["turns"], encode)), "sales": plans}
    if classify:
        report["feedback"] = feedback(DATA["feedback"], classify)
    print(json.dumps(report, indent=2))
    if args.review:
        db = crm()
        try:
            for lead, plan in zip(INBOX, plans):
                if plan["status"] == "review":
                    ok = input("Apply to local CRM? Type " + lead["id"] + " > ")
                    print(apply_review(db, plan, lead, sales[lead["id"]], ok == lead["id"]))
            print(db.execute("SELECT * FROM contacts").fetchall())
        finally:
            db.close()


if __name__ == "__main__":
    main()
