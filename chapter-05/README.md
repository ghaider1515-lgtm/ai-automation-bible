# Reusable prompts and a regression exercise

Beginner · 20 minutes. No network calls or model downloads. From the companion folder run `python3 chapter-05/prompts.py 11` to print the common contract, approved-price task and synthetic source. Replace 11 with any two-digit ID from 01 to 25. The source is serialized as JSON within the input string. This keeps the input intact. It cannot guarantee the behavior of a language model.

Run `python3 chapter-05/prompts.py` without a number to replay trials.json. Version 1 pairs SYSTEM with FIRST. Version 2 pairs SYSTEM with instruction 11. The recorded answers were authored as fixtures, including a deliberate regression. In order, the expected results are wrong/pass, pass/pass, wrong/pass, wrong/pass, wrong/pass and pass/invalid. Use `python3 -m unittest discover -s tests -p test_prompts.py` for the contract checks.

To try a change, copy the folder and edit an instruction. Replaying fixtures still yields the same results because no model runs. To test new responses, record reviewed synthetic outputs in the copy for each case, preserve the original expected answers and compare. Keep secrets out of the files. No automatic retries or external actions occur. Remove the copy after review.

Use one unbroken excerpt for evidence. A task comparing two fields can cite the entire short source. For larger records, change the contract and validator together to allow multiple labeled excerpts. The basic validator checks shape and exact quote membership. The exercise compares against a separate human-readable answer key. It cannot independently determine whether an amount was actually authorized.
