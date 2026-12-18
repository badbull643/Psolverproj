# CP99 — Learning when to reuse a search policy

The adaptive workspace learned to switch between policies, including switching back to native search. In two mixed runs it solved fewer held-out integer tasks than native or shared search. It retained most of the useful directional transfer in CP98, and still accepted harmful transfers. Adaptive mode is opt-in.

## Run from the repository root

Use CPython 3.12 with NumPy. The small demo exercises checkpointing. Use the campaigns to see policies compete over many decisions.

```sh
python3 psolver.py CP88/demo.json --learning adaptive --horizon 150 --save state.json
python3 psolver.py --state state.json
python3 -m unittest -v CP99.test_router CP98.test_engine
python3 CP88/verify.py
python3 CP99/run.py
python3 CP98/run.py transfer
python3 CP99/audit.py
```

The CP99 runner accepts any subset of `original shuffle transfer controls`. It checks existing output files on rerun. Controls reproduce the CP98 off, isolated and shared grade lists and event digests. The audit also checks the complete live event digest and grades before reporting follow-up outcomes.

## Decision process

1. Each request kind starts in native order. Its own CP98 learner trains only on trials the live engine executed. Every eight local scheduler steps a nonidentity ranker can publish a snapshot of its program, labels, counters and observation folds.
2. Each destination keeps an incumbent and tries the least recently tested available source, including newer local versions and native rollback. No table of source and destination preferences is supplied.
3. The incumbent owns the live answer. One challenger runs from a copy of the pre-decision workspace when there is a choice. The two runs share immutable interned objects. Their queues, finite memory, evidence, numerical learning, sequence history and proof caches evolve separately. Only the live run can update future solver memory. Shadow evidence reaches the router solely through the paired score.
4. A fixed pair competes for four scheduler steps with menus, which can include continuation slices or generated questions. Higher total internal success takes priority, then lower work. Ties keep the incumbent. Work counts finite tests, integer work including reflection, sequence work or proof expansions within a kind. A sequence conjecture or integer fit can succeed internally and fail on hidden values. External grades never enter the router.
5. Replay reconstructs active tournaments and frozen policies from the v2 journal and verifies the CP99 record. Each route logs the source and local step of the policy, the paired scores when tested, and the next incumbent at a batch boundary.

Request kinds, candidate publication, four-step comparisons, challenger scheduling and the score are engineered. PSolver learns the ranking expressions and which versions to deploy. The comparison measures immediate effects. Changes in memory can have longer consequences, and a small winning margin can be noise.

## Mixed campaign

The same 294 external requests from CP98 run in two orders. Shuffle changes the order of finite and integer pairs. These are repeated measurements on the same tasks. The table shows actual search only. The second table shows the extra work of evaluating alternatives.

| Order | Policy | Correct integers / 120 | Wrong integers | Finite tests | Exact forecasts / 12 | Panels resolved / 6 |
|---|---|---:|---:|---:|---:|---:|
| Original | Native | 34 | 3 | 9840 | 3 | 3 |
| Original | CP98 isolated | 40 | 5 | 9376 | 3 | 2 |
| Original | CP98 shared | 38 | 6 | 8804 | 2 | 3 |
| Original | CP99 adaptive | 30 | 3 | 9365 | 3 | 2 |
| Shuffled | Native | 37 | 6 | 9847 | 3 | 3 |
| Shuffled | CP98 isolated | 29 | 8 | 8870 | 3 | 3 |
| Shuffled | CP98 shared | 37 | 5 | 8459 | 3 | 3 |
| Shuffled | CP99 adaptive | 32 | 6 | 9284 | 3 | 3 |

All arms verified 112/120 finite requests and proved all 24 proof requests. Twelve comparisons were deterministic. CP99 predicted 84 and 122 of 245 held panel labels correctly respectively, abstaining on the rest.

| Order | Switches | Native rollbacks | Paired steps | Extra finite tests | Live integer work | Extra integer work |
|---|---:|---:|---:|---:|---:|---:|
| Original | 18 | 3 | 303 | 8157 | 203079 | 181770 |
| Shuffled | 28 | 3 | 300 | 7733 | 193751 | 186126 |

Finite tests include generated children. Integer work here counts direct integer jobs with reflection. Total finite tests including shadows reached 17522 and 17017. The runs took about 17.4 and 19.1 seconds on this host, including workload construction, grading and logging. The separate follow-up audit adds further work.

## Transfer with fixed donors

Each arm replays the same CP98 donor workspace after 24 source requests and processes the last 24 destination requests. Native memory continues to evolve. In CP99 only the choice between native and the frozen donor adapts. All three arms produced identical per-request grades in each direction. Columns count live finite tests or direct integer work excluding 9348 reflection units per integer arm.

| Source | Destination | Native | Always transfer | Adaptive | Correct / 24 |
|---|---|---:|---:|---:|---:|
| Fit | Separation | 2414 | 2270 | 2285 | 18 |
| Separation | Fit | 759 | 888 | 855 | 24 |
| Fit | Integer | 32970 | 32971 | 32970 | 6 |
| Separation | Integer | 32970 | 32971 | 32970 | 6 |
| Integer | Fit | 745 | 745 | 745 | 24 |
| Integer | Separation | 2356 | 2356 | 2356 | 18 |

Fit to separation saved 129 live tests while spending another 2409 on challengers. In reverse, the first four decisions favored the separation policy by eight tests. CP99 adopted it, later rolled back and finally selected it again. The whole trajectory still cost 96 extra live tests versus native.

## Did winning predict future performance?

The independent audit replays each displaced policy on copies of the next four eligible live steps in the same destination. Both alternatives start each step with the same current memory. This estimates immediate effects on the path taken. It cannot reconstruct the entire alternative history. Results are never supplied to the live controller.

| Newly selected source | Wins | Losses | Ties |
|---|---:|---:|---:|
| Different kind | 8 | 14 | 3 |
| Same kind | 6 | 4 | 2 |
| Native rollback | 3 | 3 | 0 |

Three of 46 switches had insufficient subsequent decisions. Among the other 43, only 17 improved the next window. The four-step selection rule provided weak evidence of future applicability. The mixed results and evaluation cost argue against enabling this rule by default.
