# Choosing an office workflow

Beginner · 20 minutes. Use synthetic data throughout. Open sample.csv in a text editor or spreadsheet. For the optional Sheets lab, use a new, approved workbook, import the CSV into A1:D6 and paste Code.gs into its bound Apps Script editor. Save and enter `=BENCHROUTE(A2:D6)` in E2. Keep E3:E6 empty. The expected sequence is Repair, Shift lead, Hold locally, Check service, Repair. The function is pure and makes no network calls. Do not attach an installable trigger. Remove the test workbook when finished.

Open choices.csv and change the example assumptions in a copy. In a terminal at the companion root, run `python3 chapter-10/choose.py` for the original six-month scenario. The two eligible alternatives cost $600 and $690. Set an export test to no and the corresponding row must be held. The other two alternatives fail approval and maintenance ownership. These are invented quotes. Include model charges and other variable expenses in a separate estimate before making a decision.

The tests exercise the pure Apps Script logic in Node.js, including duplicate and malformed input. They do not use Google Sheets or Microsoft 365. Check actual syntax, spill range, account access, approval behavior and quotas on approved test tenants before deploying.
