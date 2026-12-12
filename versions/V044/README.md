# Reproduce V44

Extract into an empty directory. Read V44_RESEARCH_REPORT.md and the unchanged [strategy guide](RESEARCH_STRATEGY_GUIDE.md). Use CPython 3.12 with NumPy 2.3.5, assertions enabled. Allow roughly a minute and at least 0.8 GiB free memory.

    sha256sum -c SHA256SUMS.txt
    python replay.py

Replay runs the schedule, symbolic, comparison family, rounding and pruned conventional checks in a temporary directory. It compares all six plans, the two summary files and CSV byte for byte, and the deterministic budget results and state counts. It excludes the optional slow conventional.py attempt. That trial used OPENBLAS_NUM_THREADS=1 and a virtual memory limit of 1,750,000 KiB. It finished N=2 and was manually stopped at N=3. raw2.json and conventional.log retain what finished. fast.log is an early N≤3 run, fast4.log is the complete replacement. search.py and engine.py are inherited V42 code and generator.py is from V43. Import them as modules.

PLAN.md precedes the V43 curve tests, POINTER.md is the later comparison design. batch.py generates plans. A node is [bit, zero branch, one branch] with integer output leaves. For position i, bits 3i through 3i+2 represent selector, flag, payload. cube.py uses the V43 tensor check. symbolic.json rows are [N,cap,leaves,maximum cost,maximum live exits]. pointer.json rows are [m,extra reads,transcripts,maximum cost,maximum switches away from even]. fast4.log rows are [N,budget,cap,feasible,states,tests,generation seconds,search seconds] followed by peak RSS. tradeoffs.csv gives sizes 2–10,000 with integer price allowances. The two proofs in the report address general sizes.

The continuation includes the verified V43 archive unchanged. The checks establish reproducibility and integrity, without external adjudication.
