# Three Zapier designs and an offline rehearsal

Beginner · 15 minutes offline, allow 30–45 minutes per platform build. Use a browser and the synthetic records in events.json. To replay with Python from the companion folder, run `python3 chapter-07/preview_zaps.py`. Check against expected.json. For the offline inbox classifier and template drafter, see ../projects/inbox. No live service is used or simulated as a verified deployment.

For platform practice follow Chapter 7 in the Classic Zap editor with a permitted test account, isolated Gmail mailbox, Google Forms and an empty Google Sheets workbook. Confirm available steps, quotas and AI charges before testing. Use only synthetic sources and never connect a real customer inbox to these examples. Create separate triage and drafting labels. The diagram sources are in the book’s assets folder. Each blueprint below is a configuration recipe, not an importable Zap.

|Input|AI result fields|Destination|
|---|---|---|
|Book-Triage email|queue, evidence|Triage tab with ID, Queue, Evidence, Status|
|Form fields CaseID, Topic, Request|summary|Summaries tab with ID, Topic, Summary, Status|
|Book-Draft email|draft|New unsent draft with fixed subject prefix and no recipient|

The offline guard requires a known route and an exact excerpt. It holds blank fields, checks the fixture ID format and prevents a second proposal in the same batch. The no-code tutorial uses a reviewer to verify evidence and reconcile dropped records. An append action alone cannot ensure uniqueness. The preview’s manual review destination represents that human work. It does not implement Zapier’s engine, filtering details, task metering or a persistent duplicate check.

Troubleshoot mismatches from left to right. Verify label or form, inspect the test record, map actual fields, inspect output spelling and compare the correct worksheet before replaying. The dry run costs no service fees. Hosted trials depend on plan, tier and usage. Keep workflows unpublished during setup. For an authorized isolated pilot, enable one at a time and reconcile each result. Turn off workflows before deleting test rows and drafts, disconnect unused accounts and remove test hooks.

Exercise. Try an unknown label and then a fabricated quote. Both should end in manual review. Improve the design with a durable ID registry and a queue of unresolved exceptions before considering shared use.
