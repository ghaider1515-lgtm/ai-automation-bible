"""Monthly scenario comparison using nonnegative decimal prices in USD."""
import argparse
import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

D = Decimal
FIELDS = (
    'days input_tokens output_tokens input_per_million output_per_million '
    'image_count per_image audio_minutes per_minute embedding_tokens '
    'embedding_per_million database compute storage_gb per_gb_month '
    'transfer_gb per_gb monitoring gpu_hours per_gpu_hour purchase '
    'life_months watts local_hours per_kwh maintenance cloud_share '
    'subscription included_actions actions_per_run per_extra_action'
).split()
VOLUMES = (100, 1000, 10000, 100000)


def read_rates(path: Path) -> dict:
    values = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ['parameter', 'value', 'unit']:
            raise ValueError('Use the three original column headings')
        for row in reader:
            key = row['parameter']
            if key not in FIELDS or key in values or None in row or not row['unit']:
                raise ValueError(f'Unexpected or duplicate parameter on line {reader.line_num}')
            try:
                value = D(row['value'])
            except (ArithmeticError, TypeError) as exc:
                raise ValueError(f'Invalid number for {key}') from exc
            if not value.is_finite() or not 0 <= value <= 10**12:
                raise ValueError(f'Out of range: {key}')
            values[key] = value
    if set(FIELDS) != set(values):
        raise ValueError('Missing: ' + ', '.join(sorted(set(FIELDS) - set(values))))
    days = values['days']
    if not 1 <= days <= 31 or days != int(days) or not values['life_months']:
        raise ValueError('Use 1–31 whole days and a positive hardware lifetime')
    if values['cloud_share'] > 1 or values['life_months'] < 1:
        raise ValueError('Check cloud fraction and hardware lifetime')
    if values['local_hours'] > 24 * days:
        raise ValueError('Local hours exceed available hours')
    return values


def estimate(r: dict, daily: int) -> dict:
    if type(daily) is not int or daily < 1:
        raise ValueError('Use a positive integer for daily executions')
    runs = daily * r['days']
    tokens = sum(r[k + '_tokens'] * r[k + '_per_million']
                 for k in ('input', 'output', 'embedding'))
    api = runs * (tokens / 1_000_000 + r['image_count'] * r['per_image']
                  + r['audio_minutes'] * r['per_minute'])
    shared = (r['database'] + r['compute'] + r['monitoring']
              + r['storage_gb'] * r['per_gb_month']
              + r['transfer_gb'] * r['per_gb'])
    desktop = (r['purchase'] / r['life_months'] + r['maintenance']
               + r['watts'] * r['local_hours'] / 1000 * r['per_kwh'])
    overage = max(0, runs * r['actions_per_run'] - r['included_actions'])
    return {
        'api': shared + api,
        'dedicated_gpu': shared + r['gpu_hours'] * r['per_gpu_hour'],
        'desktop': shared + desktop,
        'hybrid': shared + desktop + api * r['cloud_share'],
        'no_code_plus_api': shared + api + r['subscription']
                            + overage * r['per_extra_action'],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rates', nargs='?', type=Path,
                        default=Path(__file__).with_name('rates.csv'))
    args = parser.parse_args()
    try:
        rates = read_rates(args.rates)
        writer = csv.writer(sys.stdout, lineterminator='\n')
        writer.writerow(['daily', *estimate(rates, 1)])
        for daily in VOLUMES:
            totals = estimate(rates, daily).values()
            writer.writerow([daily, *(v.quantize(D('0.01'), rounding=ROUND_HALF_UP)
                                      for v in totals)])
    except (ValueError, OSError, ArithmeticError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
