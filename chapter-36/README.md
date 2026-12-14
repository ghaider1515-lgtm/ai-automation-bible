# Editorial desk · three exercises and two media paths

Use Python 3.14 on a laptop in the full companion tree. Run from chapter-36. The base paths need no extra packages. The optional CPU paths use Chapter 17's prepared environment with verified summary and speech folders. Set BOOK_MODEL_DIR in your shell. Tested on a 16 GiB laptop. Use a fresh output directory each time. There is no background scheduler, account or publication path.

```sh
# book-start proof
python studio36.py
python studio36.py --models --out model-proof
# book-end proof
```

- P12, intermediate, 30 minutes. Read brief36.json and the first calendar item in private-proof/review.json. Compare expected.json. The title and article use a template. The second command adds an independently generated summary and language candidates. Check all claims. Our model invented care advice. Try changing the generation prompt and compare manually. See Figures 36.1 and 36.2.
- P13, beginner, 15 minutes. Compare the social card with the article and catalog cards. Their February 8, 10 and 12 dates are proposed editorial slots. Print a calendar with a named reviewer and move the middle slot. To extend the planner, supply a list of excluded dates and test collisions. See Figure 36.1.
- P14, intermediate, 25 minutes. Align the three English lines with the two language tracks in both proofs. Expect no automated flags on the reference exercise text. Model errors on our run included repetition, missing glossary terms and a number rendered as a word. A bilingual editor must review every result. Run the change test to invalidate a prior translation. See Figure 36.3.
- P15 extension, 15 minutes. Inspect tray.svg for exactly four compartments and a concept label. This is a generated diagram. To exercise the AI transport separately, use the Chapter 18 environment and run python cloud.py image from chapter-18 in an empty practice copy. Expect a test swatch. No live call is required. Check that its brief lacks the compartment count. Keep it out of the catalog.
- Audio extension, 20 minutes. With a permitted synthetic reading of Chapter 33 meeting.txt, mono 16-bit PCM WAV at 16 kHz under 20 seconds, run `python studio36.py --wav practice.wav --authorized-practice --out notes` in the prepared environment. Expect the internal decision and restriction only. A changed transcript stops the run. Listen for lost negatives and compare punctuation before retrying. The flag is a user assertion and cannot verify rights.

From the companion root run `python -m unittest discover -s tests -p test_studio36.py`. If a changed input triggers a hold, restore the packaged version. A pinned digest prevents an edited fixture from silently reusing the original review plan. FileExistsError means you should select another folder. Deploy as a private manual command only. Local time, electricity, storage and editing are the costs. No paid service is used. Keep clips, source permissions and drafts private. Remove your own output directories and synthetic recordings after review.
