"""Compare synthetic alternatives only after enforcing requirements."""
import csv
from decimal import Decimal
from pathlib import Path


def assess(row, hourly='30', months=6):
    if type(months) is not int or months < 1:
        raise ValueError('Use a positive whole number of months')
    for gate in ('approved', 'owner', 'export_test'):
        if row.get(gate) != 'yes':
            return 'hold: ' + gate
    values = [Decimal(n) for n in (hourly,row['setup_hours'],row['monthly_hours'],row['monthly_fee'])]
    if any(not n.is_finite() or n < 0 for n in values):
        raise ValueError('Check rate, hours and fees')
    rate, setup, maintenance, fee = values
    return (setup + months * maintenance) * rate + months * fee


if __name__ == '__main__':
    with Path(__file__).with_name('choices.csv').open(newline='') as data:
        for record in csv.DictReader(data):
            print(record['candidate'],assess(record))
