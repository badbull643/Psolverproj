# Reproducing the V63 addendum

Requirements: Python 3.10 or later, numpy and networkx (tested with networkx 3.4.2).

    python addendum_experiments.py outputs

This regenerates every file in `outputs/` in about 20 seconds and writes `outputs/run_log.txt`. All seeds are fixed. Two fresh runs produced byte-identical CSV files. Timing lines in the log vary between machines.

| Output | Experiment |
|---|---|
| e1_dna_trace.csv | E1 · every candidate return test on DNA strings |
| e2_group_trace.csv | E2 · invariant tests on S5 and A5, and the naming escape |
| e3_graph_trace.csv | E3 · rook vs Shrikhande, level 1 and triangle reification |
| e4_battery_results.csv, e4_separating_tests.csv | E4 · battery outcomes and every separating test |
| e5_move_choice.csv | E5 · table policy vs naive ladder |
| e6_derived_moves.csv | E6 · derived eliminations and choices |
| run_log.txt | Printed summary of all six experiments |

Integrity: `SHA256SUMS.txt` lists every file. Hashes check file consistency only. They do not validate a mathematical claim or establish when anything was written.
