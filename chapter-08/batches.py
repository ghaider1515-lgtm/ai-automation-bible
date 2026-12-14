"""Reconcile three synthetic Make designs without contacting any service."""
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def plan(row):
    if not all(isinstance(row.get(k), str) and row[k].strip()
               for k in ('fact', 'audience', 'draft')):
        return 'needs facts'
    return 'editor review'


def qualify(batch, classify):
    groups = defaultdict(list)
    seen = set()
    requests = batch['requests']
    if not isinstance(requests, list) or len(requests) > 100:
        raise ValueError('Use a list of at most 100 entries')
    for item in requests:
        key = item.get('id')
        if (not isinstance(key,str) or not re.fullmatch(r'L-\d{2}',key)
                or key in seen):
            raise ValueError('Check unique request IDs before routing')
        seen.add(key)
    for item in requests:
        key = item['id']
        scope = item.get('scope')
        if item.get('permission') is not True:
            route = 'no processing'
        elif not isinstance(scope, str) or not scope.strip():
            route = 'review'
        else:
            try:
                label = classify(key, scope)
                route = label if label in ('listed','unlisted') else 'review'
            except TimeoutError:
                route = 'retry pending'
        groups[route].append(key)
    return dict(batch=batch['batch'], groups=dict(groups), count=len(seen))


def check_invoice(row):
    fields = row.get('fields')
    if not isinstance(fields,dict):
        return 'check extraction'
    ref = fields.get('reference')
    if (not isinstance(ref,str) or not re.fullmatch('FN-[0-9]{2}', ref)
            or ref not in row['text']):
        return 'check reference'
    amounts = []
    for key in ('subtotal','tax','total'):
        value = fields.get(key)
        if not isinstance(value,str) or not re.fullmatch(r'[0-9]{1,7}\.[0-9]{2}',value):
            return 'check extraction'
        if '$' + value not in row['text']:
            return 'check source'
        amounts.append(Decimal(value))
    subtotal, tax, total = amounts
    return 'approval pending' if subtotal + tax == total else 'check arithmetic'


if __name__ == '__main__':
    cases, answers = load('samples.json'), load('answers.json')
    report = {
        'content': {r['id']: plan(r) for r in cases['content']},
        'requests': qualify(load('leads.json'), lambda key, text: answers.get(key)),
        'invoices': {r['id']: check_invoice(r) for r in cases['invoices']}
    }
    print(json.dumps(report,indent=2))
