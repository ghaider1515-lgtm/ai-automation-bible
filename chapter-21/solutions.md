# Worked answers

1. Use the fixed workflow when every case needs the same operations in the same order. A conversation alone does not demonstrate tool selection.
2. The shipping observation changes which evidence is needed. Damage adds an inspection lookup.
3. Spending a unit before the call ensures errors consume capacity. Otherwise a sequence of failed attempts can look free.
4. A model's claim of completion is a proposal. The application must verify required observations, including a repair status after damage.
5. The deadline is cooperative. A blocking tool needs its own finite timeout or an independent execution boundary.

## Challenge

The additional case belongs with a repair specialist. It contains validated damage evidence and an unresolved inspection. One available read leaves only the damage evidence and produces action limit. The final test in tests/test_case_agent.py runs both paths. Never infer an appointment from a request awaiting review.
