# CP100 — Learning how to evaluate a proposed change

CP100 synthesizes scoring programs from delayed evidence. It improved some full-engine outcomes, but it did **not** reliably predict future winners. In a direct comparison on the same decisions it selected the better policy 59 times out of 115. CP99 did so 65 times. Predictive mode remains opt-in.

## Run from the repository root

Use CPython 3.12 with NumPy. A small run can finish before the first training example arrives. Use the full campaigns to see the evaluator evolve.

```sh
python3 psolver.py CP88/demo.json --learning predictive --horizon 150 --save state.json
python3 psolver.py --state state.json
python3 CP100/run.py
python3 CP100/controls.py
python3 -m unittest -v test_psolver CP98.test_engine CP99.test_router CP100.test_predictive
```

The runner accepts subsets such as `live_original audit_original`. Existing reports must reproduce byte for byte. Controls repeat the native runs and verify the first two event digests against CP98. Each audit checks CP99's live event digest and hidden grades. Tests also cross-check promoted policies and subsequent outcomes with CP99's earlier audit.

## What is learned

CP99 still supplies the challengers, local learners and four-step decision cadence. Each destination compares a frozen incumbent with a frozen challenger on copies of the same starting state. The evaluator starts with a constant zero expression. When it has no preference the incumbent stays.

At each decision a shared evaluator scores both sides. CP90's expression editor searches arithmetic and comparison programs. It can select the direction of preference, single observations, combinations, and different lengths of history. For example, the first composite in the original live run multiplied the source's success count over up to eight observations by the version's work over up to two. It preferred the larger product. That rule was subsequently replaced.

For each prediction, the record freezes the expression, sign, decision, training count and step. The two policies then compete over the next four eligible steps of that kind. The live one produces the actual answer. The other is replayed on a fresh copy of the same pre-step state. This covers rejected changes too. On the fourth subsequent observation the example can inform a new decision. The earlier prediction remains fixed. Checkpoint replay reconstructs pending comparisons, observation history, generator state and programs from the event stream.

## Fixed assumptions

* The learning signal is Pareto dominance over the subsequent window. More internally successful steps at no greater work, or lower work without losing successes, establishes a preference. Ties and conflicting objectives supply no label. There is no hand-selected conversion between work and solves.
* The system inherits CP99's internal success and domain work measures. A fitted integer program and a sequence conjecture can later fail hidden checks. External grades are used only by the harness.
* Inputs are source and version history within the destination, local and native flags, program size, success, work and menu counts including order changes. The available reductions are sums, minima and maxima over suffixes up to 1, 2, 4, 8 or 16 observations for sources and up to 4 for versions. Both observations count when two versions share a source.
* The search retains up to 64 decisive comparisons. Each update evaluates single fields and three generations of mutations with eight parents and six attempts per parent. Signed agreement rewards correct preferences and penalizes incorrect ones. Shorter expressions break ties. The score and feedback horizon are design choices. PSolver does not invent its ultimate objective or decide when to stop gathering evidence.
* Each follow-up tests immediate performance along the live memory trajectory. It does not simulate two independent future histories.

## Same decisions, different evaluators

Each order starts fresh. Each uses the same 294 external requests across eight kinds. Original and shuffle come from CP98. Remix starts with the original blocks and shuffles requests inside each block with seed 100203. These are different orders of the same tasks, so the counts below are descriptive.

In audit mode CP99 retains control. Both selectors face identical alternatives, evidence and future outcomes. Keep means always retaining the incumbent at each comparison along that trajectory.

| Order | Decisive | CP100 correct | CP99 correct | Keep correct |
|---|---:|---:|---:|---:|
| Original | 41 | 18 | 24 | 25 |
| Shuffle | 38 | 20 | 18 | 19 |
| Remix | 36 | 21 | 23 | 20 |
| Total | 115 | 59 | 65 | 64 |

There were also 81 ties, seven conflicting outcomes and 18 incomplete follow-ups. On 31 decisive comparisons the learned scores were equal. Keeping the incumbent was correct on 16 of those. Among 84 explicit directional predictions, 43 were correct. Only 17 of 39 proposed adoptions on decisive comparisons were beneficial.

## Full engine with CP100 in control

External integer grades use withheld values. Each run has 120 integer tasks. Wrong counts predictions that fit the visible examples but failed withheld checks. The remaining requests produced no program.

| Order | Native correct | CP99 correct | CP100 correct | CP100 wrong | CP100 switches |
|---|---:|---:|---:|---:|---:|
| Original | 34 | 30 | 43 | 5 | 27 |
| Shuffle | 37 | 32 | 38 | 6 | 22 |
| Remix | 42 | 42 | 42 | 5 | 13 |

Relative to native, CP100 gained nine correct integer tasks in original order and one after shuffling, with no losses of previously correct integer tasks. Original-order wrong predictions rose from three to five. All three CP100 runs verified 112 of 120 finite requests, proved 24 of 24 proof requests, forecast three of 12 sequences exactly and correctly predicted 122 of 245 hidden panel labels, abstaining on the rest. The 12 comparisons are deterministic.

Once CP100 acts, choices alter later search and memory. On its own 116 decisive comparisons the learned policy chose correctly 56 times. Always keeping the incumbent would have been correct on 60 of those same comparisons. This local comparison cannot predict a whole campaign under a different policy.

## Cost

| Order | Native finite tests | CP100 live finite tests | Extra finite tests | CP100 live integer work | Extra integer work |
|---|---:|---:|---:|---:|---:|
| Original | 9840 | 9273 | 15581 | 207501 | 369435 |
| Shuffle | 9847 | 9850 | 17227 | 195099 | 367805 |
| Remix | 9823 | 9644 | 16024 | 199811 | 381859 |

Extra work includes challenger and follow-up runs. Finite tests include panel-generated children. Integer work includes reflection on direct integer requests. These counters exclude evaluator synthesis and bookkeeping. There is no overall efficiency gain.

Each JSON report contains a chronological prediction list with paired future observations, grades and work. Positive target means the challenger dominated. Zero means tie, null means conflict, and a missing target means the window never completed. The summary's adopted win/loss/tie counts retain CP99's coverage-first convention for backward comparison. The decisive counts above use only dominance.
