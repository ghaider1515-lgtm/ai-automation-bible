# Chapter 30 · Answer key

1. Model files represent stored parameters and supporting files. Working memory includes activations, runtime allocations, temporary buffers and any caches. Measure peak use at the intended batch.
2. One request contains one query and two to eight choices. A batch of several requests would require separate boundaries and an output mapping for each caller.
3. The GPU branch explicitly checks availability. An automatic fallback would make a CPU trial look like a GPU measurement.
4. At $2.00 divided by 800 successful results, each costs $0.0025. Failures consume time but do not increase the denominator.
5. A container can stop while the VM is still billed. A terminated VM can leave volumes, snapshots, addresses or separate network storage.

Advanced challenge. With 30 extra idle minutes and unchanged additional costs, the bill is $2.60. For 650 successes the result is $0.004 each. This is 60 percent above the original unit cost. For a timed trial record the first query separately and compare a histogram of steady requests at several batch sizes, including rejections and timeouts. Stop at the preapproved spend limit even if the target sample is incomplete.
