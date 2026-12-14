# Resume two private jobs

Intermediate, 40 minutes. Use the extracted tree, including projects/inbox. A CPU laptop with Python 3.14, venv, SQLite and pip suffices. Dependencies download during setup. Work in chapter-23. On Windows use py -3.14 in place of python3 and activate with .venv\\Scripts\\Activate.ps1 in PowerShell. See Figures 23.1–23.3.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python check_graph.py
```

Run a synthetic support thread with a trained classifier and a scripted LangChain model. Check the wording before approving. For rejection replace approve with reject.

```sh
# book-start support
python recovery.py S1 start
python recovery.py S1 approve
python recovery.py S2 start
# book-end support
```

Expect a proposed local save, then a saved draft, then manual review for billing. The document agent reads a repair slip and decides whether to use a secondary ledger.

```sh
# book-start documents
python recovery.py D1 start
python recovery.py D2 fail
python recovery.py D2 retry
python recovery.py D3 start
# book-end documents
```

The second command intentionally exits with status 1 after the write. Continue with retry. Expect 2300 and 2900 cents on the two completed records and a hold on conflicting data. Run commands one at a time. Use the same working directory. No concurrent workers. An operation mismatch means the saved thread is at another step. Do not approve twice. check_graph.py uses fresh directories on each run and verifies rows after separate process launches. From the companion root also run `python -m unittest discover -s tests -p test_recovery.py -v`.

Deploy only in a private folder with a trusted local user. The script disables LangSmith tracing and uses no providers or keys. Read inputs in records.py. No metered calls. Allow space for .lab23/steps.db (workflow state) and queue.db (results). Keep checkpoint files private, including temporary SQLite side files. Never load checkpoints from untrusted sources. After all processes exit, discard the dedicated .lab23 folder in this practice directory to reset both stores. Deactivate and remove the isolated environment when done. Real deployments need identity checks, access logs, concurrency control and retention limits. See solutions.md for a bounded fallback exercise.
