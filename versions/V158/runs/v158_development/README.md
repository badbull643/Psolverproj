# V158 reproducibility

Run in the version root with PYTHONPATH=.:tests.

    sha256sum -c runs/v158_development/protocol_freeze.txt
    python tests/v158_experiment.py
    python -m unittest discover -s tests -p 'test_*.py'

The frozen experiment compares old and enhanced search at identical
node ceilings/seed/restarts, with 25-second per-run wall guard and
40000-node frontier guard. Pilot checks preceded freezing. Replay
existing V156 full projection certs for d=3,4; independent support
oracle is evaluated after projection, never supplied to covering/
optimization. Local certificates and larger named exact search proof
are persisted separately. Full projection for d=5 is deliberately
not generated. Its source certificate contains the original term,
parameter environment, exact ground, weighted covers, local patterns/
proofs; checker recreates each restricted original projection.
Original d5 witness is checked by the literal predicate.

Key files: cap3_baseline.json, cap3_table.json,
named_cap3_search.json, cap4_baseline.json, cap4_table.json,
cap4_hierarchical.json, cap5_result.json, cap5_table_cert.json,
cap5_search_cert.json, cycle_baseline.json, cycle_cover.json,
task_control.json. Raw certificates are canonical JSON; proof
verification recomputes local conflict relations, checks named
table or deterministic bounded search proof and coverage. Historical
V156/V157 archives and all engine source retained.

New module uses explicitly bounded candidate partitions, exact
subset tables, independent local table checker, exact search proof
replay and weighted coverage. No new kernel or T operation.
Only certified positive upper bounds used for pruning; root bound
selection is mathematical minimum over valid covers. Costs from
certificate generation/replay separate from optimization wall times;
single-run observations and finite node budgets, not statistical
benchmarks. The d3 optimum 9 is derived by the actual new search;
independent V156 d3 enumeration result is not a solver input.
Odd-cycle reference independent enumeration is post-check only.
Named search proof ordinary original-source restrictions are
rechecked at larger scale, not inferred from small instance agreement.

All inherited source files byte-identical; immediate predecessor
status V157_STATUS.md. New tests cover exhaustive random local and
residual mask truth, overlapping covers, exact proof transfer,
tampering, d3 and d5 certificate replay, unchanged ground cap,
original feasible witness, matched d4 budgets, and actual task
continuation and foreign binding.
