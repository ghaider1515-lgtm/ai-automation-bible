"""Prepare a private proof folder. There is no scheduler or publishing capability."""
from datetime import date, timedelta
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import sys
import argparse

HERE = Path(__file__).resolve().parent
BRIEF = json.loads((HERE / "brief36.json").read_text())
SCRIPT = (HERE.parent / "chapter-33/meeting.txt").read_text().strip()
LANGS = {"fr-FR": "French", "de-DE": "German"}


def fingerprint(brief):
    raw = json.dumps(brief, sort_keys=True, ensure_ascii=False)
    return sha256(raw.encode()).hexdigest()


def calendar(brief):
    start = date.fromisoformat(brief["start"])
    facts = brief["claims"]
    drafts = [
        ("article", "What comes with the tray?", [0,1,2]),
        ("social", "Sorting small parts?", [1,2]),
        ("catalog", brief["id"], [0,1,2])]
    for offset, (kind, title, refs) in enumerate(drafts):
        body = " ".join(facts[i] for i in refs)
        if kind == "article":
            body = ("Imagine unpacking a tray for your first repair. "
                    "What would you still need to supply?\n\n" + body +
                    "\n\nBefore ordering, list the parts you want to sort. "
                    "Ask for the inside measurements if a particular piece needs to fit.")
        if kind == "social":
            body = "Consider the TR-4 tray. " + body
        yield {"date": str(start + timedelta(days=offset*2)),
               "channel": kind, "title": title,
               "body": body,
               "source": brief["source"], "lines": [i+1 for i in refs],
               "revision": brief["revision"], "hash": fingerprint(brief),
               "state": "editorial review"}


# book-start locale
def inspect_copy(source, lines, term):
    flags = []
    if len(lines) != len(source):
        flags.append("alignment")
    for n, (a,b) in enumerate(zip(source, lines), 1):
        if re.findall(r"[0-9]+", a) != re.findall(r"[0-9]+", b):
            flags.append(f"numbers on line {n}")
        if re.search(r"\b(\w+)(?:\s+\1){2,}\b", b, re.I):
            flags.append(f"repetition on line {n}")
        if not b.strip() or a == b:
            flags.append(f"inspect line {n}")
    if not lines or term not in lines[0].split(".")[0].split():
        flags.append("material")
    return {"flags": flags, "state": "bilingual review"}
# book-end locale


def valid_version(brief, saved):
    return "review" if saved["hash"] == fingerprint(brief) else "stale"


def local_writer():
    sys.path.insert(0,str(HERE.parent/"chapter-17"))
    from run import check
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    folder = check("summary")
    options = dict(local_files_only=True, trust_remote_code=False)
    tokenizer = AutoTokenizer.from_pretrained(folder, **options)
    model = AutoModelForSeq2SeqLM.from_pretrained(
        folder, use_safetensors=True, **options).eval()

    def write(task):
        x = tokenizer(task, return_tensors="pt")
        y = model.generate(**x, do_sample=False, max_new_tokens=55)
        return tokenizer.decode(y[0], skip_special_tokens=True)
    return write


def audio(text, permitted):
    if permitted is not True or text != SCRIPT:
        raise ValueError("hold for audio review")
    sys.path.insert(0, str(HERE.parent / "chapter-33"))
    from daily33 import proposals
    selected = proposals(text)["summary"]
    return {"internal_note": " ".join(selected), "source": "practice meeting",
            "scope": "internal review only", "publish": False}


def build(brief, write=None, clip=None, permitted=False):
    if brief["purpose"] != "private exercise":
        raise ValueError("check purpose")
    if fingerprint(brief) != "2ec956a86077f20fd4b68f84d529e38947e52e7ff6c3dd7ed44adfbe72625cea":
        raise ValueError("unrecognized brief")
    transcript = SCRIPT
    if clip is not None:
        if permitted is not True:
            raise ValueError("confirm permission before reading audio")
        sys.path.insert(0, str(HERE.parent / "chapter-33"))
        from daily33 import transcribe
        transcript = transcribe(clip)
    packet = {"calendar":list(calendar(brief)), "locales":{},
              "audio":audio(transcript, True), "publications":0}
    source = brief["claims"]
    if write:
        packet["candidate"] = {"summary":write("Summarize: " + " ".join(source)),
                               "state":"check all claims"}
    for tag, language in LANGS.items():
        lines = ([write(f"Translate English to {language}: " + s) for s in source]
                 if write else brief["translations"][tag])
        packet["locales"][tag] = {"lines":lines, "hash":fingerprint(brief),
                                  "origin":"model" if write else "exercise file",
                                  **inspect_copy(source,lines,brief["terms"][tag])}
    return packet


def diagram(brief):
    if brief != BRIEF or brief["claims"][1] != "It has 4 compartments.":
        raise ValueError("check the artwork")
    cells = "".join(f'<rect x="{x}" y="{y}" width="172" height="100" rx="9"/>'
                    for y in (60,176) for x in (70,258))
    title = escape(brief["id"]+" · Four compartments · concept only")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 360">
<title>{title}</title>
<rect width="500" height="360" fill="#fffaf1"/>
<rect x="53" y="43" width="394" height="250" rx="18" fill="#755027"/>
<g fill="#e8bf72" stroke="#513d20" stroke-width="3">{cells}</g>
<text x="250" y="329" text-anchor="middle" font-size="17">{title}</text>
</svg>'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", action="store_true")
    parser.add_argument("--wav", type=Path)
    parser.add_argument("--authorized-practice", action="store_true")
    parser.add_argument("--out",type=Path,default=Path("private-proof"))
    args = parser.parse_args()
    report = build(BRIEF, local_writer() if args.models else None, args.wav, args.authorized_practice)
    args.out.mkdir(exist_ok=False)
    (args.out/"tray.svg").write_text(diagram(BRIEF),encoding="utf-8")
    (args.out/"review.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",
                                         encoding="utf-8")
    print(args.out, "review only")
