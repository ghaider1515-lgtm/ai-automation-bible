# Memory worksheet and token timer

Intermediate, 25 minutes for arithmetic and 20 minutes for the optional CPU run. From chapter-20 use Python 3.14 with the standard library. No inference charge. The timer requires the Chapter 17 environment and its verified generate files in the same cache. No additional downloads happen automatically.

```sh
# book-start examples
python size_model.py
python size_model.py --tokens 8192 --batch 4
python size_model.py --size 14 --bits 8 --reserve-gib 3
# book-end examples
```

The first two outputs end in 6.225 and 9.725 GiB with the assumed reserve. Set heads to the key/value head count per layer. The simple cache formula assumes equal full-length sequences, unshared keys and values, constant layer dimensions and a uniform dtype. Only the raw weight calculation changes with --size. Enter the actual model dimensions separately. Treat the reserve as an explicit assumption, never an automatic safety margin. See Figures 20.1–20.3.

Run `python latency.py` in the model environment. It uses the local generate checkpoint, a fixed 15-token input, batch one, 24 forced output steps, one warm-up and five measured calls. It measures in-process callbacks, including any special output IDs. Absolute times will vary. No generated prose is scored. If the callback count changes, inspect the library version before reporting results. A cache error means the Chapter 17 generate files need preparation or the cache variable points elsewhere.

Run `python3 -m unittest discover -s tests -p test_sizing.py -v` from the companion root to verify the arithmetic and the captured observations in sample.json. Keep inputs fictional. Time stamps and token IDs can reveal information about real workloads. This is a local exercise. Close the process and remove disposable logs and unused cached models. Repeat with a representative prompt and write down the change before comparing runs.
