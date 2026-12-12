# Shape of a Problem · V76
## Can failure specify which operation to try next?

12 December 2026 · Internal research · [Interactive example](V76_Discovery_Lab.html) · [Proofs](V76_THEOREMS.md) · [Reproduction](README.md) · [Handover](CONTINUE_FROM_V76.md)

**Yes, under a precisely defined condition.** When an attempt to order the inputs fails, the solver can retain two groups that it cannot finish separately using the remaining question. A replacement operation must reverse at least one comparison between those groups. On a two-dimensional grid, that requirement let the solver derive new numerical coefficients directly from its failures.

The main limitation also became clearer. A complete proof on the supplied rows can lead to a poor rule for future inputs. In four cases the first successful plans made 58 errors on 780 additional inputs. A simpler comparison made none. This distinction should guide the next checkpoint.

## 1 · The new step in the researcher's proposal

The starting idea was to identify the necessary information, then try a few elementary operations aimed at supplying it. V75 investigated a fixed language of parity questions. V76 uses ordinary positive integers and permits comparing a coordinate, sum, difference, absolute difference, product, minimum, maximum or remainder to an unknown cutoff. A second question can depend on the reply.

Suppose the first question tests a score against a cutoff. On either side the solver has one ordinary question left. If it finds a group that cannot be solved with that final question, the first question **must split that group**. It can evaluate another proposed operation on just those troublesome inputs. If no cutoff would split all the recorded groups, it can stop evaluating that operation.

This has two consequences. It lets the solver reject many proposed operations using a few examples. It can also tell the solver how far it must change an operation with unknown numerical parameters. Both deductions are proved in the [mathematical note](V76_THEOREMS.md).

## 2 · What was discovered in a concrete case?

The solver received an integer grid from 1 to 7 on both axes and a required answer of 0 or 1 at each point. The generating rule and the names of the quantities were withheld. No opening operation in the fixed menu worked, even when the second question could use another operation from the menu.

The follow-up solver was allowed to seek an ordering x + ry with an unknown slope. Its first failed attempt exposed two groups containing these triples.

| Group | Input points | Required answers |
|---|---|---|
| W | (1,5), (3,5), (3,6) | 1, 0, 1 |
| Z | (1,1), (1,3), (2,3) | 0, 1, 0 |

For each triple, looking only at x leaves a tie with different answers. Looking only at y has the same problem. Neither can be left intact after the first question. For every slope at most −1, the largest score in W stays at or below the smallest in Z. A cutoff cannot split both. The solver therefore skipped all those slopes at once.

Just beyond the boundary, it found a working plan. Give 1 if both **7x − 6y ≤ −11** and **x ≤ 3** hold. All 49 supplied rows pass. The first additional error is at (4,8).

A separate search for one comparison with small integer coefficients found **3x − 2y ≤ −3**. The original fee rule was 2y + 1 ≥ 3x + 4. Rearranging it proves why the simpler formula continues to work. [Expand the grid and compare the rules](V76_Discovery_Lab.html).

The engine constructed the coefficients, cutoff and branch answers. The choice to explore linear combinations, the permitted operations, the failure tests and the input encoding were provided. This is evidence of guided construction within a language. General selection of the language remains open.

## 3 · Capability in the main trial

The [primary protocol](PLAN.md) and generator were fixed before scoring. We ran 324 cases containing 30,240 rows and 320 distinct encoded tables. Each group has 108 related instances. These are designed experiments, with complete finite information and no natural-language interpretation.

| Cases | Raw questions | New operation at root | One derived test anywhere | Derived tests at any node |
|---|---:|---:|---:|---:|
| Designed controls | 32 | 81 | 90 | 90 |
| Integer predicates | 1 | 74 | 74 | 75 |
| Multiple acceptable choices | 31 | 35 | 39 | 63 |
| **All 324** | **64** | **190** | **203** | **228** |

All plans use at most two questions per path. The third column of results is a secondary check allowing the extra operation to appear on a single later branch instead. The rightmost column allows a different derived test at every node. Raw questions can compare one original coordinate to any threshold.

Of the 126 gains from a derived opening test, 108 required a particular operation family from the supplied menu. Removing that family lost every valid root on that case. The indispensable families were multiplication on 30 cases, subtraction on 22, fixed remainders on 17, absolute differences on 17, addition on 16 and variable remainders on six. Another 18 admitted multiple families. Necessity here concerns this grammar and question budget only.

**Where it travelled.** The 73 additional integer predicate cases included numerical comparisons, products and six divisibility cases. The latter explicitly had variable remainder available. With the same budget V75-style alternative-answer tasks gained just four successes from changing the first question alone. They gained 32 over raw questions when derived questions were available at any node. The location of the operation mattered.

## 4 · What did the construction cost?

The primary comparison was negative. Full conflict learning tested 78% fewer root cutoffs than binary search but still evaluated all 600,331 requested scalar values. The extra work to maintain conflicts consumed the saving.

