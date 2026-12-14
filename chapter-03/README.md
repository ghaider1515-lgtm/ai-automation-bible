# Trace a prediction

Beginner · 15 minutes · No installation for the paper exercise. For a replay, use a local Python 3 interpreter with the standard library. Run `python3 chapter-03/tokens.py` from the companion folder. On Windows, substitute `py -3`. Compare the terminal output with expected.md.

The examples are independent. The prefix splitter demonstrates a choice of vocabulary. The small attention calculation uses invented keys. The last two probability calculations start with the same three candidates. The budget check uses an invented context limit. No model, provider, network, billable call or saved data is involved.

Try changing the attention query to zero. Equal scores should give an average of five. Try removing the space from the final token in both vocabularies. The splitter rejects the uncovered space because this toy has no fallback. Restore the original inputs before running the companion tests. Use the tokenizer and accounting rules of your actual deployment for capacity planning.
