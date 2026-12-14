# Chapter 27 · Solutions

1. Durable records belong in a database or another persistent service. A stopped worker can lose its local files.
2. A load balancer directs work to healthy targets. A durable queue can retain a job until a worker can accept it.
3. A database, network path or secret service available through only one zone can still interrupt the whole workflow.
4. One worker completes floor(60 / 4) = 15 jobs. Four cover 60. At 61 jobs one more worker is needed.
5. The monthly calculation leaves out headroom, overhead, storage growth, network charges, service availability and support work. Replace the rates with verified estimates and compare like operating requirements.

Intermediate challenge. Use a scratch profile with 61 simultaneous jobs. Five fixed workers cost $108.00 including shared costs. Dividing $100.00 by $0.0004 gives 250,000 monthly jobs at equality. If startup consumes 12 seconds of the deadline, each worker handles 12 jobs. Six workers would cost $128.00. The new crossing is 300,000 monthly jobs. A policy with warm workers may avoid the startup penalty at an additional cost.
