# Office lab · daily review

Use the full extracted tree. All inputs are fictional. No provider calls, inbox access, booking or outbound message. CPU laptop, terminal, Python 3.14 and a local time-zone database. If ZoneInfo cannot find Asia/Dubai, install the tzdata distribution in your isolated environment or use a system with current IANA data.

## P04 · Meeting transcript to task candidates

Intermediate, 25 minutes after setup. Figure 33.2 follows the transcript. The supplied meeting.txt is the script. Run here with no extra packages:

```sh
python daily33.py
```

Compare expected.json. Expect a decision and a restriction, Sam as candidate owner of the label check, an unresolved Friday and zero calendar writes. A separate test appointment overlaps an existing interval. A negative instruction must never become a booking. The extractor recognizes only narrow English sentence forms and leaves the entire transcript visible for review.

For actual audio inference use the Chapter 17 Python environment with its verified speech snapshot. Read only a synthetic one-speaker clip under 20 seconds, mono 16-bit PCM WAV at 16 kHz. Prepare a private practice recording of meeting.txt using a permitted voice. The audio is not distributed. With your clip path substituted, run:

```sh
python daily33.py --wav practice.wav
```

Transcript errors alter downstream summaries. Verify names, negatives, tasks and dates against the audio. Do not use confidential recordings. Deploy locally on demand. Close the terminal and securely remove only authorized temporary practice recordings after comparison. Local compute and storage only. Extend with reviewed speaker boundaries and explicit due dates. See solutions.md.

## P05 · Spreadsheet assistant

Intermediate, 25 minutes. Figure 33.1 shows routing. In a copy of desk.xlsx open Inbox. Edit the blue route in D4 to review and confirm that the lookup asks for manual review. Change status in B4 to closed and confirm no reply is proposed. Use filters in the spreadsheet application to group the Index column. Copy only verified task rows to a personal list. Meeting and Schedule are independent practice sheets. The schedule uses one date, one busy interval and integer hours. No macros or connectors. The example AI labels come from Python. Editing text in a spreadsheet does not run Python.

To rebuild from cases.csv use a new virtual environment and a new destination file. Windows users can use py -3.14 and .venv\\Scripts\\Activate.ps1. Leave projects/inbox beside the chapters.

```sh
# book-start sheet
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python workbook.py review-copy.xlsx
python check_book.py
# book-end sheet
```

The generator deduplicates up to 100 input rows and rejects conflicts. Keep three rows for the supplied tests. Limit the controlled CSV to simple English subjects. Check the header and conflicting IDs if generation fails. Use trusted inputs only. Check the formula calculation mode before trusting cached display values. Discard temporary copies. Extend by adding another reviewed response in the library.

## P28 · Business dashboard

Beginner, 15 minutes. Figure 33.3 traces four raw rows to three cases. Read Today in desk.xlsx in a compatible local spreadsheet editor with recalculation enabled. Expect two open, one closed, one task candidate and one conflict. Close A1 and check that the counters move in opposite directions. Change Schedule B4 and C4 to 11 and 12. Conflicts should fall to zero. The sample is related to Chapter 9’s inactive 09-report.json. Both use the same status examples. There is no live connection. No external destination is necessary.

To automate daily report preparation, run workbook.py with a fresh dated output name after preparing an approved daily input. The example date is fixed in the source. Update the caption, meeting and schedule together before using a different date. Treat the output as a local review item. Keep labels and contact data private. Close the file and discard copies when done. No additional usage charges beyond existing spreadsheet software and local compute.

For all three run `python -m unittest discover -s tests -p test_daily33.py -v` from the companion root. The Python and formula paths propose work only. Confirm intent, owner, date, recipient and authority separately before entering a real system. Never route these samples into a live account.
