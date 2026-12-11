# V34 reproduction

Start with RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V34.md and V34_RESEARCH_REPORT.md. Use a fresh copy under Linux with Python 3.12.16, SciPy 1.17.0, SymPy 1.14.0 and g++ 14.2. Assertions must remain enabled. Verify before rerunning. Local freezes record sequence, without external time stamps.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python generate.py
    python search.py
    python repair.py
    python compiled.py
    python audit.py
    python balls.py
    python cost.py

Outputs overwrite JSON. Timings vary. Original logs are saved separately. compiled.py builds gray.cpp for the local CPU and runs 2^31 iterations. repair.py intentionally leaves repaired.json null. The final certificate is compiled.json. cost_attempt.py preserves a failed verifier, excluded from replay. cost_attempt.log is the rerun with diagnostics.

binary.json stores dimension, coefficient masks and RHS. real.json stores matrices and upper bounds. results.json contains initial witnesses, method times in seconds and search counts. A zero binary mask or empty real list denotes no contradiction, null a cap. Plans are indexed by maximum width. A node contains tests and children. A test stores coefficients and RHS. Keep the first failed test's child or the last child if all pass. Leaves are zero-based original indices. For the capped row use newplans.json in place of the initial fallback. audit.json reports s and triples of rounds, maximum queries and maximum summed coefficient counts. cost.json stores a binary tree with test, positive or violated child, and remaining child. The first run is greedy and the next 32 are random. balls.json stores exact rational strings, squared radii, certificates and trees whose tests have the additive constant last. Use the first child for a positive score. Feasible records use s=0 as a file sentinel only.

The protocol files distinguish the original experiment from successive responses to its results. No real human or model participants.
