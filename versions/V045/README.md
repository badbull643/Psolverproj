# Reproduce V45

Read V45_RESEARCH_REPORT.md and the unchanged [strategy guide](RESEARCH_STRATEGY_GUIDE.md). Extract the checkpoint to an empty directory. Use Python 3.12, NumPy, assertions enabled. Allow roughly a minute and 0.5 GiB free memory.

    sha256sum -c SHA256SUMS.txt
    python replay.py

The replay uses a temporary directory, verifies the cost records, witnesses and family programs byte for byte, and compares deterministic budget outcomes and search counts. Original run logs are preserved. The V44 continuation retains earlier archives including V43's sweep generator. This checkpoint already contains the three V43 input files and the required inherited modules.

PLAN.md and TAIL.md document the initial and later construction questions. profiles.py reads the inherited JSON lines. Each .metrics row contains the zero-based case number, unrestricted optimum, zero-exit cost, eight profile entries (first loss, identification, indicators 0/1/2, separations 01/02/12), L, Q and column identification cost. bounds.py produces .checks rows [case,P,S]. Programs compute exact values using exponential minimax on small tables. Zero-exit and unrestricted input records come from V43.

collide.py is optional discovery code. It ran under a 65-second timeout and printed a D collision to collide.log before stopping. Do not redirect a new run over the retained witness. Replay verifies that pair directly using witness.py and independent.py. The two witness JSON files give profile, outside masks, Y and X prices, g and four cost/tree pairs (zero, one, unrestricted and strict). Node indices 0–3 are X, 4–6 are Y.

initial.py is expected to fail the unique-first-move assertion and is excluded from replay. tail.py tests the intermediate price repair. tight.py is the final construction. Its JSON files contain prices, position indices (null for a default selector), decision tree and admissible first moves at successive zero replies. The separate budget.py uses no prescribed solution tree. Log fields are family parameter, budget, cap, success, states, tests and seconds for generation and search. Last line is peak RSS in KiB. It is adapted from V44's fast.py to use the actual side map.

Replay does not time out or retry the unfinished auxiliary discovery objective. No internet, human trials or model endpoints needed.
