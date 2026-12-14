# A paged inventory API and signed inbox

Intermediate, 40 minutes. Prerequisites are Chapter 11, Python 3.14 with SQLite, a terminal and permission to bind temporary loopback ports. Any development laptop suffices. Use a trusted single-user machine. Standard library only. No external services or billable requests.

From the extracted companion root run `python3 chapter-12/dispatch.py`. The script generates temporary credentials, binds only to 127.0.0.1 on a system-assigned port and starts a toy parts service. A client follows cursors and the synthetic sender delivers one event three times. The same process plays each role. Figures 12.1–12.3 describe the messages. Each run deletes its temporary database when the context closes. A restart inside the same temporary folder retains events.

Expected transcript

```text
Tickets ['007', '009', '011']
GET attempts 3
200 queued
200 duplicate
403 unverified
Inbox [('evt-42', '007')]
```

Run `python3 -m unittest discover -s tests -p test_dispatch.py -v` for six offline tests and `python3 chapter-12/check_http.py` for four socket tests. If binding is blocked, use the offline checks. Never switch to a public host to solve a permissions issue. If SQLite is missing, use a Python build that includes sqlite3. A stale delivery is deliberate. The first retry sleeps for at least a second. No secrets need configuration. This teaching server accepts a narrow, invented protocol and explicitly handles only bounded JSON responses with an integer backoff of at most two seconds.

Deployment is local and on demand. Do not tunnel or expose this server. Production changes would include a hardened TLS endpoint, provider-specific signature verification, durable tenant-scoped storage, an overall deadline, key rotation, monitoring and an independently idempotent worker. See solutions.md for the two-ticket exercise.
