# Compare retrieval and adaptation

Advanced, 35 minutes after model setup. Run from chapter-26. Use Python 3.14, a CPU laptop and the complete extracted tree. See Figures 26.1–26.3. No external services or secrets.

## Rewriting and forgetting

Run `python recall26.py`. It uses the neighboring Chapter 25 loader, with no outside libraries. A paraphrase should first fail, then find the Friday rule. The topic is present at minute 14 and absent at minute 15. The clock and identity are simulated. Deploy only as a local exercise. A shared service needs authenticated scope, expiry checks on read, scheduled deletion and a policy for derived copies. From the companion root run `python -m unittest discover -s tests -p test_recall26.py -v`.

## Fine-tune a small encoder

Use the Chapter 17 environment with its verified similarity snapshot. See its README for installation, model review, sizes and platform-specific requirements. Use the same BOOK_MODEL_DIR if you configured a custom cache. The reference run used the Chapter 17 macOS ARM64 lock, MiniLM, PyTorch 2.15.0, 16 GiB shared memory, CPU only. The locked configuration is in chapter-17/models.json. No model files are packaged.

```text
28 original labeled questions → fixed splits → pooled encoder features
                                         → frozen class centers
                                         → updated final block and two scores
                                         → compare eight held-out predictions
```

```sh
python tune.py
```

Review examples.csv before running. No real customer records. An epoch uses all 16 training examples once. A development evaluation follows each epoch. Expect updated true, six losses, predictions for both classifiers and eight test labels. Label zero means service. Label one means delivery. Expect variability across computers. Check local model integrity if loading fails. The example targets the tested BERT architecture. A missing encoder.layer means the model type does not match. Run on CPU with the tested packages and review the snapshot. Never allow untrusted model code.

This is a local training demonstration with no production export. Compare two runs from the original weights. The updated model exists only in memory. Exiting discards it. The Chapter 17 cache remains unchanged. No billed API use. For larger experiments budget energy, accelerator time, storage and evaluation. Do not deploy a classifier on eight test cases. Try the challenge in solutions.md.
