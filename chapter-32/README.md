# P25 · Hybrid review desk

Advanced, 45 minutes. A CPU laptop with Python 3.14 and SQLite is sufficient. Extract the whole tree, keep projects/inbox alongside the chapters and run here. The simulation needs no downloads, credentials or network. Figures 32.1–32.3 trace a local decision, a minimized message and a reviewer.

```sh
# book-start cases
python hybrid32.py A --review
python hybrid32.py B --offline
python hybrid32.py B --review
python hybrid32.py C
python hybrid32.py D
# book-end cases
```

Type SAVE for A and decline B by pressing Enter. Expect track in results, a queued B then a discarded suggestion, C denied, D routed manually. Inspect the usage tuples in order of job, revision, route, state, input tokens, output tokens and estimated microdollars. Simulation costs no money. B records 220 microdollars for comparison only. .lab32/demo.db is local. To repeat, start from another empty private working directory using the path to the script. Never reset a paid ledger to bypass an unresolved charge.

Use cases.json to review synthetic inputs and settings.json to inspect the model and rate card. The cloud flag on a case is a teaching stand-in for server-side policy. The private field never belongs in a provider request. Held jobs require manual disposition. The simulation supports one trusted operator. The CLI never sends an external customer message.

From the companion root run `python -m unittest discover -s tests -p test_hybrid32.py -v`. From this directory use the Chapter 13 environment to run `python check32.py` with the actual SDK and mocked HTTP. The optional paid integration needs that environment and OPENAI_API_KEY. No .env file is loaded. Verify current terms, model limits, rate card and project budget before any separately authorized trial of `python hybrid32.py B --paid --review`. It uses .lab32/paid.db. The service can charge even if the program times out or a reviewer declines. The input allowance is a planning bound, not a provider-enforced charge limit.

Deploy only as a private local command with restricted access to cases, policies and SQLite files. No web server. A stale revision, a mismatched result, low budget or a previous attempt blocks automatic progress. Reconcile the provider record before deciding on further work. A paid timeout is never assumed free. Close the program and discard only disposable simulation data. Keep paid accounting records under your retention policy and clear the session key. For concurrent use add authenticated identities, persistent policy checks, expiry of pending items and signed approval records. Exercise in solutions.md.
