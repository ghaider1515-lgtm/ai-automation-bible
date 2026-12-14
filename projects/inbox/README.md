# Two inbox labs with no send permission

P01 · Beginner · 20 minutes. Train a small text classifier on synthetic repair-shop mail and route a fresh batch to review.

P02 · Intermediate · 25 minutes. Turn each proposed queue into an unsent reply. Optional local generation rewrites a vetted question using Ollama. The default uses templates.

Both labs run from this directory on a laptop with Python 3, the standard library and the surrounding companion folders. No installation beyond Python, accounts, GPU, network or inbox access is required for the default. Use a terminal in this directory. Windows users can replace `python3` with `py -3`.

## P01 · Routing

Training CSV → word counts by label → per-message log scores → conflict and evidence checks → proposed queue. Open training.csv to see four examples per class. Run `python3 inbox.py`. Compare your output with routes.json. R01 asks about cracked glass and should go to repair. R04 asks about Sunday hours and has too little evidence. R05 mentions two departments. Both should go to review.

The classifier estimates word probabilities with add-one smoothing [18]. The class prior comes from document counts. A repeated word can raise a score, so require at least two distinct known words. Category-specific words from different queues force review even when one score dominates. Otherwise compare the two leading scores on a log scale. The default odds threshold of three is an exercise setting. These scores do not measure the probability of being right on new customer mail.

Make a copy of config.json. Set min_known_words to 4 and run `python3 inbox.py --config copy.json` after naming the copy copy.json. R02 should now require review. A duplicate ID rejects the batch before drafting. Correct duplicates at the input. If an expected class disappears, check training labels and ensure each queue has examples. Only short, synthetic English records are in scope. The tokenizer drops punctuation and non-ASCII letters.

## P02 · Replies

Proposed queue → fixed question → optional local rewrite → response validation → human review. Run `python3 inbox.py --draft`. Compare with expected.json. R06 contains an instruction. Its text never enters a prompt. No message gets sent. A reviewer should check the original request, recipient, facts, tone and authorization separately. Reject or revise unsupported statements. Never request card details. A valid JSON shape cannot prove a reply is truthful.

For the optional adapter, first verify your local runtime, a downloaded non-cloud model, its license, memory requirements and offline settings. In a copy of config.json change provider to ollama and set model to that installed identifier. Run `python3 inbox.py --draft --config copy.json`. Only the fixed question goes to the loopback endpoint [17, 19]. Keep the service private. Connection failure, invalid output or a 30-second socket timeout leaves the item for manual review without a retry. Check the server, model name and schema support. Switch back to template to reproduce expected.json.

## Deploy and extend

For a local demo, keep this directory and ../../datasets together. Pass a second synthetic batch with `--input sample.json`. The format is a JSON array of objects with unique uppercase IDs and message strings, as in ../../datasets/inbox.json. Run once per batch in a private terminal. Use the test command in the companion README. The script creates no database, account or background process. Remove copies and redirected output after use. Stop a separately started local server according to its runtime instructions. No metered services are used by default. Budget electricity, hardware and review time.

P01 exercise — add a held-out paraphrase with no known tokens. Explain why lowering the odds threshold alone cannot help. P02 exercise — replace the billing question with a neutral acknowledgment. Update the expected fixture after review and verify the raw input is still absent. Before real deployment evaluate on representative permitted data, handle identity and retention, audit reviewer decisions and measure coverage alongside errors. See Chapter 7 for the planned no-code variant.
