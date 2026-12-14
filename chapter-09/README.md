# Four n8n exercises

Intermediate · 20 minutes per example plus setup. Use an existing approved n8n instance in a private space or the optional local Docker lab in Chapter 9. No account connection, credentials or model is embedded in a workflow. Each import is inactive. Leave it unpublished. No step sends mail, initiates payment, creates a public server or calls a billable service.

Open ../workflow-templates and read each JSON file, including the JavaScript inside jsCode. Use the editor’s Import from File option with one file at a time. Run from Start lab and inspect each node’s output. Compare with the sample and exception checks in check-workflows.js.

- 09-email uses a supplied classification and prepares one unsent question. A second item is held. Replace simulated labels with a model only after validating the data and testing the reviewer path.
- 09-documents extracts fixed-format references and totals. Expect pending, incomplete and duplicate. The batch assumes one supplier. Persistent deduplication and optical character recognition are outside this exercise.
- 09-support searches two approved excerpts by phrase. Expect a quote with P-1 and one missing-evidence outcome. The exercise demonstrates an evidence boundary. It does not run semantic search.
- 09-report removes an identical duplicate and counts two open cases and one closed case. The schedule is 17:00 Asia/Dubai if separately published. The manual trigger works without publishing.

From the companion root, run `node chapter-09/check-workflows.js` with Node 24 to execute the Code steps against a test double of the input interface. This executes embedded scripts. Run it only on trusted, reviewed files. A Python structural test is available through unittest discovery. Use `python3 chapter-09/build_workflows.py` in a fresh copy to regenerate all four JSON files. It replaces local edits to those named templates. All fixture data is synthetic. Review and import in a copy when adapting them.

The optional POSIX shell helper start-local.sh expects Docker Engine 28 or later and a verified release tag in N8N_TAG. Supply a tag from an approved image catalog. Run with `sh chapter-09/start-local.sh`. It binds to loopback and uses a persistent named volume. Check that port 5678 is unused and that the volume name is new for this exercise. Docker can download a sizable image. This setup is for private practice. It is not a production deployment. Inspect the running version and release notes. If nodes are unavailable, verify the deployment version and permissions before reimporting.

Stop the session with Control-C. The named volume survives. Remove it only if you own it, have checked its contents and no longer need the saved workflows or keys. Remove any publisher-created copies after testing. Hosted n8n and real model calls can incur costs. The fixture harness uses only local resources.
