"""A hybrid policy. Learned initial tool choice, bounded follow-up, no external effects."""
import argparse
import csv
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"projects/inbox"))
from inbox import Router

with (HERE.parent/"projects/inbox/training.csv").open(encoding="utf-8",newline="") as f:
    ROUTER = Router(csv.DictReader(f))
CASES = json.loads((HERE/"cases.json").read_text())
ALLOWED = {"shipping":{"delivery damaged","in transit"},
           "repair":{"inspection booked","awaiting review"},
           "billing":{"disputed","reconciled"}}


# book-start state
@dataclass
class State:
    subject: str
    observations: dict[str, str] = field(default_factory=dict)
    attempts: int = 0


def choose(state):
    seen = state.observations
    if not seen:
        return ROUTER.route(state.subject,
                            {"min_known_words": 2, "min_odds": 3})
    if seen.get("shipping") == "delivery damaged":
        if "repair" not in seen:
            return "repair"
    return "finish"
# book-end state


def decided(state):
    seen = state.observations
    if not seen:
        return "no evidence"
    if seen.get("shipping") == "delivery damaged" and "repair" not in seen:
        return "missing inspection status"
    if seen.get("billing") == "disputed":
        return "billing specialist"
    if seen.get("repair") == "awaiting review":
        return "repair specialist"
    return "evidence ready"


def run(case, budget=2, policy=choose, clock=monotonic):
    if type(budget) is not int or not 0 <= budget <= 3:
        raise ValueError("budget must be an integer from zero to three")
    state = State(case["subject"])
    deadline = clock() + 1.0
    # Bind authorized resources here. The policy cannot supply a ticket ID.
    tools = {name: (lambda key=name: case["records"].get(key)) for name in ALLOWED}

    def stop(reason):
        return {"reason":reason, "attempts":state.attempts,
                "evidence":dict(state.observations), "review_required":True}

    # book-start loop
    for _ in range(budget + 1):
        if clock() >= deadline:
            return stop("time limit")
        snapshot = State(state.subject, dict(state.observations),
                         state.attempts)
        action = policy(snapshot)
        if clock() >= deadline:
            return stop("time limit")
        if action == "finish":
            return stop(decided(state))
        if action == "review":
            return stop("unclear request")
        if not isinstance(action, str) or action not in tools:
            return stop("unknown tool")
        if action in state.observations:
            return stop("repeated lookup")
        if state.attempts >= budget:
            return stop("action limit")
        state.attempts += 1
        result = tools[action]()
        if clock() >= deadline:
            return stop("time limit")
        valid = isinstance(result, str)
        if not valid or result not in ALLOWED[action]:
            return stop("check source")
        state.observations[action] = result
    return stop("decision limit")
    # book-end loop


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--budget", type=int, default=2)
    args = parser.parse_args()
    print(json.dumps(run(CASES[args.case],args.budget),indent=2))
