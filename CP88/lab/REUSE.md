# PSolver | Deciding when to reuse experience

## Decision

Keep direct replay of verified observations as an experimental first pass with ordinary search available. Do not promote either learned editor selector. The fitted selector chose fresh search on all 133 new requests, including 32 where the saved program would have been cheaper in equation comparisons. Replay of the individual equations worked well here, but the test families overlap substantially with the problems that generated those equations.

## Hand trace from the archive

Each request gives two operation tables that the starting grammar cannot distinguish. A solution supplies an equation that holds universally on one table and fails on the other. It does not prove that the equation characterizes the target label on an entire domain. The CP85 B comparison operator compares two execution receipts for the same request. Each contains the actual tables, generator, strategy name, outcome, comparison count, program and returned equation, including failed results. The outer experience B object stores the comparison and which route won. The host ranks a solution above a miss, then prefers fewer comparisons.

| Four-element archive, zero-based | Start fresh | Saved program then fallback | Observation |
|---|---:|---:|---|
| C1 request 0 | 259 | 380 | The saved grammar tried 121 equations without separating the pair. |
| C1 request 5 | 42 | 44 | The saved program succeeded, slightly later than fresh search. |
| Commuting request 0 | 23 | 10 | The saved program found x = F(x,F(y,x)) early. |
| Commuting request 2 | 393 | 514 | The same saved grammar failed before fallback. |

For example, the third request involves table indices 1 and 9. The old grammar produced the equation x = F(x,F(y,x)) by changing which argument can be nested. On the new input pair, testing this equation already yields a two-bit observation. If exactly one table satisfies it, the equation itself answers the request. Reconstructing the grammar to find it again is unnecessary. This motivated the separate direct-replay arm.

## Existing machinery and supplied decisions

The source data are editor_holdout.json and the original order only in editor_adapt.json. The 112 paired observations become reuse_history.json, a single portable B graph. CP85 unify, selectors and fill run through compare_b.compare. They record shared structure and differences. Route choice reads fields of the two receipts. The anti-unified skeleton is not used as a new routing rule. The CP86 contrast tree, choice and decision functions in reuse_tree.py are copied from the local integrated archive fa301d8 with adapters for questions and observations. Here the two outcome flags in its training rows indicate strict route wins after taking costs into account. Human choices include the cost unit, question vocabulary, depth three, frequency ranking and fallback. Python still interprets these objects and schedules tests.

The cheap tree may inspect initial equation verdicts or the two-point profiles from blindspot.py. The expanded tree can also test the ten distinct successful equations in the archive. It learns one question, x = F(x,F(y,x)), and chooses the saved program only for truth code 2 (false on the first table and true on the second). The cheap tree always chooses fresh. The frequency arm tests all ten in order of how often they appeared in both arms of training. It independently checks each answer on the actual input. This is a supplied reuse policy. The engine did not invent that policy.

Training totals were 19,797 comparisons fresh and 26,759 saved-first. Saved was cheaper four times. There were two ties. Perfect hindsight on the two routes costs 19,745. The expanded tree reproduces this on training but pays 112 extra probes, making 19,857 before other overhead. Tree fitting separately used 2,128 equation probes, 221,404 table reads, 18,272 profile reads and 8,480 contrast comparisons. These counts exclude the historical campaigns and conversion to B. Saturated training accuracy would still be a loss on this unit.

## Prospective panel

The model was frozen after fitting and before six-element evaluation. Four seeds yielded 85 distinct unordered pairs after deduplication. All arose from minimum operations and single-entry perturbations. Uniform conservative and mixed panels gave no conflicting requests within starting-equation groups. 64 pairs were attributed to C1 and 21 to commuting, with C1 first for overlaps. The first launcher hit an adapter error before measuring any route. The correction provided the two tables by index for independent verification. No model change.

| Policy | Route or replay checks | Subsequent search | Total pair checks | Table reads |
|---|---:|---:|---:|---:|
| Fresh | 0 | 25,239 | 25,239 | 1,077,905 |
| Saved then fallback | 0 | 28,356 | 28,356 | 1,180,660 |
| Recent successes | 0 | 14,545 | 14,545 | 905,945 |
| Cheap profile tree | 0 | 25,239 | 25,239 | 1,104,425 |
| Expanded tree | 85 | 25,239 | 25,324 | 1,078,597 |
| Single learned probe as answer | 85 | 25,239 | 25,324 | 1,078,597 |
| Ten equations then fallback | 319 | 0 | 319 | 105,728 |

All solved 85. The cheap tree made 85 profile queries, counted separately from equation checks. Saved-first never strictly beat fresh on this panel. The ten-equation list used just four entries as final answers. One of the entries is literally the commuting objective. In a post hoc check removing that entry and associativity globally, replay alone solved 71, with the remaining 14 solved by search. Total comparisons rose to 17,133 and reads to 815,797. This is an important limitation on generalisation. The same equations recur across these families.

## Exploratory follow-up

After two planned panels gave no requests, 323 six-element tables were constructed from relabelled addition, rectangular bands, modular subtraction and perturbations. The C1 and medial-law objectives yielded 48 distinct pairs, all attributed to C1 after deduplication. There is no separate evidence for transfer to medial-law requests. All methods solved every pair.

| Policy | Checks including choice | Reads |
|---|---:|---:|
| Fresh | 2,268 | 33,684 |
| Saved first | 1,504 | 29,048 |
| Recent | 1,504 | 29,048 |
| Expanded tree | 2,316 | 35,012 |
| Ten equations | 160 | 36,232 |

The stored program wins on 32 pairs here. The selector missed every one. Direct replay makes fewer comparisons but reads more table entries than either fixed route. With both overlapping laws removed it solved all 48 at 144 checks and 34,904 reads.

## Accounting and reproducibility

One pair check asks whether one universal equation separates two tables. Exhaustive assignments stop on the first counterexample per table. Within a request the route and solver share cached truth values. Repeated pair checks count again but memoized reads do not. New policy arms have separate caches and B arenas. Profile costs charge a full first scan even on early exit. Branch comparisons, generated equation counts and editor instructions are separate fields in the JSON. A comparison and a cell read are not interchangeable. Shared request generation, archive acquisition, model loading and final audit are excluded from these decision-work totals. Elapsed route times printed during each run include candidate construction, selection and solving, depend on the machine and are excluded from deterministic output. No end-to-end speed claim.

Python 3.12, standard library. Run python3 reuse_lab.py, python3 reuse_test.py, python3 reuse_extra.py and python3 reuse_audit.py in order. They check the supplied deterministic outputs. USE_PROTOCOL.md is the initial scope. The last script rebuilds the B comparisons and checks each returned law against a second interpreter. Earlier standalone suites are retained. This checkpoint makes tasks, receipts, failures, history, equations, programs and policy trees comparable B objects. It does not turn the complete host runtime or budget policy into editable B operations. The integrated engine and GitHub remain unchanged.
