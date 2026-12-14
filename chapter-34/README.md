# P10 and P11 · A staffed support and sales desk

Intermediate, 35 minutes for support and 25 minutes for sales. A laptop with Python 3.11+ and SQLite suffices. Keep Chapters 8 and 25 alongside this folder. The optional CPU version uses the Chapter 17 Python environment, verified similarity and sentiment folders and the hardware specified there. Tested on a 16 GiB laptop. See Figures 34.1–34.3 for routing, qualification and the local CRM.

Run from the extracted companion root. Use your active interpreter. No account, secret or package installation for the base path.

```bash
python chapter-34/desk34.py
python chapter-34/desk34.py --chat
python chapter-34/desk34.py --review
```

Compare cases.json and Chapter 8 leads.json with expected.json. Type Opened accessories? then /done in chat. In review, type L-01 to set the interest on fictional contact 701. Anything else leaves it blank. The embedded contacts table is the only CRM being changed. The HubSpot request is an inert preview that assumes a writable text property desk_interest. Do not connect it to a live account.

For AI retrieval and feedback run `python chapter-34/desk34.py --models` in the prepared Chapter 17 environment. Point BOOK_MODEL_DIR to the absolute model root in your shell. Add --chat to use semantic ranking interactively. Check badges against the hand-scored turns in Chapter 34. Our CPU run also returned one positive and two negative labels. A missing file means you should check the model directory and checksums. A broad question may reach triage even with the model loaded.

Run `python -m unittest discover -s tests -p test_desk34.py`. Use only synthetic text. Deploy as a local operator console with no scheduled jobs. Quit to discard the in-memory records. Remove redirected files and any shell transcripts. There are no per-call charges. Account for model storage, electricity and review time. Keep staff access and privacy checks separate from the classifier. Exercise each path by adding a withheld lead and two paraphrases. Extend the exercise with a signed revision record and a test of consent withdrawal.
