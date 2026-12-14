# P29 and P30 · Operate a durable local worker

Advanced to production topics. Use a private CPU laptop with Python 3.14, the Chapter 37 folder, projects/inbox and SQLite on local disk. The monitoring and failure drills use the standard library. Use the Chapter 37 virtual environment for the full service. Keep its private state local. Figure 38.1 maps processes. Figures 38.2 and 38.3 show recovery and alerts.

## P29 · Monitoring service (25 minutes)

Run `python crash38.py` here to create an overdue job, observe an alert, stop a dedicated test child and verify recovery. No real records are touched. With an initialized shop, run the following commands in separate terminals from chapter-37 after activating its environment. Leave the web process up. Stop the older Chapter 37 worker first. The first two commands run continuously.

```sh
# book-start operate
python ../chapter-38/ops38.py monitor
python ../chapter-38/ops38.py worker
python ../chapter-38/ops38.py check
# book-end operate
```

Each sample reports counts, age, attempts and alerts across both synthetic tenants. Keep this operator feed private. A one-shot check exits 0 when clear, 2 for an alert. A missing or inaccessible database is also a failure. Watch the sample timestamp separately. A silent monitor cannot report its own failure. There is no external pager. Change the test threshold and verify equality at the boundary.

## P30 · Recovery and release test (45 minutes)

Use the Chapter 37 web commands and the replacement worker above. From chapter-38 run `python verify38.py` in that environment. It checks the API, standard tests, a process crash and a temporary six-client load and snapshot drill. Expect 120 submissions, 121 attempts and restored true. Latency varies. If the database is busy, inspect the location and transactions before adding workers. The worker retries simulated timeouts three attempts in total. Invalid replies go to dead immediately. A delayed worker cannot commit an expired lease.

To back up from chapter-37, run `python ../chapter-38/ops38.py backup --out snapshot.sqlite`. Use a new restricted path. To rehearse a restore, stop processes, copy the verified snapshot to a different disposable directory under the practice database name and run check there using the script's absolute path. Inspect counters and outstanding work before allowing workers to run. Never overwrite a live database.

## Optional Compose rehearsal

Only the schema and build input paths have been checked in this edition. Use a private Docker engine with Compose and a trusted, clean copy of the extracted source. Review base image updates and pin a verified digest for an actual release. Building downloads the image and locked packages. No registry push, hosted resources or publication. From chapter-38:

```sh
docker compose config
docker compose up --build
```

The web port is bound to the host loopback address. Services share a named volume and one unprivileged account. Inspect .practice37.json privately inside the volume with a trusted local tool. Never paste the credentials into commands or logs. Use the Chapter 37 browser test. If setup cannot write, check local volume ownership against UID 10001. Inspect monitor logs locally. Stop with docker compose down. State persists. Discard only your identified practice volume after checking that no wanted work remains.

For CI run verify38.py on a fresh checkout after a locked installation. Require successful checks and a staging rehearsal before a controlled release. Roll back to a known compatible application image and preserve the database. Review database migrations separately. A production installation needs TLS, user identity, resource limits, monitored supervision, independent alert delivery, restore drills and a security review. This design targets one trusted host with synthetic data. There is no provider or hosting charge. Budget CPU, disk, monitoring retention, review and support time. Close processes and remove only private practice copies, credentials and snapshots. Extend with independent monitor heartbeats and a tenant-scoped queue age test.
