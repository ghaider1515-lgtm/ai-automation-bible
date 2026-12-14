# Chapter 32 · Answer key

1. A classifier estimates a category. Only the current policy can determine whether processing that category outside the device is allowed.
2. An allowlist makes new private fields ineligible by default. A blacklist can miss an unfamiliar name, language or format.
3. B can reserve 1,024 + 5 × 256 = 2,304 microdollars. Reported usage of 120 and 20 reduces the estimate to 220 microdollars. After a timeout the full reservation remains pending verification.
4. A changed revision can refer to different evidence. An old approval or permission is insufficient. Hold the item and check the new version separately.
5. Knowing which call incurred a cost helps reconcile spending even if the answer was rejected. Store minimal usage separately from business decisions.

Advanced challenge. Queue B offline. In a copy set external to false before rerunning B. Expect cloud denied, no pending row and no provider call. See test_revoke for the restart test. Next keep permission but advance the revision. Expect stale queue entry. A separate cleanup path should record why the old entry was retired. Do not silently substitute the new content. Test an authorized revision with a budget of 2,303 microdollars to prove that the call is still blocked.
