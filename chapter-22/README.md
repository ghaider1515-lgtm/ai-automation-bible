# P21 · A parts assistant with three approved tools

Intermediate, 35 minutes. A CPU laptop, terminal, Python 3.14, venv, pip, SQLite and the adjacent projects/inbox folder suffice. Use the complete extracted ZIP. The host runs an offline classifier. The MCP Python SDK starts a temporary server, asks for records and performs integer arithmetic. See Figures 22.1–22.3. Synthetic data only.

Start inside chapter-22. Create a fresh environment with the interpreter for Python 3.14. On Windows use `py -3.14 -m venv .venv` and replace the activation line with `.venv\\Scripts\\Activate.ps1` in PowerShell. If a required wheel is missing, resolve requirements.in in a disposable environment for your platform and rerun all checks before adopting a new lock.

```sh
# book-start demo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python desk_host.py battery 2
python desk_host.py screen 1 --subject "parcel tracking"
python check_sdk.py
# book-end demo
```

Expect 37.00 USD, a bench inspection warning and review only, then a manual route with zero calls. The SDK checks both prices, prompt, resource and rejected inputs. From the companion root run `python -m unittest discover -s tests -p test_bench.py -v` for four independent checks.

No environment secrets. The host approves two exact local price and rule pairs. Configure replacements in desk_host.py only after comparing with an independent approved catalog. Keep handbook.txt and bench.py in sync. A mismatched pair stops the run. Check the interpreter, process permissions and the pinned MCP major version for a failed connection. Keep standard output clear of server diagnostics. Timeout or an unexpected SDK exception means discard the draft and route manually. No automatic retry.

Deploy as a local CLI under a restricted OS account with a read-only project directory and private temporary storage. The SDK launches trusted code under that account. The example imposes no OS sandbox. Avoid shared directories. Never let a model supply the server executable. No API bill. Account for local compute and installation traffic. Temporary catalogs close after each read. Exit, deactivate and remove the dedicated environment when finished. Extend with a versioned catalog review and the quantity challenge in solutions.md.
