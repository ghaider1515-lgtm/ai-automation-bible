# Two shops · two local projects

## P26 · Catalog and review analysis

Intermediate, 20 minutes. Use a laptop and Python 3.14. Keep projects/inbox beside the chapter folders. Run `python shop37.py` from chapter-37. Inspect shops.json and compare expected.json. The same product key describes a tray at Birch and paper labels at Cedar. The trained word classifier routes comments. Stock less reservations gives six and one. Unknown types need review. Figure 37.2 shows the ownership boundary. Test negative availability and mixed feedback. Run offline on demand. No output file or account is needed.

## P27 · Subscription application

Advanced, 50 minutes. Use the same laptop, a modern browser, SQLite and two terminal windows. The tested service uses macOS, Python 3.14, Flask and Gunicorn. On Windows use a Linux environment for the Gunicorn path. Work in a private disposable copy, with no cloud sync or shared directory. Figures 37.1 and 37.3 show the service and reservation. All plans, shop keys and fees are synthetic. No payment integration.

From chapter-37, create a private virtual environment. A package index or prepopulated cache is needed once.

```sh
# book-start web
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python check_api.py
python server37.py init
gunicorn -w 2 -b 127.0.0.1:8037 'server37:create_app()'
# book-end web
```

In window two enter the same folder, activate the same environment and run `python server37.py worker`. Open http://127.0.0.1:8037 on that computer only. Read the generated .practice37.json privately with a local text editor. Copy the value for birch without quotes, open the shop and start a report. Close the shop before trying cedar. Expect 1/3 and 1/1 respectively. The next new Cedar report is refused. A retry of an existing ID reuses that job. Use only these disposable keys. Avoid screenshots, logs and sharing the directory. This is local HTTP without TLS. Never expose the port publicly. The two tokens grant full access to their own practice data. Closing a screen clears the UI and does not revoke a key.

From the companion root run `python -m unittest discover -s tests -p test_shop37.py`. Run check_api.py inside the virtual environment. If nothing finishes, check that both processes share a working directory. If a job is stuck running, keep it for the recovery lab in Chapter 38. If the port is busy, change the binding and browser address together. A repeated init intentionally fails. Start with a fresh directory for a new billing period.

Operating costs are local CPU, disk and supervision. The fixed fictional fees are USD 12 and 5 per month. After testing stop both processes, close the browser, clear the clipboard and discard the private practice copy including .practice37.json, practice37.sqlite and any journals. Do not package them. Extend with authenticated user sessions, revocation, per-cycle accounting and an outbox for approved exports. Exercise the last-unit test with more callers and add a plan suspension test for active jobs.
