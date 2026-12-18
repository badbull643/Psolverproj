# CP97 | Learning to split and merge abstractions

PSolver constructed a rule that both splits and combines CP96 classes using its own trial histories. On fresh same-family pairs the revised classes increased coverage and reduced logical work. Timing the revisions was less reliable, particularly when the task distribution changed. This is an opt-in experiment. No existing solver entry point has changed.

## What was learned

The frozen rule in [model.json](model.json) reads each equation's success count H and the total number of candidate checks T for its current group. All changes are simultaneous.

- If H is at least four, retain the current key.
- Otherwise assign the result of protected integer division of T by −H. The existing arithmetic replaces a zero denominator with one.

Thus untried groups share key zero, while within a tried group the success counts can send members to different destinations. Different groups can also acquire the same key. The B program contains no equation identifiers or named classes. The threshold and formula came from search.

I supplied the ability to conditionally assign integer keys, CP90 arithmetic, the current key, group size and counts of checks, successes and reads for each member and its group. Equal keys share a class. The original CP96 scheduling expressions, correctness check and 96-check cap stay fixed. The inherited scheduler uses keys for priority and quota, so changing a key can affect order even when membership stays the same. A class is a search aid, never a claim that its equations are equivalent.

## Search and controls

[learn.py](learn.py) uses eight episodes of order-4/5 problems. The first 12 jobs form each history. Only actual checks before success or exhaustion enter that history. Separate later jobs score the proposed revision. Each stage samples B guard and value pairs and recombines parts of the leaders. Selection first minimizes any aggregate coverage shortfall relative to CP96, then logical work per solution. It accepted one rule from 985 distinct output assignments and rejected a second round of 957 alternatives. Training coverage increased from 94 to 103 of 168 job occurrences.

[compare.py](compare.py) restores CP96 for each episode and revises once. Twelve batches of 36 previously unused order-6 pairs follow histories from their own family. A separate comparison switches the source family while keeping the exact same targets. The archive uses 12 histories followed by the same 36 order-6/7 jobs, so those 432 occurrences are repeated comparisons.

| Future jobs | CP96 solved | CP97 solved | CP96 units | CP97 units |
|---|---:|---:|---:|---:|
| Fresh, same family | 175 | 194 | 2,295,529 | 1,204,651 |
| Fresh, different preceding family | 175 | 181 | 2,295,529 | 1,237,431 |
| Repeated archive | 432 | 394 | 1,335,452 | 1,049,218 |

On fresh same-family jobs CP97 gained 27 solutions and lost 8. Including the shared histories adds 686,303 units to both columns, reducing the percentage saving from 47.5% to 36.6%. The fresh gains were uneven. On conservative pairs the count rose from 3 to 5 at higher cost, on minimum pairs it fell from 102 to 99 and on mixed pairs it rose from 70 to 90.

| Fresh same-family intervention | Solved | Units |
|---|---:|---:|
| Learned revision | 194 | 1,204,651 |
| Preserve old boundaries inside destinations | 194 | 1,224,734 |
| Give every old group its most common destination | 168 | 1,235,991 |
| Relabel only, keeping old boundaries | 168 | 1,259,454 |
| Shuffle histories within old groups | 168 | 1,240,185 |
| Clear histories | 158 | 1,678,314 |

Every fresh episode joined whole groups, and ten of twelve split at least one. Suppressing splits lost 26 successes. Suppressing merges kept coverage and cost 1.7% more. Relabeling accounts for much of the cost reduction. These interventions change the realized scheduling decisions as well as the partition. See [trial results](results.json) and a [saved example partition](example.json).

## When to revise

The main rule can preserve individual keys but changed all tested partitions. A follow-up [gate](gate.py) used a separate B search to decide whether to run the revision at all. It found a nonzero remainder test on the preceding batch's read count divided by eight, modulo four. On a second 432 fresh pairs the gate solved 191 at 1,666,023 units, compared with 199 at 1,264,788 for always revising and 189 at 2,325,726 for keeping CP96. This is weak evidence for timing. [Gate results](gate.json)

## Continuous use

[stream.py](stream.py) then ran six independent streams of five batches of 36 jobs. All three methods begin with CP96. Each method observes only its own completed batch and carries its resulting classes forward. No update is charged after the last batch. The first three streams stay within a family and the other three cycle through families.

| Policy | Stable solved / 540 | Changing solved / 540 | Total solved / 1,080 | Total units |
|---|---:|---:|---:|---:|
| Frozen CP96 | 234 | 217 | 451 | 5,643,095 |
| Revise after every batch | 252 | 194 | 446 | 4,230,325 |
| Learned gate | 253 | 212 | 465 | 4,014,479 |

The gate revised 17 of 24 times. All 16 schedules per stream were replayed with their own resulting histories. Averaging within each stream over schedules with the same update count and then summing gave 464.42 successes and 4,279,049 units. The gate saved about 6.2% relative to that work figure, with less than one additional success. The matched alternatives do not pay for deciding or monitoring on skipped updates. This was a diagnostic after the main comparison. [Stream records and schedule controls](streams.json)

Work is a logical proxy including checks, cell reads, scheduling, tracking and an upper charge for evaluating the rule and aggregating inputs. The tests exclude discovery, verifier overhead, Python execution overhead, startup and loading the CP96 pool. They do not establish a wall-clock speedup. New pairs are sampled without filtering for solvability from CP88's existing families. Individual tables may recur. A miss means only failure within the search cap.

## Run

Use CPython 3.12 and NumPy from the repository root. Omit --verify to regenerate a result. The demo accepts an array of batches of CP88 separate requests. A null equation is a bounded miss. Use --mode keep, revise or gate. The CLI defaults to revise. Use --save state.json to retain the partition after the last batch and --state state.json to resume it. The incoming-order seed is set separately.

    python3 CP97/learn.py --verify
    python3 CP97/compare.py --verify
    python3 CP97/gate.py --verify
    python3 CP97/stream.py --verify
    python3 CP97/stream.py CP97/demo.json --mode gate
