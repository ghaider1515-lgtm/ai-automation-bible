"""Integer minutes stand in for a trusted server clock. Memory lives in this process."""
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-25"))
from library25 import answer, policies

REWRITES = {"When must I bring back a loan device?":"When are loan devices due?"}


@dataclass(frozen=True)
class Entry:
    topic: str
    expires: int


class Memory:
    def __init__(self):
        self.entries = {}

    def remember(self, owner, thread, topic, now):
        if topic not in ("loan","returns"):
            raise ValueError("topic outside scope")
        self.entries[(owner,thread)] = Entry(topic, now+15)

    # book-start expire
    def recall(self, owner, thread, now):
        key = (owner, thread)
        item = self.entries.get(key)
        if item is None:
            return None
        if now >= item.expires:
            del self.entries[key]
            return None
        return item.topic
    # book-end expire

    def sweep(self, now):
        for owner, thread in list(self.entries):
            self.recall(owner, thread, now)


def search(question):
    variants = [question]
    if question in REWRITES:
        variants.append(REWRITES[question])
    results = {}
    for query in variants:
        hit = answer(query, policies())
        if hit["citation"]:
            results[hit["citation"]] = hit["answer"]
    return results if len(results)==1 else {}


if __name__ == "__main__":
    question = next(iter(REWRITES))
    print("Original",answer(question, policies()))
    print("With approved rewrite",search(question))
    cache = Memory()
    cache.remember("A","1","loan",0)
    for minute in (14,15):
        print(minute,cache.recall("A","1",minute))
