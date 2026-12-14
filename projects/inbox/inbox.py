"""P01 and P02. Learn routing from word counts, then prepare unsent replies."""
import argparse
import csv
import json
import math
import re
from collections import Counter, defaultdict
from http.client import HTTPConnection, HTTPException
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESPONSES = {
    'billing': 'Thank you for flagging the billing question. Could you confirm the invoice reference without sharing card details?',
    'repair': 'Thanks for asking about a repair. Which device model and part should we check?',
    'shipping': 'Thanks for getting in touch about delivery. Could you share the order reference so we can check the tracking record?',
}


def words(message: str) -> list:
    if not isinstance(message, str) or not 1 <= len(message.strip()) <= 2000:
        raise ValueError('Supply a short message')
    return re.findall('[a-z]+', message.lower())


class Router:
    def __init__(self, rows):
        self.counts = defaultdict(Counter)
        self.docs = Counter()
        self.vocabulary = set()
        for row in rows:
            label, tokens = row['label'], words(row['message'])
            if label not in RESPONSES or not tokens:
                raise ValueError('Check training labels and examples')
            self.docs[label] += 1
            self.counts[label].update(tokens)
            self.vocabulary.update(tokens)
        if set(self.docs) != set(RESPONSES):
            raise ValueError('Include examples for every queue')

    def score(self, label: str, known: list) -> float:
        # Logarithms turn a product of many small factors into a sum.
        counts = self.counts[label]
        total = sum(counts.values()) + len(self.vocabulary)
        prior = self.docs[label] / sum(self.docs.values())
        return math.log(prior) + sum(
            math.log((counts[token] + 1) / total) for token in known
        )

    def route(self, message: str, config: dict) -> str:
        known = [w for w in words(message) if w in self.vocabulary]
        if len(set(known)) < config['min_known_words']:
            return 'review'
        # Two queues with category-specific evidence deserve a second look.
        owners = set()
        for token in set(known):
            labels = [k for k, counts in self.counts.items() if token in counts]
            if len(labels) == 1:
                owners.add(labels[0])
        if len(owners) > 1:
            return 'review'
        scores = sorted((self.score(k, known), k) for k in self.docs)
        best, label = scores[-1]
        if best - scores[-2][0] < math.log(config['min_odds']):
            return 'review'
        return label


def generate(model: str, label: str) -> str:
    # The model sees a vetted template, never the sender's message.
    payload = {
        'model': model,
        'stream': False,
        'prompt': 'Rephrase politely in two sentences. Keep the question. '
                  'Do not add commitments or details. Return JSON with one '
                  'string field named draft. Text: ' + RESPONSES[label],
        'format': {'type': 'object', 'properties': {'draft': {'type': 'string'}},
                   'required': ['draft'], 'additionalProperties': False},
    }
    connection = HTTPConnection('127.0.0.1', 11434, timeout=30)
    try:
        connection.request('POST', '/api/generate', json.dumps(payload),
                           {'Content-Type': 'application/json'})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError('Local generation failed')
        raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError('Response too large')
        envelope = json.loads(raw)
        if not isinstance(envelope, dict) or envelope.get('done') is not True:
            raise ValueError('Incomplete generation')
        result = json.loads(envelope['response'])
        if not isinstance(result, dict) or set(result) != {'draft'}:
            raise ValueError('Unexpected fields')
        draft = result['draft']
        if not isinstance(draft, str) or not 1 <= len(draft.strip()) <= 500:
            raise ValueError('Invalid draft')
        if not draft.isprintable():
            raise ValueError('Unexpected control character')
        return draft.strip()
    finally:
        connection.close()


def process(records: list, router: Router, config: dict, draft: bool) -> list:
    if not isinstance(records, list) or not 1 <= len(records) <= 100:
        raise ValueError('Use a batch of 1–100 records')
    if not isinstance(config, dict) or config.get('provider') not in ('template', 'ollama'):
        raise ValueError('Unknown provider')
    for key in ('min_known_words', 'min_odds'):
        if type(config.get(key)) is not int or not 2 <= config[key] <= 1000:
            raise ValueError(f'Check {key}')
    local = config['provider'] == 'ollama'
    if local and not re.fullmatch(r'[A-Za-z0-9_./:-]{1,120}', config.get('model', '')):
        raise ValueError('Configure a downloaded local model')
    seen = set()
    results = []
    for row in records:
        if not isinstance(row, dict) or set(row) != {'id', 'message'}:
            raise ValueError('Expected id and message')
        key = row['id']
        if not isinstance(key, str) or not re.fullmatch('[A-Z0-9-]{1,24}', key):
            raise ValueError('Invalid record identifier')
        if key in seen:
            raise ValueError('Duplicate record identifier')
        seen.add(key)
        label = router.route(row['message'], config)
        results.append({'id': key, 'queue': label, 'status': 'needs_review'})
    if draft:
        for result in results:
            label = result['queue']
            if label == 'review':
                continue
            try:
                result['draft'] = (generate(config['model'], label) if local
                                   else RESPONSES[label])
            except (OSError, HTTPException, ValueError, TypeError, KeyError):
                result['status'] = 'draft_failed_review'
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path,
                        default=HERE.parents[1] / 'datasets/inbox.json')
    parser.add_argument('--config', type=Path, default=HERE / 'config.json')
    parser.add_argument('--draft', action='store_true')
    args = parser.parse_args()
    try:
        with (HERE / 'training.csv').open(encoding='utf-8', newline='') as data:
            router = Router(csv.DictReader(data))
        output = process(json.loads(args.input.read_text(encoding='utf-8')),
                         router, json.loads(args.config.read_text(encoding='utf-8')),
                         args.draft)
    except (OSError, KeyError, ValueError, TypeError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
