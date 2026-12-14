# Hosting worksheet

Intermediate, 20 minutes. Use Python 3.14 on any laptop. Extract the folder and run `python hosting27.py` here. Figures 27.1–27.3 explain placement, lifecycle and the four-worker cost curves. There are no keys, installs, downloads or remote charges. The program prints local comparisons only.

Inspect profiles.json. All rates are fictional USD for one month or one invocation. A fixed worker serves one job at a time. Each burst arrives together at idle, ready workers. No overlapping bursts, variable service, startup delays or retries. The usage plan assumes sufficient parallel capacity. Expect 1, 4 and 20 workers. Check positive integers and the units of the deadline if a batch fails. From the companion root run `python -m unittest discover -s tests -p test_hosting27.py -v`.

Keep credentials and private workloads out of this exercise. Never use it to authorize spending. Extend with a measured startup delay and repeat the capacity check before a real pilot. Discard any scratch profiles when finished. See solutions.md.
