# V65 · Reproduction and files

Start with the [report](V65_RESEARCH_REPORT.md), [decision](frozen/results65/decision.json) and [handover](CONTINUE_FROM_V65.md). The [explorer](V65_Trial_Explorer.html) works offline with JavaScript after opening locally. Select a row to inspect the cost of an individual case. Logic was checked under Node.js with simulated controls. Visual layout was not tested in a browser.

The frozen directory contains the original V64 checkpoint without source changes. Its new results65 subdirectory contains the first scored records. The V64 instructions inside frozen describe the earlier state. Use this README for V65. Hashes establish file integrity, without an external timestamp or independent peer review.

## Reproduce from an extracted copy

Use ordinary CPython 3.12.16 with assertions enabled. Start a terminal in the directory with this README. On Windows substitute py -3.12 for python as needed. The first two checks use the standard library only.

1. Run `python audit65.py` to check the freeze, input digest, proofs, witness vectors, expression tests, external selections and graph cuts, extended proof and both decision flags without calling any solver. It uses a second implementation. Check the whole package with `sha256sum -c SHA256SUMS.txt` where available.
2. Run `python validate.py` to regenerate derived tables and the offline viewer in a temporary copy and compare them to the included files. It also replays the unchanged integer calculations for the 15 root and child bills. To check just the stored extended proof use step 1. To reproduce that run use `python check_remaining.py`.
3. For a full fresh trial replay, use `python replay.py` with SciPy 1.17.0 and NumPy available. It builds a clean temporary workspace, verifies the original lock, regenerates all held inputs, reruns both blocks, compares deterministic records, and discards the temporary copy. HiGHS timing, status near a time limit and its choice of feasible selection can vary. The replay compares internal proof records, counters, diagnostics, graph certificates and the frozen result tables. No new model, network or human input is used.
4. Optionally use `node test_lab.js` to compare all 54 displayed trial/comparator/penalty settings with the exported numbers.

## Evidence map

- frozen/results65 contains one JSON file per seed, versions, cases, family summary and exact decision. Each JSON has the original instance, ten runs with proofs, separate references and diagnostics, times and freeze digest. See frozen/README.md for format.
- costs.csv and performance.csv split out work categories, nanoseconds, growth and width. The interval named setup includes modular checks, mapping, rounding, pivot and split decisions. Signed work includes immediate witness verification. Synthesis includes its gate check. Final checking is separate. Repeated work is charged. These categories sum to work before penalties.
- common.csv contains matched solved subsets. penalties.csv gives raw arithmetic, penalised arithmetic, geometric means and totals. pathways.csv shows exact per-case work before penalty. references.csv and construction.csv contain the separate external and grammar diagnostics.
- witness_bills.csv is a post-score decomposition. bill.py reconstructs the first and child costs and verifies their sum against stored counters. posthoc_640117.json.gz contains a separately labelled extended proof with no scoring effect. The extended log includes timers.
- run.log, replay.log, audit.log and external_audit.log preserve the original run and checks. The original V64 methods stay frozen. All V65 evaluation cases are now exposed.
