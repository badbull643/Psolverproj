# Reproducing V43

Read V43_RESEARCH_REPORT.md and the unchanged [strategy guide](RESEARCH_STRATEGY_GUIDE.md). Extract the standalone checkpoint into an empty directory. Run with assertions enabled, Python 3.12 and NumPy 2.3.5 as tested. Allow about two minutes and at least 0.6 GiB free memory.

    sha256sum -c SHA256SUMS.txt
    python replay.py

The replay writes to a temporary subdirectory, runs all seven programs including audit.py and compares deterministic JSON fields, ignoring floating runtimes. Original stdout is preserved in logs. The sweeps require no NumPy on their own. No network or external data needed. PLAN.md records the initial direction. CONSTRUCTION.md was written after the sweeps and before family evaluation. The proof of the matching exit limit and sharp.py are follow-ups. Raw source engine.py and search.py are inherited from V42. Import these modules rather than running their historical main programs.

* sweep.py saves [row assignment, three row integers, optimum, positive records, elapsed times] in sweep5 and sweep15. Within a row the low bit is outside assignment 0. stress.py saves [row assignment, column masks, prices, optimum, positive records, elapsed times]. Timings are exhaustive raw, optimized raw, additional constraints.
* Each positive record contains block indices, costs by cap starting at zero, strict-decrease cost, the plans then the row count. A plan is [index,zero,one], [-1,output] or [-2,remaining inputs for full lookup]. audit.py independently checks those cases using sets of compatible assignments.
* generator.py separates specification from certificate search. At position i the selector, flag and payload are input numbers 3i, 3i+1 and 3i+2. certify.py emits witnessN.json with [prices, row counts, initial program summary, trace]. A trace step holds [budget, maximum degree, remaining eligible indices, exclusion witnesses]. A witness is [index, weight, original-input bitmask of a monomial missing the index]. Search follows unique choices on zero replies. N=1 is an extra cost sanity check outside the stated theorem.
* sharp.py saves refined plans [query,zero child,one child] with integer leaves. It checks live exits by comparing output arrays across the remaining even assignments. raw.py compares conventional solvers at N=1,2. Logs include wall seconds and Linux peak RSS in KiB where recorded.

The full continuation includes V42 unmodified. Integrity checks do not establish priority or replace external proof review.
