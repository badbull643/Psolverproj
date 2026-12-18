# CP86 | Learning what to inspect before choosing a search order

**Keep this as an experiment.** Generated questions helped against a fixed
choice in the primary comparison. Splitting time equally still solved one
more target. On CP85 the learner chose the same schedule for every request.

Daniel proposed making the search machinery accessible to discovery and
keeping every feature accounted for during tests. Codex implemented this
solver-only G1 experiment and chose its panels, limits and adapter. The
engine selected the questions, branches and defaults from training outcomes.
No Qwen, external answer hints during evaluation or mid-run edits.

## What actually ran

The [B bridge](bridge.py) uses the CP85 arena for executable observations
and decision trees. It constructs masks from input columns by NAND,
retains one expression per equivalent mask, and asks how often a mask
overlaps a true target row. The program chooses questions separating
training cases that require opposite search orders within the cap. It saves
the policy as a B graph and executes the restored graph in a fresh arena.
The independent scalar interpreter checks complete truth tables. Search
misses are replayed with the original engine.

The control pair 88 and 148 is in the tests. Basic measurements coincide.
The learner can construct an observation that separates them. This is a
development test. Scores below measure other aspects of usefulness.

## Primary result

[Freeze bac8c97](https://github.com/badbull643/Psolverproj/commit/bac8c97956c881744fc7f11d1323bcbad2383d3a).
Read [the protocol](HARDCODED.md), [all scores](summary.txt) and
[all transcripts](results.jsonl). The 128 four-input evaluation targets
were disjoint from training and generated in the solver's own language.

| Four inputs at 720 units | Solved / 128 | Request work | Probe work included |
|---|---:|---:|---:|
| FIFO | 13 | 85,302 | 0 |
| NAND priority | 11 | 88,274 | 0 |
| Equal split | 18 | 84,632 | 0 |
| Global training winner | 13 | 85,302 | 0 |
| Basic observations, depth up to three | 16 | 84,870 | 1,144 |
| Generated observations, depth up to three | 17 | 85,314 | 1,174 |

Eleven training tasks favoured FIFO exclusively, six favoured NAND exclusively,
one worked with either and 110 were unresolved. The learned question counted
overlap with NAND of inputs 0 and 3. It separated all 66 opposite-winner
training pairs. The depth-three learner stopped at one question. It asked
it on 128 requests, changed 39 choices relative to global FIFO, gained five
solutions and lost one. Against basic depth three it gained four and lost
three. Against equal sharing it gained four and lost five.

This meets the predefined comparison with both fixed orders and basic
depth three. The advantage is small. Two-route training cost 177,457
search units. Additional fitting cost 48,231 counted steps for generated
depth three and 1,497 for basic depth three. The fixed orders and equal
split require no fitting. Search units and fitting proxies omit host
overhead. The complete six-panel run took about 20.4 seconds with peak
child RSS 12,544 KiB on this Linux worker, excluding replay and audits.

| Inputs | Cap | Evaluation size | FIFO | NAND | Split | Basic depth 3 | Generated depth 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 180 | 125 | 31 | 39 | 30 | 33 | 35 |
| 3 | 720 | 125 | 61 | 71 | 66 | 70 | 74 |
| 3 | 2880 | 125 | 116 | 102 | 112 | 116 | 105 |
| 4 | 180 | 128 | 10 | 2 | 5 | 12 | 12 |
| 4 | 720 | 128 | 13 | 11 | 18 | 16 | 17 |
| 4 | 2880 | 128 | 30 | 38 | 40 | 42 | 40 |

More questions hurt some runs. At 2,880 on three inputs a single generated
question reached 119, while allowing up to three reached 105. The three-input
tasks were already exposed. Budgets reuse panels and are not independent.

## CP85 follow-up

[Diagnostic design](SEQUENCES.md) · [Recorded trials](sequence_results.jsonl).
Separate local freeze 4a496e9. All tasks previously exposed. The same
learner was refitted using the older transfer exam, with a supplied parity
encoding. No policy weights were transferred from the Boolean test.

| Arm | Correct through index 40 out of 16, seeds 0 / 85 / 185 | Request work |
|---|---|---|
| Initial order with bank | 5 / 5 / 5 | 37243 / 37243 / 37243 |
| Revised | 7 / 7 / 8 | 30174 / 35981 / 27247 |
| Half sharing | 7 / 6 / 8 | 35795 / 35983 / 33773 |
| Global, basic and generated, each | 7 / 7 / 8 | 30174 / 35981 / 27247 |

The initial order had zero exclusive wins in all three training panels.
The revised schedule had 3 / 4 / 4. No opposite winners meant zero queries
and zero selection changes. This says nothing about the usefulness of parity.
The two-route diagnostic training cost 92018 / 95738 / 90281 candidates.
For each seed the global and basic fits cost 180 steps each and generated
fit cost 6945, even though it produced a leaf. No wrong fits in these
evaluation records. A sensible next comparison is to defer probe generation
until a contrast exists, then test whether cost differences justify a query
on tasks where both methods succeed. Preserve these records as controls.

## Retention and replay

Read [FEATURE_RETENTION.md](../FEATURE_RETENTION.md). The [inventory](features.tsv)
keeps the 43 original CP19 areas with historical boundaries, later checkpoints
and the pilot. Archive means tracked only. The CP85 quick control runs unit
tests. Full replay also regenerates the campaign. The [pilot](pilot/README.md)
is the original standalone CP86/87 snapshot. Its local history references
belong to the prior distribution. All executable pilot controls are here.

Run from the repository root with Python 3.12 and the standard library.

```sh
python3 CP86/verify.py
python3 CP86/verify.py --full
```

Quick checks cover the inventory, pinned controls, CP85, the Boolean core,
contrasts, a negative case, restored decisions and evidence hashes. Full
replay also regenerates pilot evidence, replays all six panels and charges,
and rebuilds CP85 in a temporary directory to reproduce the sequence study.
No existing evidence is overwritten. The upstream archive-wide tools/verify.py
requires a complete Git checkout. This work used an exact subset via the
GitHub connector, so that separate historical archive check was not run.

## NOT IMPLEMENTED

* No replacement of CP85 or restoration of every legacy feature. The register
  tracks historical capability areas and cannot establish completeness.
* Multi-step support and collective blocker analysis has isolated tests.
  Live route supports are singletons. There is no proof of semantic necessity.
* The host still defines B execution, route choices, greedy splitting, stopping,
  budgets and audit. No general interpreter invention or autonomous verification.
* No blind independent cohort, general mathematical proof, language-independent
  transfer gain, exact whole-system cost or sustained recursive self-improvement.
