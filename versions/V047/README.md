# V47 replay

Start with CONTINUE_FROM_V47.md and RESEARCH_STRATEGY_GUIDE.md. From the extracted checkpoint directory on Linux run

    sha256sum -c SHA256SUMS.txt
    python replay.py

Tested with Python 3.12.16, NumPy 2.3.5 and g++ 14.2 C++17. Keep assertions enabled. No network or new random draws. Temporary builds compare deterministic outputs bytewise and check the first six fields of V45 plateau rows. Timing and memory vary. PLAN and TARGET are successive design notes. Refinement was exploratory. Source data, inherited modules and witness files are included. Continuation contains the unchanged V46 archive and this checkpoint.

Input rows give collection, zero-based ID (witness number for pairs), X width, total width, bit prices, truth string in increasing binary index with X low, inherited D and one-visit target. Benchmark programs assume these small inputs only, n ≤ 7, T < 50 and total spend below 10000. The separate budget.py uses tight.py for larger V45 cases.

Results rows give collection, ID, U1, U2, D, rate bound, scalar bound, degree, violation count, root violation count, maximum excess, count of restrictions with U1 > U2 and state count. refine.txt gives the two refined root bounds after collection and ID. stats.log labels scalar as height. target.txt gives four triples of success, memo size and degree transforms in report order. graphs.txt gives collection, ID, mode from zero, ternary state, target and reply mask (256 for degree). Digit 2 is free. audit.json stores all sampled U arrays, scalar levels and violations as state, bit index, a, b, c.

calc.log gives seconds for overhead, relevance, unrestricted DP, restricted DP, scalar analysis, degree and refinement. target.log gives overhead, preparation, four search times, unused zero and peak RSS in KiB. replay.log includes per-process wall seconds and running peak child RSS plus embedded C++ timers. The two compiles are labelled by output name. Archive integrity is separate from proof validity.
