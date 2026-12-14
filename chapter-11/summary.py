"""An independently testable extension to the printed exercise."""
from convert import convert
from pathlib import Path


def summarize(result):
    rows = result["accepted"]
    return {"records": len(rows) + len(result["issues"]),
            "units": sum(item["units"] for item in rows)}


if __name__ == "__main__":
    with Path(__file__).with_name("parts.csv").open(
            encoding="utf-8-sig", newline="") as source:
        print(summarize(convert(source)))
