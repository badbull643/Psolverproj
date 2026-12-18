# PSolver CP84 — persistent mathematical discovery

One campaign started with 67 integer prefixes and no learned programs. It found **63 models**. A second interpreter checked each against the original mathematical constructor through index 80. It covered all 37 historical tasks, including CP83's five misses, all 20 follow-up tasks and six of ten additional probes. PSolver received nine observations per historical task and twelve per later task. No domain names, constructors or future values entered search.

The result is exploratory. The language was extended after seeing CP83's failures and again after seeing CP84 miss integer partitions. The 67-task run measures coverage and joint learning. It is not a blind transfer score.

## A discovery that depended on another discovery

PSolver learned a filter that adds indices giving zero remainder when the input is divided by the index. This recovered the sum of positive divisors, σ. Later it searched for ways to combine a previously learned sequence with the history of a new one. For the partition sequence it selected the divisor-sum program, reversed the history, multiplied corresponding terms, summed the products and divided by the current index. With the observed seed p(0) = 1 the result was

    p(n) = (1/n) Σ[k=1..n] σ(k) p(n−k).

The reference generator counts partitions by updating a table of totals. The discovered predictor uses a different algorithm. No partition recurrence or named divisor-sum function appears in the solver. I supplied the operation of combining two streams after seeing the partition failure. This is a rediscovery within a deliberately expanded search space. It makes no claim of mathematical novelty.

In all three task orders, a separate search restricted to the 37 historical models also selected the divisor-sum program. Removing just that source left the partition prefix unsolved by this mechanism in all three runs. The control establishes dependence within this search space. It cannot establish that every solution needs that program.

## What the solver controls

- **Direction and resources.** Each problem has pending experiments. The controller ranks them by search level and observed fits per charged work, with a prior for untried actions. After a miss, a more expensive search in that family becomes eligible alongside other representations. Reuse takes precedence. Stream combinations are tried after the ordinary options run out. There is no fixed generation count in the campaign.
- **Representations.** From CP83 it inherits synthesized reversible arithmetic coordinates and nested folds. It can deepen residual transformations until four data points remain. A new enumerator searches index and lag expressions, varying the number of prior observations stored. Another enumerates integer expressions for a filter and mapped value over a variable range, then chooses a reduction. Candidate programs must reconstruct the whole prefix.
- **Abstraction.** A fit can become a reusable B procedure. It can replace seeds, change coefficients, reuse a predicate with a new summand, or extend a residual procedure using one of its own transformations. New successes can themselves become parents. The generative operations and search limits are supplied. Exhausting an experiment is evidence to switch strategies, not a proof of inexpressibility.
- **Persistent failures.** Adding a procedure creates new work for every open problem, even if its earlier attempts have finished. The stream extension also tries each new model as a source. The checkpoint retains pending work implicitly through its observations, models, procedure library and event ledger. The integrated run wrote and restored state every 50 actions.
- **Theory reuse.** The stream extension searches source, alignment, orientation, pointwise arithmetic, reduction and output coordinate. The output coordinate uses CP83's reversible pairs. Every stream program embeds its parent, allowing playback without the training environment.

Two simple learned state transitions illustrate the range. Fibonacci used the two most recent values and their sum. Hypercube edges used four times the difference of the two most recent values. The learner saw the values alone. Input seeds are observations rather than predictions.

## Transfer before the stream extension

The experiment first learned on the 37 historical sequences. Each transfer request restored a disposable search state with the learned procedures and performance records. A task counts only if it matched all 12 prefix values and all 29 later values through index 40. All three orderings use the same 20 tasks. Checkpoints are indexed by successful fits, not scheduled training stages.

| Historical order | 8 fits | 16 fits | 24 fits | 32 fits | 37 fits | Work for final 20 requests |
|---|---:|---:|---:|---:|---:|---:|
| Original | 6 | 6 | 10 | 10 | 12 | 559,994 |
| Shuffle 83 | 5 | 6 | 6 | 10 | 12 | 550,774 |
| Shuffle 183 | 6 | 6 | 10 | 10 | 12 | 559,420 |

| Search state | Cap per task | Solved /20 | Total exam work |
|---|---:|---:|---:|
| Cold | 60,000 | 5 | 941,579 |
| Cold | 240,000 | 8 | 3,462,383 |
| Cold | 4,000,000 | 16 | 25,196,575 |
| Trained, adaptive | 60,000 | 12 in each order | 550,774–559,994 |
| Trained, fixed ordering | 60,000 | 12 in each order | 558,490–595,001 |
| Trained, reuse disabled | 60,000 | 5 in each order | 941,579 |
| Trained, adaptive | 4,000,000 | 19 in each order | 10,894,704–11,251,713 |

Learning cost an additional 731,239, 681,182 and 418,386 units respectively for the adaptive runs. Fixed ordering cost 561,501, 511,708 and 553,952. The fixed-order control retains program reuse. With reuse disabled the controller still learns costs and wins. The evidence favors **reusing learned procedures**. It does not show a consistent advantage for the adaptive scheduler. Larger budgets helped both trained and cold search.

After freezing the larger exam, the harness released those 20 prefixes into each continuing campaign. All solved 19. Integer partitions remained open after every available procedure had been retried. The subsequent stream experiment is reported separately above. Six of ten extra probes were chosen to test related weighted block constructions. The isolated stream search solved those six and missed the other four.

## Integrated run and remaining problems

Across sets, geometry, counting, logic, graphs, elementary number theory and dynamics, the combined run spent 79,655,708 units on 1,905 actions. It retained 40 ordinary procedures. Of the 63 fits, 42 came from reuse, seven from combining streams, six from fold search, five from state search and three from range search.

| Still open | Observations supplied |
|---|---:|
| Partitions into distinct parts | 12 |
| Bell numbers | 12 |
| Central binomial coefficients | 12 |
| Quadratic iteration modulo 101 | 12 |

Each open task received all 40 reusable procedures and all 63 learned source programs. The queue then emptied. Additional time on that unchanged state creates no new candidates. New inputs or an expanded search policy can reopen it. The grammar still bounds ordinary state search at four lags and three binary operations. Range search uses one filter on a supplied interval. Search levels, cost priors, whole-prefix acceptance and the available abstraction operations remain human choices. A spurious fit can end a task prematurely.

## Verification boundary

The independent interpreter uses exact rational arithmetic, Python integer operations and separate code for evaluating recurrences and reductions. This is finite predictive evidence. No general identity is certified by fitting 81 points. CP84 adds no trusted proof rule to the inherited kernel. The inherited CP83 proof checks cover the earlier evidence only.

Charged units are a deterministic proxy for arithmetic, vector comparisons, traversal, program construction and other selected search work. They exclude scheduling, disk I/O, separate auditing and some interpreter overhead. They are not elapsed time. The domains supply numerical sequences with related structure. General autonomous mathematical research and sustained open-ended self-improvement remain unproven.

See START_HERE.md for the integrated command, resume interface, controls and evidence checks.
