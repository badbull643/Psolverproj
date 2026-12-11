# V27 reproducible checkpoint
Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V27.md and V27_RESEARCH_REPORT.md. Tested on Linux, Python 3.12.16, SymPy 1.14.0 for audit.py. Other scripts use the standard library. Use a fresh copy for reproduction because timing fields change on reruns. The main run and audits took a few minutes in the original environment. No random seeds or network needed. Avoid Python -O, which would disable assertions.

    sha256sum -c SHA256SUMS.txt
    for p in *.sha256; do sha256sum -c "$p" || exit 1; done
    python run.py
    python audit.py
    python records.py
    python record_audit.py
    python inverse.py
    python extend.py
    python latin_audit.py

The freeze files contain hashes of the relevant protocols, solver sources and selected earlier data. Check before running. Timing-dependent hashes are expected to change. Program output from the original runs is retained as *.log. FREEZE, SECOND, THIRD, FOURTH are successive stages, not one prior registration. The latter studies were motivated by earlier observations.

## Files and indexing

- inputs.py defines the unlabelled numerical data and enumerates all graph masks. data.json contains development inputs, graph representatives and pair matrices. engine.py holds the two expression solvers and comparators. raw.jsonl stores name, phase, results and (for graphs) permutation search data and encoding time. Each arm has a result and three seconds values. Expression trees use f for seed with 0 the added constant, a for relation and p for multiplication. Empty depth null indicates closed failure, not failure of every mathematical language. Summary ms are sums of medians. Closed bases preserve neutral directions.
- records.py and records.json define the raw record task. Each row gives name, domain sizes, slot sorts, two bags and cap. records.jsonl holds ordered outputs and seconds per method. A witness is copy count, flat block labels in copy-major order, both counts and work. profile counts exact equality types. fixed and guide count weak equalities. The record audit checks lower budgets and link minimality via equality masks.
- inverse.json entries give uniform projection masks, determining masks, logs by copy count and seconds. Slot i contributes bit 2^i. Each log entry gives k, counters, number of surviving patterns and distinguishing witnesses. Only separate-sort inputs are eligible. The original fixed minimum copy and link counts are checked inside inverse.py.
- latin4.json through latin6.json record order, reduced count, generation time, representatives with class size, contraction and rectangle counts, plus work. extend.json keys 5 and 6 each give pattern list, counters, generation time, evaluation time, count matrix by class, and remaining ties. Indices are zero-based. The separate Latin audit verifies coverage and counts without importing the generators.
- The report includes links to related work. This is a computational research checkpoint, not a human-subject or weaker-model study.
