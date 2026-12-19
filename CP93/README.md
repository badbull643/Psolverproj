# CP93 | When is collecting observations worth the work?

The learned program budgets by expected reuse. It saves work on medium batches. We found no evidence that reacting to individual calibration histories improved the decision.

## Follow-up with a wider search

Each row averages 24 new schedules (9800–9823). Each schedule reorders calibration and deployment independently. Costs are estimated logical units per verified solution. Lower is better. K is the number of calibration tasks executed out of 12.

| Expected jobs | K | Learned | Skip | All 12 | Fixed K chosen on training data | Learned coverage |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0 | 5,974 | 5,970 | 41,705 | 5,970 | 81.1% |
| 17 | 0 | 5,971 | 5,970 | 14,788 | 5,970 | 81.1% |
| 49 | 0 | 5,971 | 5,970 | 7,463 | 5,970 | 81.1% |
| 85 | 3 | 4,955 | 5,970 | 5,815 | 4,955 | 88.2% |
| 175 | 3 | 4,462 | 5,970 | 4,662 | 4,461 | 88.2% |
| 500 | 3 | 4,159 | 5,970 | 3,953 | 4,179 | 88.2% |
| 811 | 4 | 4,101 | 5,970 | 3,807 | 4,101 | 89.1% |

These batch sizes model reuse of one ranking. They scale the observed search work and successes on 36 archived jobs. They are not additional jobs or independent samples. A decision to skip keeps the incoming randomized order. Each deployment job still has 96 checks from CP92's 473 candidates.

The evolved expression tests whether jobs exceeds the maximum of 64 and a term involving the number of tasks completed, a remainder operation, cumulative reads and checks on the last task. See the last history entry in [expanded.json](expanded.json) for the exact expression. The initial threshold came from program search. Once collection started, the apparent dependence on prior measurements made no difference across schedules at the tested sizes. Rotating the selected stopping lengths across schedules left costs unchanged. At 500 and 811 jobs, collecting all 12 was cheaper than the learned policy.

## What ran, in order

1. [run.py](run.py) freezes the CP92 predictor with the best training AUC (seed 90). Its three observers remain bundled. A B program decides before the first calibration task and after each completed task whether to continue. Positive means continue. I supplied the anticipated job count, completed task count, cumulative checks, reads and fold updates, and checks and reads on the last task. No target answers enter the decision. CP91 gained an optional callback to stop collection. CP91 and CP92 replay with their prior defaults.
2. CP90's editor evaluated 792 policies per seed on 16 schedules (9500–9515). Calibration uses the 12 order-4 tasks. Selection uses the separate 12 order-5 tasks. The objective minimizes the mean work per solution across batch sizes. On the original six sizes, seed 91 won with a remainder expression. On schedules 9600–9623 it chose 0, 0, 0, 3, 9 and 12 tasks for 1, 12, 36, 108, 324 and 972 jobs. The other two seeds always skipped. [Results](results.json) and [prefix measurements](curves.json) preserve these runs.
3. [transfer.py](transfer.py) tested intermediate sizes on schedules 9700–9723. The first rule spent 26,036 units per solution for five jobs versus 6,130 for skipping. Retraining with 21 varied sizes and powers of two as constants produced three always-skip policies. This follow-up also checks that live early stops reproduce the corresponding measured prefixes. [Transfer results](transfer.json)
4. [expand.py](expand.py) kept the varied training sizes and constants. It tried every atom and every single binary operation over those atoms, then six rounds of CP90 graft edits on the 12 best distinct stopping patterns. The editor was fixed for this wider search. It tested 6,736 distinct programs yielding 554 training behaviors. The table above uses that search's training winner. This was a follow-up prompted by the earlier failures, with fresh schedules on the same archived tasks.

## Accounting

One unit each for a candidate check, table read, scalar fold update or decision expression node evaluated. Ranking once costs the pool length times the sum of expression size and pool length bit length. Every calibration step pays for its checks, reads and observer updates. Ranking is charged once at the chosen stopping point, zero when skipped. The evaluator precomputes all stopping points to compare policies. The live command collects only the chosen prefix.

For a horizon H, pool setup charges plus H times mean deployment work, then divide by H times the solved fraction. The numerator includes failed searches. The comparison excludes discovering the programs, generating the pool, interpreter overhead, independent auditing and other host costs. It does not demonstrate a wall-clock speedup. The fixed baseline chooses the best K from 0–12 separately for each horizon using training data only. All fixed curves are saved.

## Run from the repository root with CPython 3.12

    python3 CP93/run.py --verify
    python3 CP93/transfer.py --verify
    python3 CP93/expand.py --verify
    python3 CP93/solve.py CP90/demo.json --jobs 175 --schedule 9900

Omit --verify to regenerate each result in order. The demo accepts CP88 separate requests and defaults to the expanded policy. Use --policy original or --policy varied for earlier winners. The optional --jobs value forecasts total reuse including submitted jobs. It does not create extra requests or persist a ranking between calls. Without it the submitted count is used. A null equation is a bounded miss. PSolver's default entry point is unchanged.
