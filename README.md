# The AI Automation Bible · First edition companion

Exercises for **The AI Automation Bible** by **Syed Ali Haider**. This repository contains the supporting projects, synthetic data, tests and worked answers for all 40 chapters.

## Start in five minutes

1. Choose **Code → Download ZIP** and extract the whole folder. You can also clone this repository.
2. Open [the first exercise](chapter-01/README.md) and sort the [six messages](chapter-01/triage.csv) on paper.
3. Compare your decisions with the [worked answers](chapter-01/solutions.md). Try the local [receiving desk](chapter-06/desk.html) in your browser after extraction.

## Working environment

Use the extracted folder as your working directory. Relative paths connect some exercises to earlier files. Start with fictional material. Use a separate Python 3.14 environment for each group of dependencies and Node 24 for JavaScript. The listed practice commands do not send messages or make billable requests. Downloads and live modes are separate steps. Work from this folder unless a chapter README says otherwise.

## Reader map

|Chapters|Start here|What to expect|
|---|---|---|
|1–5|Chapter exercises, cost-calculator and chapter-05/templates.csv|Manual work, token examples, scoring and prompts|
|6–10|chapter-06/desk.html and chapter READMEs|Offline practice, platform simulations and inactive n8n templates|
|11–12|chapter-11/setup.md and chapter-12/README.md|Python setup, file conversion and a local HTTP exchange|
|13–14|chapter-13/README.md and chapter-14/README.md|Mocked providers, voice preview and routing checks|
|15|chapter-15/README.md|Browser and TypeScript desk with local classification|
|16–17|chapter-16/snapshot.json and chapter-17/README.md|Review public model metadata before choosing any download|
|18–20|Chapter READMEs and chapter-20/sample.json|Local documents, hosted request fixtures, offline assistant and CPU timings|
|21–22|chapter-21/agent.py and chapter-22/README.md|Bounded actions and an MCP server with three tools|
|23–24|chapter-23/README.md and chapter-24/README.md|Persistent workflow recovery and two reporting projects|
|25–26|chapter-25/README.md and chapter-26/README.md|Private PDF questions, company chat and CPU tuning|
|27–30|Chapter READMEs and deployment templates|Infrastructure comparisons, mock cloud services and a local inference endpoint|
|31–32|Mobile and hybrid READMEs|Flutter client, offline queue and a guarded remote request|
|33–35|chapter-33/desk.xlsx and chapter READMEs|Meeting notes, a spreadsheet, a support desk and a synthetic invoice|
|36–38|Private editorial proof and two local shops|Language checks, SaaS browser, operator monitor and a worker-loss drill|
|39–40|Policy tests and business40.py|Human decisions, retention, acquisition costs and the buyer’s return|

See the README or setup guide in each folder. Worked answers are in each chapter's solutions.md. Some projects span several chapters. Use the project index in the book for the complete map. The command cards in reference/ are for individual use in their stated environments.

The project ZIP excludes model files, audio, tokens, private caches and install directories. Real CPU runs are reproducible with the pinned Chapter 17 models. The seven-size worksheet and timing trace can also be used without model downloads.

## Quick checks

- Open `chapter-06/desk.html` after extracting the ZIP to try an interactive receiving desk.
- `python3 chapter-02/compare.py` compares actual and expected routes.
- `python3 chapter-03/tokens.py` calculates attention weights and context budgets.
- `python3 chapter-04/score.py` compares anonymized fictional results.
- `python3 chapter-05/prompts.py 11` prints the approved-price contract.
- `python3 projects/inbox/inbox.py` trains a classifier and routes six records.
- `python3 projects/inbox/inbox.py --draft` prepares unsent replies for review.
- `python3 cost-calculator/estimate.py` compares fictional monthly cost scenarios.
- `python3 -m unittest discover -s tests -v` runs regression tests.

Read the README beside each tool for configuration, limitations and exercises. No live model, customer mailbox, API credentials or paid service is required. See [notices](NOTICES.md) and [license information](LICENSE) before reuse. Keep local keys, downloaded weights and generated data out of commits.
