# Reproduce V46

Extract the checkpoint to an empty directory. Read V46_RESEARCH_REPORT.md and the unchanged [strategy guide](RESEARCH_STRATEGY_GUIDE.md). CPython 3.12, NumPy, assertions enabled. Allow about two minutes and 0.5 GiB free memory.

    sha256sum -c SHA256SUMS.txt
    python replay.py
    python proofcheck.py

The replay runs the main programs in a temporary directory. It compares the three metrics tables, the explicit menus, probe and context results, and deterministic menu and pair logs. The first replay compared numeric outputs then encountered a mismatch in the name of inspect_pair.log. The filename was corrected. The report's count of label-zero inputs was also corrected to seven before packaging. proofcheck.py separately tests the human-readable five-bit plan, the signed sums and seven-bit schedule ingredients. Logs with timings are for reference. No network needed.

The three JSON lines inputs, the two V45 witnesses and inherited profiles.py, search.py and engine.py are included. Import inherited code as modules. PLAN.md and STUDY.md distinguish the initial design from the retrospective diagnostics. FIRST.md contains frozen transfer attempts and OLYMPIAD.md contains comparisons.

* menu.py constructs the attainable final-visit vectors. inspect_pair.py reports residual values on the V45 tasks. probe.py checks parity scales one and two with V42's cap solver. small.py tries every ordered outside mask table of length one, two and four for the two given blocks.
* compile2.py writes [shared type catalogue, two menus] to compiled.json. A menu is a list of maps encoded as pairs of type ID and maximum price. compare.py imports the compiler, then tests all 4,096 two-bit outside contexts per block, recording compiled, on-demand and unconstrained costs in that order. Keys and table entries use little-endian input order.
* experiment.py writes lines [index, unrestricted cost, one-visit cost, first visit limited to one bit, two-visit cost, grid, rounded objective, actual price of selected plan]. The unrestricted reference is inherited and the recorded no-exit reference is checked. The last column is computed by carrying actual worst-case costs in parallel through the chosen actions. It is not a saved tree per task.

The continuation nests V45 unchanged, including earlier failures and controls. Checksums establish archive integrity. Mathematical claims remain subject to external review.
