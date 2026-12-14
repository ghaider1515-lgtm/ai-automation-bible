"""Offline design check for three workflows. No Zapier credentials or calls."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def clean(value):
    return value.strip() if isinstance(value, str) else ''


def proposed_action(event):
    key = event.get('id')
    text = clean(event.get('text'))
    result = event.get('mock')
    if not isinstance(key, str) or not re.fullmatch('[MF]-[0-9]{2}', key):
        raise ValueError('Use a sample identifier')
    hold = {'id': key, 'target': 'manual review'}
    if not text or not isinstance(result, dict):
        return hold
    base = {'id': key, 'status': 'Pending'}
    if event.get('kind') == 'form' and key.startswith('F-'):
        summary = clean(result.get('summary'))
        topic = event.get('topic')
        if summary and topic in ('repair','billing','shipping','other'):
            return dict(base,target='Summaries',topic=topic,summary=summary)
    if event.get('kind') == 'mail' and key.startswith('M-'):
        if event.get('label') == 'Book-Triage':
            quote = clean(result.get('evidence'))
            queue = result.get('queue')
            if quote and quote in text and queue in ('repair','shipping','billing','review'):
                return dict(base,target='Triage',queue=queue,evidence=quote)
        if event.get('label') == 'Book-Draft':
            body = clean(result.get('draft'))
            if body:
                return dict(base,target='Drafts',subject='Review '+key,body=body)
    return hold


def preview(events):
    seen = set()
    for event in events:
        proposed = proposed_action(event)
        key = proposed['id']
        if key in seen:
            yield {'id': key, 'target': 'check existing record'}
        else:
            yield proposed
            seen.add(key)


if __name__ == '__main__':
    source = json.loads((ROOT/'events.json').read_text(encoding='utf-8'))
    print(json.dumps(list(preview(source)),indent=2))
