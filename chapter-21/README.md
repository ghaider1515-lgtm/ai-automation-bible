# A bounded evidence collector

Intermediate, 25 minutes. Use Python 3.14 on a laptop. No outside libraries, tokens or network. Keep projects/inbox beside the chapter directories. Run from chapter-21. Figures 21.1–21.3 trace the case loop and two handoffs.

```sh
# book-start cases
python agent.py A
python agent.py A --budget 1
python agent.py C
python agent.py E
# book-end cases
```

A returns shipping and inspection evidence. A with one read leaves the second fact unresolved. C is ambiguous. E lacks the requested field. Every outcome requires human review. Refer to cases.json for five synthetic tickets. Change records in a copy. Restrict values to the lists in ALLOWED. Use the companion root to run `python3 -m unittest discover -s tests -p test_case_agent.py -v`.

The initial choice comes from the earlier trained word classifier. Follow-up is deterministic. A time limit is checked between operations. The deadline cannot interrupt blocking work. No generated text is executed and no service changes a record. Unknown tool indicates a bad policy. Check source indicates an absent or out-of-contract observation. The practice CLI has no secrets or charges. Run locally on demand and delete any scratch files. For a production pilot add authorization, database timeouts and separate human review. See solutions.md for the damaged-delivery extension.
