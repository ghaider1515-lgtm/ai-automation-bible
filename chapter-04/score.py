"""Compare complete, anonymized sets of proposed routes on a fixed case list."""
import csv
import math
from pathlib import Path
from statistics import median

LAB = Path(__file__).resolve().parent
LABELS = {'repair', 'billing', 'shipping', 'review'}


def read(name):
    with (LAB / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def baseline(message):
    """Route a short list of phrases. Mixed or unfamiliar cases go to review."""
    terms = {'repair': ('broken glass', 'cracked screen'),
             'billing': ('invoice',), 'shipping': ('waiting for the parcel',)}
    names = [k for k, phrases in terms.items()
             if any(t in message.lower() for t in phrases)]
    return names[0] if len(names) == 1 else 'review'


def summarize(cases, predictions, max_ms=1000, max_cents=10):
    truth = {c['id']: c for c in cases}
    if not truth or len(truth) != len(cases):
        raise ValueError('Case IDs must be distinct')
    for case in cases:
        if (not case['id'] or case['expected'] not in LABELS
                or case['critical'] not in ('yes', 'no')):
            raise ValueError('Bad case definition')
    observed = {}
    for row in predictions:
        key = row['id']
        if key not in truth or key in observed or row['route'] not in LABELS:
            raise ValueError('Unknown or duplicate ID, or unsupported label')
        if int(row['ms']) < 0 or int(row['cents']) < 0:
            raise ValueError('Use nonnegative whole milliseconds and cents')
        observed[key] = row
    if observed.keys() != truth.keys():
        raise ValueError('Keep one prediction per case, including failures')
    misses = [k for k in truth if truth[k]['expected'] != observed[k]['route']]
    serious = [k for k in misses if truth[k]['critical'] == 'yes']
    times = sorted(int(p['ms']) for p in predictions)
    spend = sum(int(p['cents']) for p in predictions)
    tail = times[math.ceil(len(times) * 0.95) - 1]
    reasons = []
    if serious:
        reasons.append('critical ' + ','.join(serious))
    if tail > max_ms:
        reasons.append('slow')
    if spend > max_cents:
        reasons.append('cost')
    return dict(correct=len(cases)-len(misses), total=len(cases),
                reviews=sum(p['route'] == 'review' for p in predictions),
                median_ms=median(times), p95_ms=tail, cents=spend,
                decision=' / '.join(reasons) or 'eligible')


if __name__ == '__main__':
    samples = read('cases.csv')
    rows = read('responses.csv')
    for name in sorted({row['candidate'] for row in rows}):
        batch = [r for r in rows if r['candidate'] == name]
        print(name, summarize(samples, batch))
