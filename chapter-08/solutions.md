# Chapter 8 · Worked answers

1. The trigger can deliver one object with four children. The Iterator outputs a bundle for each child.
2. Once four inputs become three classified records, account for L-02 separately. It has no processing permission.
3. If a field is lost at the aggregator, include it in the aggregated structure and rerun one synthetic batch. Preserve the original batch ID too.
4. Retrying a timeout may recover a result. A $47 total against $40 plus $2 is a business discrepancy. It needs investigation.
5. Keep the trigger sheet separate from the results. Otherwise writing the title can produce another input.

Challenge. Keep L-01 and L-04 in listed, L-02 in no processing and L-03 in retry pending. Those sets contain exactly four distinct IDs. When L-03 succeeds, replace its temporary outcome with unlisted. Never append a second result for the same batch and request without tracking the version. An empty intersection and complete union are stronger checks than counting four rows.
