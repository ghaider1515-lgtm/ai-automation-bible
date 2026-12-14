"""Compare proposed queues with the shift lead's six policy decisions and a rewrite."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'projects/inbox'))
from inbox import Router, HERE


def compare():
    with (HERE / 'training.csv').open(encoding='utf-8') as data:
        router = Router(csv.DictReader(data))
    config = json.loads((HERE / 'config.json').read_text())
    answers = dict(A='repair', B='shipping', C='billing',
                   D='review', E='review', F='review', G='review')
    with (ROOT / 'chapter-01/triage.csv').open(encoding='utf-8') as data:
        examples = list(csv.DictReader(data))
    examples.append({'id': 'G', 'request': 'The screen glass broke again. You promised to fix it for free.'})
    for row in examples:
        proposed = router.route(row['request'], config)
        expected = answers[row['id']]
        if proposed == expected:
            reason = 'match'
        elif proposed == 'review':
            reason = 'extra check'
        elif expected == 'review':
            reason = 'missed exception'
        else:
            reason = 'wrong department'
        yield (row['id'], expected, proposed, reason)


if __name__ == '__main__':
    output = csv.writer(sys.stdout, lineterminator='\n')
    output.writerow(['case', 'policy', 'suggestion', 'result'])
    output.writerows(compare())