| Main method, same language | Root cutoffs tried | All 324 ms | Common 190 ms | All with shared compilation ms |
|---|---:|---:|---:|---:|
| Packed child scan | 27,789 | 414.41 | 112.60 | — |
| Exhaustive cutoffs with packed child candidates | 27,789 | 289.56 | 98.42 | 177.27 |
| Binary search | 11,570 | 233.24 | 76.01 | 115.35 |
| Learn only from failures of answer coverage | 6,364 | 240.03 | 77.84 | — |
| Learn from all child failures | 2,496 | 234.70 | 76.24 | 121.06 |

These are median group totals over three rotations. Each positive plan was checked on every supplied row. In the full learning arm, 2,338 checked conflicts excluded 3,348 feature attempts before trying a cutoff. Existing costs include generation of feature values, cutoff masks, failed candidates, verification and trace construction. The raw data generator took 27.99 ms once. Plans for the 190 common successes used 344 original readings across worst paths, compared with 457 for lookup. Direct unrestricted lookup solved all 324 tasks in 3.35 ms. Its input and depth budget differ.

### A change prompted by that loss

The revised solver evaluates a proposed operation first on the conflict rows and computes the remaining values only if the operation survives. On the original data the value count fell to 220,291. A separate rerun took 158.88 ms versus 223.45 ms for binary search. This revised method was informed by the scores.

We then fixed [120 new, larger cases](CONFIRM.md) before testing the change. These included 117 distinct tables and 35,160 rows. All three methods resolved exactly 24 cases. The other 96 had no plan under the main restrictions. All 360 solver records were independently checked.

| Fresh trial | Own setup per task, all 120 ms | Same 24 successes ms | Shared compilation, all 120 ms |
|---|---:|---:|---:|
| Binary search | 328.56 | 21.72 | 138.39 |
| Full conflict learning | 322.67 | 22.95 | 133.35 |
| Conflict rows first | 183.17 | 22.52 | Use the compiled full learner |

The revised approach used 267,979 scalar evaluations versus 966,552. It saved about 44% of total time against binary search when each case paid for its setup. The gain was concentrated in rejecting impossible tasks and was much larger in three dimensions. Binary search was slightly faster on successes. When tasks shared the same inputs, ordinary compilation with reuse outperformed rebuilding lazily. Compilation is charged once per grid. This comparison does not establish that a hybrid cache of partial columns would lose.

## 5 · Going beyond the operation menu

In a separate exploratory trial on all 162 original two-coordinate tasks, the first question could use **any real linear combination** of the two inputs. The solver generated coefficients from failure inequalities. Conventional enumeration swept every distinct order boundary in increasing order. An independent implementation used different representatives of the intervals and checked all 985 exclusion certificates.

| Method | Orders examined | Cutoffs tried | All 162 ms | Same 92 successes ms |
|---|---:|---:|---:|---:|
| Conventional order sweep | 5,256 | 31,440 | 216.41 | 60.49 |
| Jump using failed groups | 1,061 | 6,042 | 74.37 | 34.26 |

When orders were cached and the first generation charged, median totals were 146.70 ms for the sweep, 127.01 ms for a conventional order favouring smaller representative coefficients, and 67.15 ms for failure-based jumps. The jump solver examined 41,548 cross-group pairs. Coefficients in its recorded failures reached absolute value 71. All calculations used exact integers and fractions.

Linear combinations and the original menu have different strengths. Both solved 85 cases, the original root menu alone solved 28, linear combinations alone solved seven, and neither solved 42. Of the seven, three could already be addressed by richer child questions. The other four were fee cases that defeated even the full two-level menu.

### Does the discovered rule continue to work?

The four fee cases were selected after observing that advantage. We kept their parameters fixed, doubled each coordinate range and tested only previously unseen grid points. This is a targeted stress test, not a separate estimate of generalisation.

| Case | New rows | First plan errors | Small single comparison errors |
|---|---:|---:|---:|
| integer_fee_2_7_0 | 147 | 21 | 0 |
| integer_fee_2_7_2 | 147 | 24 | 0 |
| integer_fee_2_9_0 | 243 | 8 | 0 |
| integer_fee_2_9_2 | 243 | 5 | 0 |
| **Total** | **780** | **58** | **0** |

The smaller formulas were searched for separately, fitting only the initial rows. Each coincides algebraically with the fee specification once its coordinate and label permutations are undone. These cases were generated by small integer inequalities, so the comparator has a favourable inductive bias. The result gives no general theorem that the shortest formula is right.

## 6 · Decision

Keep the failure interval as a reusable test for ordered representations. Keep binary search as the strong conventional comparator and separate first-time evaluation from shared compilation. Use the two-dimensional coefficient solver as a restricted exact construction tool. Preserve its extrapolation failures.

**V77 should investigate how to choose a distinguishing example when several formulas fit everything seen.** The next question is what information would justify preferring the simpler law, and when the defensible result is ambiguity. Use mixed families where the smallest coefficients can also mislead. See the [handover](CONTINUE_FROM_V76.md). The full V75 archive, its negative results and the unchanged guide remain included. Qwen stays paused and the human pilot remains separate.
