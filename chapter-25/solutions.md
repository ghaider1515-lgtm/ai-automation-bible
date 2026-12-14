# Chapter 25 · Answers

1. Splitting on page boundaries preserves a citation but can separate a rule from a condition. Link the neighboring pieces and check permissions for both before assembling context.
2. With a normalized query of (1, 0) and a document of (0.6, 0.8), the dot product is 0.6. It is a geometric similarity, not an accuracy estimate.
3. Ranks two and one earn 1/62 + 1/61, about 0.03252. A first place in only one list earns about 0.01639.
4. Restrict access before external processing or ranking. Filtering after generation cannot take back data already sent to another system.
5. If the source was absent, investigate extraction, filters and rankings. If the source was present, inspect context, generation and the output check. The CPU run initially failed at the final check.

P08. Try “Where do customers collect repaired devices?” in PDF mode. Expect guide-v3 page 1, sentence 1 and counter seven. Ask “Where do customers pick up repaired devices?” and inspect why a lexical coverage rule may decline the paraphrase. Build a reviewed synonym list with negative tests before using it.

P09. Add a second current desk record in a scratch copy with the text “Loan devices are due on Wednesday.” Use the local, non-neural run. Both sentences cover the query. The expected outcome is a hold. See test_conflict for the in-memory version. Production needs source-level conflict checks across all applicable versions, since a top-four search can miss a conflicting fifth record. Restore the original files for the cloud fixture.
