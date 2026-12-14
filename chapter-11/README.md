# Check a parts export

Beginner, 25–40 minutes. Use Python 3.14, an editor and a terminal on a laptop. There are no third-party dependencies, network calls or usage charges. See setup.md. Run from the unpacked companion folder in a user-owned directory.

Use only a small trusted local CSV. The optional PARTS_FILE environment variable selects a different input. No environment file is loaded automatically. One ticket can supply only one line. The first valid occurrence wins. Read, normalize, separate exceptions, then print JSON. See Figures 11.1–11.3. Run locally on demand. Do not schedule automatic fulfillment.

Compare output with expected.json, then run `python3 -m unittest discover -s tests -p test_parts.py -v`. Read issues even when the program exits successfully. Status 1 with ValueError means check the exact header or encoding. Error from csv means inspect quoting. FileNotFoundError means check the path relative to the current working directory. A Unicode escape in the output is normal.

Do not put private requests into a shared terminal log. Limit file sizes before accepting uploads. Remove any scratch copies, clear PARTS_FILE and dispose of the dedicated environment after use. Extend the identity rule if a ticket may include multiple parts. Try the reconciliation exercise in solutions.md.
