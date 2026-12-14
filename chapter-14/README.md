# Change a routing provider

Intermediate, 40 minutes. Use a laptop, Python 3.14 standard library, an editor and Chapter 12 HTTP knowledge. No dependencies, GPU, keys or network needed for the simulations. Run from the companion root.

- `python3 chapter-14/switchboard.py --compare` replays four cases, with deliberate misses C and D. These are test data, never a model ranking.
- `python3 chapter-14/switchboard.py --case C --outage` holds the first attempt open for accounting and accepts status from the simulated backup.
- Change preferred and backup in routes.json to reverse the order. The model and revision are separate per provider. Restrict approved to the providers allowed for the fictional dataset. No live calls are needed.
- `python3 -m unittest discover -s tests -p test_switch.py -v` checks the two HTTP request formats with network calls patched out, malformed responses, error gates and receipt values. The defaults assume the original routes.json. Restore it before testing.

Follow Figures 14.1–14.3. Only the four synthetic cases are in scope. The application accepts status or review. Hold means the integration lacks a valid result. If a case goes on hold, inspect the last receipt. No receipts suggests an eligibility problem. Verify the model ID, version header, allowed data class and response contract. A timeout can follow a charged request. Never log raw headers or a sensitive body.

Deploy on demand in an isolated local process. Mock usage costs zero dollars. The optional --live-paid mode could charge for up to two hosted calls with a 512-token output setting each. Check both rate cards, project access, region, retention, credential scope, model support and explicit authorization before using it. Supply only approved keys through a private environment. The live network path has mock coverage only. To disable cross-provider fallback, set backup to null. This teaching configuration is not a production authorization service.

Close the terminal, clear credentials and discard scratch copies. For an extension, add a third adapter and prove that it cannot receive a request until explicitly approved. See solutions.md for risk-weighted scoring.
