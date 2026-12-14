# Chapter 23 · Worked answers

1. A template fills named variables in a set of messages. The fake model always gives a prepared response. Success tests the interface and path, leaving relevance and accuracy unmeasured.
2. A thread identifier selects saved state. A different identifier selects another history. Bind it to the right user and job.
3. LangGraph reenters the interrupted node. Sending before interrupt could send twice. Defer actions to a separate, idempotent node.
4. The row commits to a different database before the checkpoint advances. Keep a stable job key and compare the existing content during replay.
5. A missing field allows one lookup. Conflicting observations require review. Substituting either value silently loses evidence.

Intermediate exercise. Copy chapter-23 without its environment and hidden database folder. In the copy, replace SUPPLEMENT with an empty mapping. Run D2 start. The first read yields R50 and an empty amount. The tool returns an empty string. With reads equal to two, choose returns hold. Expect needs review and no queue entry. In a fresh RestartTests method use self.step("D2","start","needs review") and self.assertFalse(self.queue.exists()). Run just this new method in the copy since test_replay depends on an available ledger entry.
