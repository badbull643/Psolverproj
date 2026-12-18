# CP92 | Can measurements predict success after the search order changes?

Yes on these finite separation jobs. All three learned programs ranked successful equations above failures more often than chance on the larger tables. The advantage largely disappeared when we reassigned the measurements among equations tried equally often.

## Results

Means over eight fresh schedules on the same 36 order-6/7 jobs. Checks and reads are totals per 36-job batch, excluding calibration and learning. Each job can check up to 96 of the same 473 candidates as CP91.

| Ordering | Pairwise AUC | AUC among tried equations | Solved / 36 | Checks | Reads |
|---|---:|---:|---:|---:|---:|
| Incoming shuffle | .504 | .503 | 32.50 | 1,322.8 | 193,617 |
| Learned 90 | .756 | .783 | 34.50 | 413.5 | 122,842 |
| Learned 91 | .732 | .762 | 33.00 | 628.4 | 143,524 |
| Learned 92 | .644 | .774 | 33.75 | 500.9 | 209,950 |

All three position-only searches averaged 32.5 solved and about .504 AUC. Seed 90 had the highest training score and led on evaluation too. Its evaluation AUC ranged from .727 to .784. It solved 30 on two schedules and 36 on six. Seed 92 reduced checks while increasing reads.

## What emerged

The editor selected expressions from CP91 return-stream folds and CP90 arithmetic. No fold was designated as helpful, assigned a sign or given a weight. All final discovery programs discarded position.

Seed 90 combined intermediate expression values and the number of those evaluations. For an observed equation let v1 through vn be the values returned by the inner evaluator during calibration. Its ascending sort key simplifies to

    (v1 - v2 - ... - vn) - (2 - n)

The third input in the saved program is a division fold over ones at checker returns. It is one for observed candidates. Unobserved candidates score zero. The key gives lower scores to large accumulated intermediate values relative to evaluation count, with a special dependence on the first value. This is an interpretation of the evolved expression, not a supplied feature. Zeroing its value fold reduced AUC to .396. Zeroing its count term left .644.

Seed 91 also used truth results and historical successes. Removing the truth sum reduced its AUC from .732 to .584. Seed 92 used the intermediate-value subtraction fold alone via protected division by zero, which divides by one in CP90.

## Did the right measurements need to follow each equation?

| Seed | Actual AUC | Shuffled among tried | Shuffled at equal trial count | Renumbered calibration |
|---|---:|---:|---:|---:|
| 90 | .756 | .508 | .516 | .747 |
| 91 | .732 | .505 | .506 | .725 |
| 92 | .644 | .492 | .485 | .647 |

Each shuffle moves complete observation rows, preserving incoming positions and the untried set. There are 20 permutations per schedule per control. The equal-count and renumbering tests were follow-ups on frozen programs. Renumbering uses one independently sampled bijection per calibration table, preserving the operation up to isomorphism. Numeric values still matter. The rule is not invariant, and these tests do not establish why it works.

## How the solver learned

1. Run 12 order-4 calibration tasks with a separate permutation for each task. Carry the measurements with each equation into an independently shuffled deployment order. CP91's collector now accepts optional schedules, with unchanged defaults.
2. Generate the vocabulary using four calibration schedules (9200–9203). Keep 40 distinct columns across them. Use separate order-5 jobs to evaluate candidate B programs. Each arm and seed gets 792 evaluations including repeats. The editor maximizes pairwise credit, breaking ties by expression and observation cost.
3. Freeze all six programs before evaluating on orders 6 and 7 with new schedules 9300–9307. Collect only selected returns on the order-4 jobs. No test answers enter the program. The predictor uses one ranking per batch, with stable ties in incoming order.
4. For each job compare every successful equation with every failing equation. Credit one for the right order and half for ties. Pool the pairs within each schedule, then average AUC across schedules. The 275,938 pairs per evaluation schedule share equations and tasks. The fast calculation is checked against explicit pairs on a subset.

The human choices include the observation language, schedule design, selection objective, cost proxy and limits. Training and scoring require exhaustive success labels on separate tasks. CP90 audits positive witnesses independently. The checks and reads above exclude label generation, probe collection, ranking and training. Seed 90 alone monitored about 85,034 returns per calibration schedule. No end-to-end speedup is established. These are archived tasks and a shared equation pool, so transfer to unrelated problems or new equations remains open. The default solver is unchanged.

## Run from the repository root with CPython 3.12

    python3 CP92/run.py --verify
    python3 CP92/check.py --verify
    python3 CP92/solve.py CP90/demo.json --seed 90 --schedule 9400

Omit --verify to regenerate the corresponding output. [results.json](results.json) stores B states, training logs and schedule scores. In editor logs the inherited solved field counts half-pair credits, not jobs. Shuffled rows follow the metrics array. [checks.json](checks.json) stores the follow-up results. The demo accepts CP88 separate jobs and prints cold and learned answers. Null means a bounded miss.
