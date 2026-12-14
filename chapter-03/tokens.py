"""Tiny teaching calculations. No production tokenizer or trained weights."""
import math
from typing import Sequence


def segment(text: str, vocabulary: Sequence[str]) -> list:
    """Choose the longest matching prefix, or reject an uncovered character."""
    if any(not token for token in vocabulary):
        raise ValueError('Empty tokens cannot advance the cursor')
    pieces = []
    while text:
        matches = (t for t in vocabulary if text.startswith(t))
        best = max(matches, key=len, default=None)
        if best is None:
            raise ValueError('This teaching vocabulary cannot encode the input')
        pieces.append(best)
        text = text[len(best):]
    return pieces


def softmax(scores: Sequence[float], temperature: float = 1.0) -> list:
    if not scores or not all(math.isfinite(n) for n in scores):
        raise ValueError('Give at least one finite score')
    if not math.isfinite(temperature) or temperature <= 0:
        raise ValueError('Sampling temperature must be positive')
    peak = max(scores)
    values = [math.exp((s - peak) / temperature) for s in scores]
    total = math.fsum(values)
    return [v / total for v in values]


def attend(query: float, keys: list, values: list) -> tuple:
    """One query and one-dimensional keys, so the scale divisor is one."""
    if len(keys) != len(values) or not all(map(math.isfinite, values)):
        raise ValueError('Supply a finite value for each key')
    weights = softmax([query * key for key in keys])
    return weights, math.fsum(w * v for w, v in zip(weights, values))


def nucleus(probabilities: dict, cutoff: float) -> dict:
    if not 0 < cutoff <= 1 or not all(
            0 <= p <= 1 for p in probabilities.values()):
        raise ValueError('Check the cutoff and probabilities')
    if not math.isclose(math.fsum(probabilities.values()), 1):
        raise ValueError('Probabilities must add to one')
    kept = {}
    for token in sorted(probabilities, key=probabilities.get, reverse=True):
        kept[token] = probabilities[token]
        if math.fsum(kept.values()) >= cutoff:
            break
    total = math.fsum(kept.values())
    return {k: v / total for k, v in kept.items()}


def room(limit: int, reserve: int, *inputs: int) -> int:
    if any(type(x) is not int or x < 0 for x in (limit, reserve, *inputs)):
        raise ValueError('Counts must be whole, nonnegative numbers')
    return limit - reserve - sum(inputs)


if __name__ == '__main__':
    for vocab in [('recheck', ' fee'), ('re', 'check', ' fee')]:
        print('pieces', segment('recheck fee', vocab))
    w, result = attend(1, [0, math.log(7), math.log(2)], [0, 10, 5])
    print('attention', [round(x, 3) for x in w], 'mixture', round(result, 3))
    chances = {'review': 0.60, 'repair': 0.25, 'billing': 0.15}
    reduced = nucleus(chances, 0.8)
    print('top-p', {k: round(v, 3) for k, v in reduced.items()})
    logits = [math.log(p) for p in chances.values()]
    print('cooler', [round(x, 3) for x in softmax(logits, 0.5)])
    print('space left', room(2048, 512, 180, 412, 900))
