# Before downloading weights

Beginner, 25 minutes. Use Python 3.14 and any text editor. Run `python3 chapter-16/inventory.py` from the extracted companion. It lists six public records from snapshot.json using no network, authentication or accelerator. It never downloads weights. The snapshot was captured at the UTC timestamps in each record, December 14, 2026 in Dubai. It preserves selected root filenames only. A missing entry says nothing about other files in a repository.

Use `python3 -m unittest discover -s tests -p test_hub.py -v` for local checks. Change a copied record's revision and gate in a scratch test and check the changed fields. A matching list of fields is a comparison, never permission to run or redistribute anything.

Optional refresh with `python3 chapter-16/inventory.py --refresh` reads six public metadata endpoints. This discloses network metadata and the queried names to the Hub. It does not log in, accept license terms, call an inference service or update the snapshot. No API fees assumed. Network access is required. If an HTTP error occurs, inspect the public card, endpoint and availability. For throttling, defer. Never weaken certificate verification or grant write access to fix a metadata query. A changed revision warrants reviewing a diff before approval.

Run as a local command. No deployment needed. Discard scratch files after use. Add a documented acceptance case to the worksheet for a seventh model. See solutions.md.
