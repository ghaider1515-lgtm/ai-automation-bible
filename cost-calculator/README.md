# Monthly operating cost lab

Beginner · 15 minutes · Python standard library and a spreadsheet or text editor. Run from this directory with Python 3. On Windows substitute `py -3` for `python3`.

1. Run `python3 estimate.py`. Compare the output with expected.csv.
2. Copy rates.csv to a file called experiment.csv. In the copy, edit only the value column. Use decimals with a period, no currency symbols. Run `python3 estimate.py experiment.csv`.
3. Change the average output length from 200 to 400 tokens. At 100 runs a day the API column should rise by $2.40 over a 30-day month. Hybrid should rise by $0.48.

All prices are invented for arithmetic practice. The daily count includes retries. Calculate paid input, output and embedding tokens separately at their respective rates per million. Add images and audio. At 100 runs per day this is 3,000 × ($0.0008 + $0.0008 + $0.00001 + $0.0004 + $0.0006) = $7.83. Add $21 of shared database, compute, storage, transfer and monitoring expenses.

The dedicated GPU replaces the API bill with rented hours. Desktop replaces it with straight-line depreciation to zero, electricity and maintenance. Hybrid adds a fraction of the API bill to that desktop. No-code adds the subscription and excess actions to the API scenario. For mixed workloads, enter average usage per run including zeroes. To estimate a standalone local system, zero any shared services it does not use.

Fixed capacity stays constant across rows. These are accounting scenarios. The tool cannot tell whether one machine can meet a given volume. Measure throughput, recalculate hours and include extra machines, backups, tax, staff and downtime separately. Invalid columns, negative rates and shares above one produce an error. This tool reads local files and prints CSV. Delete the experiment file when finished.
