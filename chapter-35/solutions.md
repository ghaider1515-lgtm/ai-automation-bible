# Chapter 35 · Answers

1. A PDF may contain an image only. OCR sees pixels, whereas extraction can read stored glyph data. Compare both results with the visible original.
2. A one-cent overstatement fails even if all values parse. 72.50 + 5.00 + 3.25 equals 80.75.
3. Identical fields under the same key mean duplicate. A different amount under that key requires investigation. Re-encoding changes bytes without necessarily changing the bill.
4. A stale decision matched zero pending rows with that payload. Reopen the current record and check the history.
5. A mixed receipt might need separate amounts for two categories. Neither an embedding nor a shared word allocates the money.

Challenge. Work in test_invoice35.py on a copy. With delivery 6.00 and total 81.75, ingest returns conflict after the original. Selecting a new invoice number instead creates a second pending record. In receipts.json a description of “courier and paper” reaches review. A second Service ends line returns no candidate, which is a cue to inspect the agreement.
