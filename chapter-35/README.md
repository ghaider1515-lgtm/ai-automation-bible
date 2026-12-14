# Business documents · two local labs

## P06 · Hold a synthetic invoice for a person

Intermediate, 45 minutes. Use a CPU laptop with Python 3.14, SQLite and pip. Work here on a new local copy with no existing practice35.sqlite or review35.csv. Use only the supplied PDF. The program writes those files in the working directory and replaces its CSV at each export. Figures 35.1–35.3 trace the upload, field checks and approval.

```sh
# book-start lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python upload35.py
python invoice35.py --review
# book-end lab
```

Windows users can create the environment with py -3.14 and activate with .venv\Scripts\Activate.ps1. The first installation needs a package source. The program has no account or service fee. The uploader uses two single-request loopback servers with temporary ports. Expect 200 pending then 400 blocked. A restricted host may prevent binding. Skip upload35.py there and run invoice35.py directly for local file intake. A repeat is a duplicate. Compare the display to invoice.pdf. Enter accepted to store a reviewed record, rejected to decline it or hold to leave pending. A decided row reports stale on a second decision. After acceptance review35.csv should contain Birch,BX-784,USD,80.75,accepted. Open as text columns in your spreadsheet program.

For actual image recognition on a Mac with the Swift toolchain and Vision, run `python invoice35.py --ocr` from this folder. The Swift file renders the synthetic page before recognition. A missing toolchain, blocked Vision service or different recognition result should stop this run. Inspect the PDF directly. Avoid substituting other documents. The set of accepted bytes contains exactly one file. Contract extraction prints the third line of contract.txt with a candidate date.

## P07 · Assign a receipt queue

Intermediate, 20 minutes. On the same laptop run `python receipts35.py` for the reference keyword method with receipts.json. Optionally activate the Chapter 17 environment and set BOOK_MODEL_DIR to your verified absolute model root. Run `python receipts35.py --model` for a second opinion using MiniLM on CPU. Expect office, shipping, review, review. If models are absent, check the Chapter 17 preparation steps. The classifier saves no data. Figure 35.1 also applies to receipts at the field stage. The receipt path is description → single topic → optional agreement check → proposed queue.

From the companion root run `python -m unittest discover -s tests -p test_invoice35.py`. Add a mismatched tax and a mixed receipt. Test how the result changes if the text names a second topic. Deploy on demand in a disposable single-user folder. There is no authenticated review, tax advice, payment or ledger transfer. Local compute and reviewer time are the operating costs. Close applications then discard your own practice database, report and virtual environment. Keep source files intact. Further work could add a versioned vendor directory, authenticated reviewer log and line-level splitting with amount reconciliation.
