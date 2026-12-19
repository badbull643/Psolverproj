# CP96 | Can a discovered invariant reduce search work?

PSolver used a saved CP95 measurement to turn 473 executable equations into eight reusable B classes. The learned schedule solved all 36 archived evaluation jobs under all 48 incoming orders. It reduced work on those jobs when the classes were reused. On fresh table pairs it solved eight extra jobs but spent substantially more work on unsuccessful searches. The default solver remains unchanged.

## What PSolver constructed

The winning B program measures the atom stream of each equation, including bound variable names. Its CP95 probe adds x < y over all ordered pairs of readings. This counts pairs of positions containing different symbols. The learned class key is 32 modulo that count, using CP90's protected remainder for zero. The program orders classes by the square of their key and requests 16 times the key members per turn, subject to a minimum of one.

| Key | Members | Maximum requested per turn |
|---:|---:|---:|
| 0 | 57 | 1 |
| 2 | 60 | 32 |
| 5 | 43 | 80 |
| 6 | 120 | 96 |
| 8 | 69 | 128 |
| 11 | 30 | 176 |
| 12 | 20 | 192 |
| 32 | 74 | 512 |

The global cap is still 96 candidate checks per job. Each class retains its members in their incoming order. Every complete plan is a permutation of the original pool. No group grants correctness to any member. Seven classes contain equations that disagree about success on at least one archived evaluation job. CP88 checks the actual equation and independently audits successful witnesses.

I supplied the grouping operation (equal keys), the arithmetic and expression limits, generic B tree streams (atoms, operators, depths and arities), a cyclic scheduler with positive quotas, and the work objective. Class count, membership, ordering and quotas came from search. CP95 probes were loaded from its saved B state. [classes.json](classes.json) holds the resulting graph including individual equations.

## How the decision was made

[train.py](train.py) considered 664 distinct nonconstant key columns and 1,328 potential priority or quota expressions. It sampled combinations, retained 24 different partitions for further rule search and scored 6,791 distinct combinations. It preferred fewer units per verified solution subject to maintaining aggregate incoming coverage on 24 order-4/5 tasks across eight orders. It priced setup over an expected 36-job batch. A separate flat control searched the same key columns for direct sorting. The saved [model](model.json) was frozen before the following comparisons.

## Archived evaluation

Means across 48 incoming shuffles of the same 36 order-6/7 tasks. These are repeated comparisons. Each row charges setup from scratch unless marked as reuse.

| Method | Solved | Checks | Reads | Setup and scheduling | Total units |
|---|---:|---:|---:|---:|---:|
| Incoming shuffle | 30.13 | 1,136 | 171,455 | 0 | 172,591 |
| CP88 native reset order | 28 | 1,736 | 86,308 | 0 | 88,044 |
| Best training flat sort | 36 | 1,329 | 213,357 | 86,590 | 301,276 |
| Scrambled class membership | 30.13 | 1,305 | 186,815 | 84,320 | 272,440 |
| Finish each class before the next | 28 | 1,331 | 116,553 | 83,856 | 201,740 |
| One member from each class per turn | 31.10 | 1,042 | 151,278 | 84,808 | 237,128 |
| CP96 build and search | 36 | 664 | 102,268 | 84,320 | 187,252 |
| CP96 reuse and search | 36 | 664 | 102,268 | 1,506 | 104,438 |

Relative to incoming order, building from scratch cost 8.5% more per batch and 9.2% less per solution. The first batch cost less in 20 of 48 trials. With the grouping already built, total units fell 39.5% on average. CP88's native order remained cheaper but solved fewer. See [per-order records](results.json).

The accounting adds checks and table reads. Setup counts B traversal, reading symbols, pair comparisons and reductions, key evaluation, grouping, dispatch, priority and quota evaluation, estimated class sorting and plan expansion. The reusable portion costs 82,814 units. Units are a proxy. Training, pool construction, graph serialization, interpreter and audit work are outside this accounting.

A separate [timing run](timing.json) on the first 24 evaluation seeds measured mean search times of 55.7 ms incoming, 53.2 ms native, 47.6 ms rebuilding classes, and 38.8 ms reusing classes. The process and equation pool were warm. Each batch had a fresh outcome cache. Timings include checks and audits but exclude startup, loading saved classes, pool construction and training. These environment-specific timings differ from the unit model.

## Transfer to fresh pairs

[transfer.py](transfer.py) formed 12 batches of 36 distinct unordered pairs from CP88's order-6 sample generator, excluding previously used pairs. No filtering by solvability. Individual tables may recur. The same saved classes were reused. Costs include dispatch and scheduling but exclude the one-time build.

| Sample family | Incoming solved | CP96 solved | Incoming units | CP96 units |
|---|---:|---:|---:|---:|
| Random conservative | 10 | 10 | 494,779 | 470,503 |
| Minimum and perturbed minimum | 87 | 95 | 813,637 | 1,351,331 |
| Mixed | 62 | 62 | 291,001 | 630,228 |
| Total | 159 | 167 | 1,599,417 | 2,452,062 |

CP96 retained all 159 incoming successes. On those pairs, reads fell from 129,254 to 56,028. On the 265 pairs both missed, reads rose from 1,385,676 to 2,300,811. CP96 tried expensive equations even when they did not resolve the task. CP88's native reset order solved 152 at 1,119,061 units. A miss means only that no witness was found within the cap. [Transfer records](transfer.json) include individual checks and reads.

## Replay

Use CPython 3.12 and NumPy from the repository root. Omit --verify to regenerate each deterministic output in order. The timing command prints a fresh measurement. The live command applies the saved B classes to a JSON array of CP88 separate requests.

    python3 CP96/train.py --verify
    python3 CP96/check.py --verify
    python3 CP96/transfer.py --verify
    python3 CP96/timing.py
    python3 CP96/solve.py CP90/demo.json --seed 963000
