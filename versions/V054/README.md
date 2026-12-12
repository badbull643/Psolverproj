# V54 checkpoint

Read [the unchanged strategy](RESEARCH_STRATEGY_GUIDE.md), [V54 report](V54_RESEARCH_REPORT.md) and [handover](CONTINUE_FROM_V54.md). This is an offline experiment using Python 3.12, with no packages, credentials or weights required.

## Try a problem

Extract the checkpoint. From its folder run

```
python explore.py example.json
python explore.py example.json --learned
```

Windows users can substitute py -3.12 for python. In a copy of example.json give A and B the same number of rows, listing the allowed destinations from each zero-based state. Set pair to two different state numbers. T is always true. AT means some A step exists. A(P & Q) means a single A step ends somewhere satisfying both tests. The default runs the recursive solver without seeds. The learned option adds the V54 trained word order. The solver constructs tests for the entire system. It uses the pair only when reporting and checking. Keep inputs small. The explorer skips all-word closure above 16 points and minimum tree/height checking above 12. Full simulation and formula generation also consume resources. The example pair has no distinguishing word, even with unlimited length.

## Verify the complete experiment

Run `python replay.py` with assertions enabled. It verifies hashes, runs the scripts on clean temporary copies, checks all deterministic results, and rechecks the 70 hard cases. Original timings will vary and are retained separately. Most individual scripts write to the current directory. Run them only in a copy. Hashes check integrity and stage boundaries within this project. They are not external registration or independent adjudication.

- PLAN.md and FREEZE.sha256 contain the main plan and code digests. systems.py generates systems and trains orders.json from word observations only. A word starts with its outermost action. A package records the proposed word, newly covered directions and remaining directions before selection.
- solver.py implements semantic caching, recursive obligations, characteristic formulas and cost-seven enumeration. check.py is the independent finite simulation, word and scalar checker. study.py generates development.json and test.json. Matrix M indexes action then state. Each entry is a bit mask of successors. spec gives generating data for linear and layered systems.
- test.json uses integer bit masks for unordered pairs in lexicographic order. Each computation step is [operation, first argument, optional second argument, truth mask]. Reference zero is T. Later references start at one. The first dictionary maps hard pair indices to [step, expanded tree cost]. hit records split masks at 16, 32, 64 and final. random records 16 draws each with three [overall, hard] score pairs. The random streams regenerate from seed 540003. summarize.py produces scores.csv and summary.log.
- FOLLOWUP.md and MACROS.sha256 describe subsequent tests. exact.py writes the separate minimum cost and height certificates for each affected system to exact.json. Its height search guarantees minimum height, with queue ties broken by cost. macros.py learns the 12 one-hole expressions and tests the new sets. X is the argument. followup.json stores the supplementary systems, target pairs and first hits. Each successful entry has its step, size and syntax tree. Null means no success in the recorded search.
- compact.py checks subspace evaluation and runs the repeated-block test. boundary.py checks the linear distributivity result and implication diagnostic. boundary.json lists ordered direction gaps, immediate failures and immediate failures within word ties in test order.
- Timing JSON files use nanoseconds. compact_ns.json starts with the small validation pass and then dimensions 3, 30, 90. training.log records the separate primary training time. Code was run locally with Python 3.12.16. The larger continuation ZIP includes the earlier V53 archive intact.
