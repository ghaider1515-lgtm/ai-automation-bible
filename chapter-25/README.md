# Two evidence desks

Use a CPU laptop, Python 3.14 and the complete companion tree. Run commands from chapter-25. Both applications are local CLIs with a ten-turn interactive mode when the question is omitted. Neither retains conversation state. Figures 25.1–25.4 show the windows, vector geometry, rank fusion and evidence flow.

## P08 · Private PDF questions

Intermediate, 25 minutes. Extract a three-page text guide, search sentence windows, and cite page and sentence. No model required. On Windows use py -3.14 and activate with .venv\\Scripts\\Activate.ps1 instead of the first two lines.

```sh
# book-start guide
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python ask.py pdf "Where do reusable shipping boxes belong?"
python ask.py pdf "Where is the cafeteria?"
# book-end guide
```

Expect shelf four on page 2, sentence 1 and then a hold. Check the guide.pdf hash, pypdf version and text layer after a failure. The example only accepts the shipped synthetic PDF. Review document handling, isolation, parsing and retention before adding a separate ingestion process. Never route a private PDF through the cloud example. Deploy as a private command on a trusted machine, preferably offline. No API costs. Leave prompts out of shell history by using the interactive mode. Exercise and improvement in solutions.md.

## P09 · Company knowledge chatbot

Advanced, 45 minutes plus optional model setup. Only current desk records in policies.json are eligible. The default search needs only Python. No paid model or network connection.

```sh
python ask.py desk "When are loan devices due?"
python ask.py desk "How much does the reserve fund contain?"
python ask.py desk
```

Expect Friday from loan-v1 and a hold on the restricted record. Use a blank line to leave chat. For a local neural run use the Chapter 17 environment with the approved similarity and summary snapshots installed per that README. The CPU validation used 16 GiB shared memory. Install this directory’s requirements.txt in that environment as well. Keep the default snapshot directory or set BOOK_MODEL_DIR to the verified cache. No network needed after installation.

```sh
# book-start neural
python ask.py desk "When are loan devices due?" --neural
python check_local.py
# book-end neural
```

The check exercises both projects. Review each result. The FLAN-T5 model proposes a short span. An exact ending is required. If it varies, the assistant abstains. A Transformers warning about unequal tied weights appeared on the tested snapshot. The library kept those weights separate. Never weaken verification just to get a response. For a missing file, verify the cache path with prepare.py in chapter-17.

## Hosted inference for P09

Use the separate Chapter 13 SDK environment and models.json. The SDK runs embeddings and generation through a mock transport by default. Keep private content out. The optional live path incurs embedding and generation charges and sends the approved question and eligible synthetic chunks to the provider. Review pricing and data controls first. Set OPENAI_API_KEY in the environment only for an explicitly authorized test. The .env.example file is documentation.

```sh
python cloud25.py returns
python check_cloud.py
```

Expect a fourteen-day rule and three passing mock tests. To deploy for an authorized synthetic test, run this command from a trusted workstation with the approved configuration.

```sh
python cloud25.py returns --live
```

No live test was performed. A provider error or wrong model means stop and check the account, allowed model and SDK version. Do not blindly retry a billed call. This tiny implementation sends each eligible window on each embedding run. Estimate cost as embedding tokens times their rate plus response input and output tokens times their respective rates. Before scaling, precompute authorized document vectors, store revision and encoder IDs, enforce per-user access server-side, and evaluate a held-out set.

## Tests and cleanup

From the companion root run `python -m unittest discover -s tests -p test_library25.py -v`. Both projects keep vectors in memory. Close the processes, clear any session key, discard private test outputs and deactivate the environment. Delete isolated environments only when finished with them. The local model cache is shared with Chapter 17. Follow its cleanup notes. See solutions.md for both exercises.
