"""Constrained research agents. No web access or generating model at runtime."""
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re

PIN = "654aa5b2b3427b94d59902a85cfc0ed3c0b38508390d220a5eeac50c3f779679"
PATH = Path(__file__).with_name("cards.json")
SCOPE = {"protocol":("330","331"), "connection":("335","336")}
PLANS = {
    "compatibility":{"protocol":"request version", "connection":"standard transports"},
    "ownership":{"protocol":"host permissions", "connection":"launches subprocess"},
    "pricing":{"protocol":"price request", "connection":"connection charges"},
}


@dataclass(frozen=True)
class Evidence:
    role: str
    source: str
    line: int
    claim: str


def approved(path=PATH):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("unreviewed notes")
    return json.loads(raw)


def terms(text: str) -> set[str]:
    return set(re.findall("[a-z]+", text.lower()))


def read(role, key):
    if key not in SCOPE[role]:
        raise ValueError("out of scope")
    return tuple(approved()[key]["notes"])


# book-start seek
def seek(role, goal, allowance):
    wanted = terms(goal)
    remaining = list(SCOPE[role])
    for _ in range(min(allowance, len(remaining))):
        key = remaining.pop(0)
        lines = read(role, key)
        matches = [i for i, line in enumerate(lines)
                   if wanted <= terms(line)]
        if len(matches) > 1:
            raise ValueError("ambiguous evidence")
        if matches:
            index = matches[0]
            return Evidence(role, key, index, lines[index])
    raise ValueError("no support within budget")
# book-end seek


def audit(item: Evidence, role: str, goal: str) -> str:
    if type(item) is not Evidence or item.role != role:
        raise ValueError("wrong assignment")
    lines = read(role, item.source)
    if type(item.line) is not int or not 0 <= item.line < len(lines):
        raise ValueError("bad locator")
    if item.claim != lines[item.line] or not terms(goal) <= terms(item.claim):
        raise ValueError("unsupported text")
    card = approved()[item.source]
    label = f"{item.source} · {card['locator']} · note {item.line+1}"
    return f"- {item.claim} [{label}]({card['url']})"


def report(topic: str, budget=4, worker=seek) -> str:
    if topic not in PLANS or type(budget) is not int or not 2 <= budget <= 4:
        raise ValueError("check plan and read budget")
    plan = PLANS[topic]
    # Allocate read slots up front. The first worker gets any odd slot.
    quotas = {"protocol": (budget+1)//2, "connection": budget//2}
    # book-start gather
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {
            role: pool.submit(worker, role, goal, quotas[role])
            for role, goal in plan.items()
        }
        _, pending = wait(jobs.values(), timeout=2)
        if pending:
            for job in pending:
                job.cancel()
            raise TimeoutError("incomplete team")
        rows = [audit(jobs[r].result(), r, plan[r]) for r in plan]
    # book-end gather
    return "\n\n".join([f"# MCP {topic} · review draft", *rows])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("topic",choices=PLANS)
    parser.add_argument("--budget",type=int,default=4)
    args = parser.parse_args()
    try:
        print(report(args.topic,args.budget))
    except (ValueError,OSError,TimeoutError) as exc:
        raise SystemExit(f"Hold for review. {exc}")
