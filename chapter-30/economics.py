"""Fictional USD. Round only for display."""
from decimal import Decimal


def estimate(minutes, hourly, storage, network, completed):
    if type(completed) is not int or completed < 1:
        raise ValueError("need a completed result")
    duration, rate, disk, transfer = map(Decimal, (minutes,hourly,storage,network))
    if any(not n.is_finite() or n < 0 for n in (duration,rate,disk,transfer)):
        raise ValueError("check inputs")
    cost = rate*duration/60 + disk + transfer
    return cost, cost / completed


if __name__ == "__main__":
    print(estimate("90","1.20","0.12","0.08",800))
