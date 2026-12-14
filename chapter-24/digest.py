"""Extract a concise linked digest from a small, approved fictional feed."""
import argparse
from datetime import date
from pathlib import Path
import re
from collections import Counter
import math

HERE = Path(__file__).resolve().parent
FILES = ("pickup","training","old")


def words(text):
    return set(re.findall("[a-z]{3,}",text.lower())) - {"the","for","and","its"}


def rank(title: str, lines: list[str]) -> str:
    # Prefer headline words and distinctive terms in short sentences.
    counts = Counter(t for line in lines for t in words(line))

    def score(line):
        terms = words(line)
        weight = sum(1 / counts[t] for t in sorted(terms))
        return (4*len(terms & words(title)) + weight) / math.sqrt(1 + len(terms))

    return max(lines, key=score)


def digest(day: str) -> str:
    target = date.fromisoformat(day)
    seen = set()
    output = [f"# Fictional desk news for {target} · review draft"]
    for name in FILES:
        location = f"bulletins/{name}.md"
        path = HERE / location
        if path.is_symlink() or path.stat().st_size > 4096:
            raise ValueError("check feed")
        title, published, *lines = path.read_text(encoding="utf-8").splitlines()
        if date.fromisoformat(published) != target:
            continue
        if not title.startswith("# ") or not lines or not all(
            re.fullmatch(r"[a-zA-Z0-9 .,]+", row) and row.strip()
            for row in [title[2:], *lines]
        ):
            raise ValueError("check bulletin format")
        excerpt = rank(title, lines)
        key = " ".join(excerpt.lower().split())
        if key not in seen:
            seen.add(key)
            output.append(f"- {excerpt} [{title[2:]}]({location})")
    if not seen:
        output.append("No approved items on this date.")
    return "\n\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("day")
    print(digest(parser.parse_args().day))
