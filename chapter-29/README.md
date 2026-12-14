# Equivalent queue jobs on Google Cloud and Azure

Advanced, 45 minutes offline. Use a CPU laptop, Python 3.14, pip and chapter-28 alongside this folder. Run commands inside chapter-29. Windows users can use py -3.14 and activate .venv\\Scripts\\Activate.ps1. Figures 29.1–29.3 trace the paths. Use only the synthetic sample.

```sh
# book-start run
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python check29.py
python stage29.py google .google-job
python stage29.py azure .azure-job
# book-end run
```

The two standalone bundles use separate Python 3.14 Linux x86-64 dependency locks. The local test uses the combined lock on macOS ARM64. A fresh destination is required each time. Only the staged folders are intended for deployment. common29.py imports the pure classifier extracted into each bundle. The source tree is not a deployable application. check29.py builds temporary copies, runs a Flask request and invokes an Azure Queue entry point with mocked clients. Expect three passing tests. The SDK may note that HTTP authorization levels do not apply to queue functions. From the companion root run `python -m unittest discover -s tests -p test_cloud29.py -v`. No live account, storage operation, model service or bill.

## Optional controlled pilots

No provider deployment was executed. Obtain permission for an isolated billable project or resource group. Check identity, region, platform runtime, current pricing [445, 446], cold starts, retention and quotas before creating anything. Do not attach to a live business queue. Both paths use the same generated key and require one trusted producer to assign unique job and revision pairs. The worker never publishes messages.

**Google Cloud.** Use an empty private Cloud Storage bucket, a Pub/Sub topic and a restricted Cloud Run service account allowed to create and read objects in that bucket. Create an authenticated Cloud Run service from .google-job with the Python 3.14 build runtime and the staged Procfile entry point. Configure OUTPUT_BUCKET with the bucket name, set the runtime identity, limit maximum instances and verify the service denies anonymous requests. Source deployments can create build artifacts [430]. Following the authenticated push procedure [436], grant a separate push identity Cloud Run Invoker on that service, configure token issuance as documented and create a wrapped push subscription with the service URL as target and matching audience. Set a retry policy and a dead-letter topic with its required permissions. Publish sample.json as message data once. Leave wrapping enabled. The runtime decodes message.data and returns HTTP 204 after storage.

**Azure.** Use a dedicated private storage account with queue book-jobs and a private output container named drafts. Use a Linux Python 3.14 Function App on a compatible plan with a system-assigned managed identity and configured host storage. Configure Intake__queueServiceUri with the HTTPS queue service root, OUTPUT_ACCOUNT with just the storage account name and no conflicting Intake setting. Authorize the identity to read and process the input queue, write poison messages, and create and read block blobs in drafts. Configure host storage access separately [453]. From .azure-job use current Azure Functions Core Tools and `func azure functionapp publish` followed by the sandbox app name [452]. Check that the receive function is discovered. Insert sample.json as plain UTF-8 JSON in book-jobs. The host configuration requests no additional encoding [447]. Verify the actual extension bundle and identity settings in the trial.

In both cases inspect reviews/J001-2.json for delivery, review true, job J001, revision 2 and the same digest. Resend the identical payload and verify that the live object is unchanged. Never overwrite a conflict. Diagnose missing results with push permissions and logs on Google Cloud, or queue binding settings and Azure Monitor on Azure. A malformed message must be quarantined, with no private payload in logs. Configure the maximum attempts on each platform. Compare costs for compute, messages, storage, build artifacts, network and retained logs. There are no model token charges in this design.

**Cleanup.** Stop publishing. Drain or quarantine pending jobs and inspect failures. Remove the dedicated subscription and topic, service, unused identities and grants, build artifacts and disposable bucket on Google Cloud. On Azure check the contents of the dedicated resource group before removing only the authorized trial resources, including storage and telemetry. Check for retained data and continuing costs. Locally discard staging folders and deactivate the test environment. For improvements consider scoped tenant keys, signed producer records and bounded logging. Exercise in solutions.md.
