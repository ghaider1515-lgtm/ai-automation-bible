# Chapter 9 · Worked answers

1. A trigger starts the execution. The practice node creates data. The next Code node receives an array of items. The json property of each item holds the fields.
2. The label needs evidence and a permitted destination. A quote missing from the message yields review. Even a matching quote can be misleading.
3. The support flow returns a missing-evidence outcome for zero or several phrase matches. A reviewer can resolve ambiguity or collect a new approved source.
4. Two workers can race. A process-local Set cannot enforce uniqueness across jobs. Use a shared store with a uniqueness constraint and an atomic update.
5. Stop the schedule, inspect the failed execution and check whether any data was already written before retrying. Protect credentials and keep evidence out of public logs.

Challenge. Add an A2 record with open status to Practice data in a copy of the report. The duplicate conflicts with the existing closed record. The node should stop before it produces a report. Resolve the case from a trusted log, remove the incorrect entry and rerun. Two open plus one closed must equal three distinct IDs.
