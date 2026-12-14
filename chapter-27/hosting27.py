"""Fictional monthly cost and simultaneous batch model. All rates are assumptions."""
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

PLAN = json.loads(Path(__file__).with_name("profiles.json").read_text())


def usd(value):
    return str(value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


# book-start size
def workers(burst, seconds, deadline):
    for n in (burst, seconds, deadline):
        if type(n) is not int or n < 1:
            raise ValueError("use positive whole numbers")
    capacity = deadline // seconds
    if capacity == 0:
        raise ValueError("one job exceeds the deadline")
    return (burst + capacity - 1) // capacity
# book-end size


def estimate(row, plan=PLAN):
    jobs = row["jobs"]
    count = workers(row["burst"],row["seconds"],row["deadline"])
    if type(jobs) is not int or jobs < row["burst"]:
        raise ValueError("monthly jobs must include the batch")
    shared, unit, fixed = [Decimal(plan[k]) for k in ("shared_month","request","worker_month")]
    if any(not n.is_finite() or n<0 for n in (shared,unit,fixed)) or unit == 0:
        raise ValueError("check illustrative rates")
    return {"name":row["name"], "workers":count,
            "usage_usd":usd(shared+jobs*unit),
            "fixed_usd":usd(shared+count*fixed),
            "equal_at_jobs":format(count*fixed/unit,"f")}


if __name__ == "__main__":
    for row in PLAN["rows"]:
        print(estimate(row))
