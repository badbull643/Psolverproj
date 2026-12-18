# CP98 — Online search policies in the full PSolver workspace

PSolver can change its search policy during real requests and use that policy on a different kind of problem. The benefit depends on direction and order. Sharing helped some tasks, hurt others and added runtime. Learning stays opt-in.

## Run

Use CPython 3.12 with NumPy from the repository root.

```sh
python3 psolver.py CP88/demo.json --learning shared --horizon 150 --steps 8 --save part.json
python3 psolver.py --state part.json --save complete.json
python3 -m unittest -v CP98.test_engine
python3 CP88/verify.py
python3 CP98/run.py
```

The last command regenerates all nine reports in memory and checks their bytes when the files exist. Pass names such as `shared_original` or `transfer` to run a subset. The reports include per-kind grades in submission order, event digests and policy histories. Timing is separate. A v2 checkpoint includes the controls, choices, observed trials and policies. Restore reconstructs the controller by replaying submissions and scheduler steps and rejects mismatches. The default off mode keeps v1 checkpoints. Use the same code and checkpoint dependencies for replay.

## What changes during a run

All arms use CP88's shared finite memory and CP86's rules and policy together. They keep native search limits, proof checks, reflection and memory. CP98 gets to reorder choices in bounded groups of up to 64. It cannot certify a solution, change a verifier or see the external grades.

* Fit and separation expose retrieved terms and generated candidates. Panels can create separation jobs and call integer synthesis.
* Integer search exposes partner programs during expansion. Internal reflection retains its own search. Sequence search exposes generator order and keeps the native shadow checks.
* Equality exposes rewrite rule order with stable proof indices. Relation search exposes fact order after the proof cache. Comparison has no search decision.
* CP95 probes and CP96's saved partition and scheduling expressions give candidate classes and an alternative rank. CP97's saved gate and revision program can reassign observed members using cumulative trials, hits and reads.
* CP91 monitors finite checker returns for the saved CP92 predictor. CP93 controls the optional calibration period using the anticipated request count. During calibration CP98 also folds numeric trial receipts across domains. Ordinary counters continue afterwards.
* Every eight scheduler steps per bank, CP90's self-applicable editor and CP94's saved graft expressions propose ranking programs. Single input fields also compete. CP92 pair credit rewards ordering observed winners before observed non-winners on the latest 48 informative menus. Smaller expressions break ties. New programs affect later steps.

The hooks, observation vocabulary, credit assignment, update frequency and caps are engineered. No per-family winner or improvement formula is supplied. An integer hit means a partner yielded a direct solution, a sequence hit means a generator fit the prefix, and a proof hit reflects use in a successful proof or fact subset. These proxies can miss useful intermediate work. A search that stops at success also leaves biased observations. Proposal scores do not measure total runtime or future correctness. The saved components are reused, with online edits to rankers, editors and class memberships. This is bounded policy learning.

## Mixed runs

Each run serves 294 external requests. CP89 supplies 60 fits, 60 separations, 120 integer tasks and six panels. The harness adds 12 CP85 exam sequences with five hidden values each and 12 variants each of equality, relation and comparison. Shuffle permutes the 120 paired finite and integer jobs with seed 801. Other requests stay fixed. Earlier checkpoints used the same separation corpus. The two orders are repeated measurements on the same tasks.

Off keeps native search. Frozen uses CP96's fixed schedule. Isolated learns per request kind. Shared learns in one bank. The latter two also differ in how often each kind encounters an update. Finite tests include panel-generated child steps. Integer correct and wrong use external targets, with the remaining requests unsolved. Integer work includes reflection. The work columns exclude CP98 overhead and use different units.

| Order | Mode | Correct integers | Wrong integers | Integer work | Finite tests | Exact forecasts | Seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Original | Off | 34 | 3 | 204598 | 9840 | 3 | 10.68 |
| Original | Frozen | 29 | 3 | 200385 | 8517 | 3 | 11.80 |
| Original | Isolated | 40 | 5 | 206958 | 9376 | 3 | 14.73 |
| Original | Shared | 38 | 6 | 204335 | 8804 | 2 | 15.07 |
| Shuffle | Off | 37 | 6 | 196779 | 9847 | 3 | 11.22 |
| Shuffle | Frozen | 33 | 6 | 192978 | 8745 | 3 | 12.09 |
| Shuffle | Isolated | 29 | 8 | 192704 | 8870 | 3 | 12.85 |
| Shuffle | Shared | 37 | 5 | 197099 | 8459 | 3 | 13.51 |

Seconds are single wall-clock observations from a sequential run with CPython 3.12.16 and NumPy 2.3.5, including workload construction, grading and reporting. They are approximate. All modes verified 112/120 finite jobs and proved all 24 proof requests. The 12 comparisons were deterministic. Off and shared both resolved three of six panels, correctly predicting 122 of 245 held labels and abstaining on the rest. Isolated in original order resolved two panels and covered 84 labels.

In original order shared changed its ranker 32 times and reassigned classes on 31 updates. Its first change at tick 16 picked the class key. At tick 32 it selected integer division of accumulated reads by position under CP90 arithmetic. It gained nine correct integers and lost five relative to off. After shuffling it gained three and lost three. Neither order gave a runtime win.

## Directional transfer

For each source we ran 24 requests, saved the workspace and replayed the same checkpoint into two forks. One retained CP98 and the other received a fresh CP98 bank with native order. Both kept all native memory and stopped CP98 feedback during the final 24 requests of the destination kind. Native learning continued in both. Work below counts finite tests or integer search units. Integer reflection added 9348 units on both sides.

| Source | Destination | Fresh | Retained | Correct in each |
|---|---|---:|---:|---:|
| Fit | Separation | 2414 | 2270 | 18 |
| Separation | Fit | 759 | 888 | 24 |
| Fit | Integer | 32970 | 32971 | 6 |
| Separation | Integer | 32970 | 32971 | 6 |
| Integer | Fit | 745 | 745 | 24 |
| Integer | Separation | 2356 | 2356 | 18 |

The fit-to-separation saving was 6.0% in candidate tests, with cell reads dropping only from 256252 to 255103. Reverse transfer cost 17.0% more tests. The evidence supports selective transfer and also shows why unconditional sharing can hurt.
