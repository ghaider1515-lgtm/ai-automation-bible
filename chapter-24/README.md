# Two local reporting projects

Use a CPU laptop, Python 3.14, a terminal and optionally a Markdown viewer. No dependencies or secrets. Run in chapter-24. Installation consists of extracting the complete companion. Keep outputs beside this README so relative links work. The commands print drafts. Save to a new local Markdown file for review. No scheduler or outbound delivery is enabled.

## P03 · Daily news digest

Intermediate, 20 minutes. Select one sentence per approved bulletin, preserve its source link and suppress identical extracts. The local feed uses one headline, a calendar date and one sentence per line. The example calendar belongs to one fictional desk. Configure FILES in digest.py with trusted file stems after checking bulletins. Never use user-supplied paths. This is an original synthetic feed.

```text
approved bulletins → day filter → sentence ranking → duplicate check → linked draft
```

```sh
# book-start feed
python digest.py 2026-04-08
python digest.py 2026-04-09
# book-end feed
```

Expect two links with 10 a.m. and Room 4, then an empty-day notice. If a link breaks, check the output directory and Markdown filenames. Check dates and the restricted punctuation rules for missing entries or input errors. Review the full bulletin for exceptions. Deploy as a local command on each reporting day with a staff review. No metered costs. Remove saved drafts to clean up. Improve it with corrections and time-zone handling. Try the duplicate test in solutions.md.

## P20 · Two research agents

Advanced, 30 minutes. See Figures 24.1–24.3. A manager partitions a predefined question, assigns reads and checks evidence before rendering links. cards.json contains original paraphrases of official specification pages accessed 2026-12-14. Its URLs and source numbers match the book. Card note numbers are local. The assignment and budget are synthetic.

```sh
# book-start research
python reporting.py compatibility
python reporting.py ownership
python reporting.py compatibility --budget 2
python reporting.py pricing
# book-end research
```

Expect 331 and 335, then 330 and 336. The last two commands intentionally exit with a hold. For a pin mismatch compare the notes with the trusted copy and recheck the primary documents. Only a reviewer should update PIN after approving changes. A hash is no substitute for a trusted distribution. Neither role is a security sandbox. Deploy on demand with a private read-only copy, no credentials and no publishing rights. No model or network charges. Remove saved reports when finished. A stronger version would separate worker identities and sign reviewed manifests. Try the budget challenge in solutions.md.

For both projects run `python -m unittest discover -s tests -p test_reporting.py -v` from the companion root. A dropped role or a word match that misses a qualification warrants manual review. Never treat an output link alone as evidence of truth.
