# Chapter 38 · Answers

1. A lease can expire after a remote operation succeeds. Check an operation ledger or reconcile with the remote provider before retrying a side effect.
2. An invalid category is a contract failure. A transient timeout on the local read-only classifier can receive a bounded retry.
3. The finish query compares the current lease, running state and deadline. An old worker cannot overwrite the replacement result.
4. The mean can remain low while one job waits indefinitely. Observe oldest unfinished age and the age of the monitor sample.
5. A snapshot can be readable yet stale, missing keys or incompatible with the new application. Reopen it separately, compare business counts and rehearse recovery.

Challenge. Inject a timeout on attempts one and two. With zero jitter, claim at seconds 100, 102 and 106. Let the third attempt succeed. Expect one done, three attempts, one subscription unit and no dead alert. A permanent invalid label goes directly to dead. Test both outcomes before changing retry policy.
