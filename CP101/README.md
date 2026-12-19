# CP101 — Following the effects of a policy change

CP101 asks two questions. Does changing one real deployment decision change what the engine learns later? Can the engine discover which early differences predict those later consequences?

## Reproduce

Use CPython 3.12 and NumPy from the repository root.

```sh
python3 CP101/run.py
python3 CP101/discover.py
python3 CP101/audit.py
python3 -m unittest -v test_psolver CP98.test_engine CP99.test_router CP100.test_predictive CP101.test_branches
```

The first command runs all three orders. It also accepts individual names such as `original`, `shuffle` and `remix`. Each command verifies any existing reports before returning. For new requests, pass two JSON arrays in the standard PSolver request format.

```sh
python3 CP101/probe.py initial.json --choice 1 --later later.json
```

The initial stream must reach the chosen CP100 tournament decision. The probe applies the opposite choice in a second workspace, drains both queues and prints its forecast before opening the optional later file. Positive means more of the named quantity on the alternative path. Negative means less. Zero means no predicted change. These are directional forecasts, not recommendations. The saved programs were trained on mixed workloads, so other streams are exploratory.

## How the histories split

The experiment runs the full CP100 predictive workspace on 294 requests in each of three orders. Each of six blocks submits a panel, drains generated work and then submits 48 other jobs. Starting at decision one, it samples every fifth completed tournament with a subsequent block available, regardless of acceptance, destination, score or outcome.

Each intervention copies the queue, native memories, local policy banks, frozen policies, expression search state, pending comparisons, random generator and evidence history. Interned immutable B values are shared. The other workspace takes the rejected option once. It also reverses the pending comparison so that both paths keep scoring the same two policies with their original orientation. Both paths then choose future policies independently. A branch is an experimental intervention and cannot be restored as a standard CP100 checkpoint.

Early observations cover the remaining work in the current block. If the intervention occurs during the panel, the branch also receives the subsequent bulk submission. Both queues must drain with identical ordered external requests at both measurement boundaries. Generated jobs may differ. The unmodified live event digest must match the corresponding CP100 run exactly.

The later window covers the entire next block of 49 requests. Each side uses its own learning history throughout. A parallel control disables the routing and evaluation layers on both sides at the block boundary while preserving their separate native solver memories. Native learning continues. A difference that survives this control can be carried by the native workspace even without further deployment of the learned policies.

## What the engine discovers

The observer flattens numeric event counters and status frequencies by request kind. It also collects learning activity from each bank. The route record, hidden grades and answers are excluded. Each input and output is the alternative total minus the live total within its own window. Zero differences are omitted from storage.

The system treats every varying later field in the first order as a possible prediction target. CP90's expression editor combines early fields, tries both polarities and learns the direction of each later difference. Shorter expressions win ties. The program search uses three generations, eight parents and eight mutation attempts per parent. It searches for relationships across kinds as well as within a kind.

Original order supplies training. A program must beat the training majority class in training and beat both that constant and no change in the shuffled order. Models are frozen before the remix evaluation. Predictions use only early fields. The separate audit compares with repeating the sign of the same field's early difference. It grades task outcomes independently, including hidden integer answers and sequence forecasts.

The fixed objective is predictability. No policy benefit, penalty, preferred memory update or named consequence is built into selection. The observation channels, intervention schedule, windows, program language and validation rule are engineered. CP101 runs as an observer and leaves deployment with CP100. A predictable effect need not be desirable.

## Interpretation limits

The three orders reuse tasks. Several interventions share the same subsequent block. Metrics such as candidate tests and reads are correlated. Counts are descriptive, not independent trials. Effects may be delayed, may cancel in aggregate or may arise because an earlier policy remains active. The observation horizon is one subsequent block. The extra branches and memory controls incur real computation and do not establish an efficiency improvement.

## Results

All three live event digests matched CP100. There were 12 sampled decisions in original order and 13 each in shuffle and remix. All 38 interventions passed both request-history checks.

| Difference in the following 49 requests | Pairs out of 38 |
|---|---:|
| Any measured activity or status | 34 |
| Policy change or class revision counts | 24 |
| Those learning counts in a different problem kind | 12 |
| At least one task grade | 9 |
| Number of correct held-out integer tasks | 8 |
| Correct integer count after a decision in another kind | 3 |

In the eight comparisons with integer count changes, taking the opposite decision helped three times and hurt five times. For example, at step 169 in remix, changing the separation policy from fit@8 to integer@40 led to one more correct integer solution. The advantage disappeared in the native memory control.

With routing disabled for the later window, 15 pairs still differed in work, four in at least one grade and three in the number of correct integer solutions. At step 39 in original order, substituting integer@8 for native search resulted in five fewer correct integers in the full comparison and three fewer with routing removed. The same intervention reduced the number of correctly predicted panel labels by 38 in both comparisons. The number of correct labels includes the effect of abstaining. The control isolates carryover through native workspace state but does not identify a specific causal memory entry.

### Prediction

The search evaluated 13,023 distinct expressions over 61 early fields for 87 possible later effects. It retained 25 programs. None targeting the counts of policy changes or class revisions survived selection. In the 13 remix comparisons these programs made 325 directional forecasts.

| Forecast | Correct including unchanged | Correct direction among 124 actual changes |
|---|---:|---:|
| Always unchanged | 201 | 0 |
| Learned programs | 206 | 26 |
| Repeat the early direction | 234 | 39 |

One learned expression predicted the direction of later fitting cell use by negating the sign of the sum of two early differences, reordered fitting menus and separation menus whose first choice changed. It scored 10/13 versus 9/13 for repetition. The predictor of verified integer fits scored 9/13, including zero correct directions on actual changes. These examples illustrate why a local relationship does not establish general predictive ability.

The changes have measurable consequences for subsequent learning and answers. The discovered rules failed to beat persistence overall. The next decision to automate remains open.

### Report guide

* The order files contain early and later differences, both sets of external grades and the digest of each alternate run. The corresponding memory files hold the native-only comparisons.
* [model.json](model.json) records the selected B programs and validation results. [forecasts.json](forecasts.json) holds the frozen remix forecasts, in intervention order.
* [results.json](results.json) compares each program with its training constant and records external grade differences. [audit.json](audit.json) contains the aggregate comparisons and per-intervention baseline scores.
