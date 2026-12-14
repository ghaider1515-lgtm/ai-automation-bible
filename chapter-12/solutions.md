# Worked answers

1. The server can commit and lose the acknowledgment. Check the operation identity before creating a second order.
2. Use the response cursor exactly as documented. Do not infer the end from how many rows arrived. A repeated cursor violates this lab's contract.
3. The body becomes a different byte sequence after reformatting. The keyed digest changes even if both documents parse to identical objects.
4. A valid sender can retry promptly with a new timestamp. Only durable event identity identifies the duplicate. A stale message can be a first delivery and should still fail the freshness rule.
5. Stop this run and defer. The server's minimum exceeds the two-second hint budget. Shortening it would retry too early.

## Challenge

Read test_challenge in check_http.py and run the file. The inbox keeps evt-42 for ticket 007 and evt-43 for 009. The third request repeats an accepted event and the fourth conflicts. Neither changes the two rows. Stop and reconcile the last payload with the sender before allowing any effect. A second business-level guard could enforce one ready notice per ticket and state revision, since two different event IDs might describe one transition.
