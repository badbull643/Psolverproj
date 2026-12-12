# Shape of a Problem · V66 checkpoint

Read [the report](V66_RESEARCH_REPORT.md), [proofs](THEOREM.md), [research direction](RESEARCH_DIRECTION.md) and [handover](CONTINUE_FROM_V66.md). The [offline explorer](V66_Reuse_Explorer.html) works in a JavaScript-enabled browser. Select a workload, group, price and prefix. The sensitivity table always uses 12 tasks. The script was tested with simulated controls in Node, without a browser layout test.

## Reproduce

Extract the complete checkpoint, open a terminal in the directory containing this file, and use CPython 3.12.16 with assertions enabled. The experiments use only the Python standard library. A writable temporary directory is needed. The packaged files stay unchanged.

```sh
python replay.py
```

The script checks hashes, regenerates the experiments in isolation, and compares the full transcripts, exhaustive tests and all seven result tables excluding timing fields. Inputs are seeded and checked by a digest. Python versions that change sampling may not match. File hashes provide local integrity without an external timestamp. To regenerate the figure from the included tables in a working copy, use the following optional commands.

```sh
python explorer.py
node test_chart.js
```

## Reading the evidence

- PLAN.md, design.md, FREEZE.sha256 and INPUTS.sha256 record the primary design. The hash of FREEZE.sha256 is 3e90e73acfb4a4a9b97a4f73f74e8b0a42d759c77304acb7e2f53771c844e0d8. EXTENSION.md and STRESS.sha256 describe the exposed-data extension.
- theory_test.py prints the exhaustive check stored in theory.json. maps.py defines the adapters. run.py, method.py and verify.py generate raw.json and timing.json. Each primary trace holds the identifying seed, workload, method, historical step and 12 requests. Vector bits are coordinates. Polynomial bit i is the coefficient of X to the power i.
- audit.py produces steps.csv and transfer.csv. Historical rows are round 0. Steps are incremental, except rank, stored slots and cumulative minimum columns. The cost of validation in transfer.csv excludes history already available at the target. summary.py generates prefix.csv, totals.csv, crossover.csv and transfer_matrix.csv. Prefixes include history. Totals sum over maps. Times ending in ns are nanoseconds. Oracle time is part of solver time. Crossover compares compilation minus competitor, with negative values favouring compilation.
- stress.py generates stress.csv and stress_times.json, aligned by row. Timing entries are solver, checker and simulated action nanoseconds. The totals charge 100 per call. stress.log includes a secondary diagnostic with checking omitted when the flag reads False. The report includes checking throughout.
- The original run logs and successful replay.log are preserved. The offline audit and display code are distinct from the frozen solving code. SHA256SUMS.txt covers all other packaged files.
