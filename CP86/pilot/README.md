# PSolver CP86 and CP87 | Can the search rule itself be learned?

Standalone G1 experiment following badbull643/Psolverproj main d458fa7.
The strongest result is a budget-dependent reversal. Three lineages adopted
a supplied primitive as their priority rule. None selected a compound rule.
The tiny benefit stopped after generation two. This pilot gives no evidence
of sustained recursive improvement or of a ceiling caused by CP85's language.

## What changed

CP85 generated integer sequence predictions. Here the solver receives a
complete truth table and must construct an expression that implements it.
This deliberate change lets an independent scalar evaluator verify the whole
finite claim. It also prevents a direct comparison with CP85. No integer
benchmark or old model bank enters these experiments.

A leaf selects an argument. A pair computes NAND. Substitution lets any tree
build other trees. The same syntax can implement a target function, combine
existing solutions or rank search candidates. A policy sees three bits per
row (candidate, desired answer, first parent). Its number of true outputs
determines queue priority. Every selected priority and solution can be read
directly in the JSON. See both HARDCODED.md files for the supplied machinery.

## CP86 | Rebuilding operations

Frozen at 019fee7d7767f3f55dcbf1e0ae75825fcd0ac811. Four unit tests passed.

| Allowed operations | Functions reached out of 16 | Packed gate evaluations |
|---|---:|---:|
| NAND, NOT, AND, OR | 16 | 245 |
| NAND, NOT | 16 | 193 |
| NAND | 16 | 97 |
| NOT alone | 4 | 20 |

Each arm starts empty except for projections. Witnesses for all four input
rows per function are in CP86/evidence.jsonl. The cost includes duplicate
attempts and charges composite operations at expanded size. Extra gates
increase repeated work under this particular ordering. The exercise checks
the implementation of a known property of NAND. It provides no evidence
that the solver invented Boolean logic or chose this representation.

## CP87 | Inheritance

Frozen at b8c248681a6627340cad010b40e333cee3f1c9dc.
The table gives successes out of 64 reserved three-input targets per seed.
Seeds are 0, 85, 185, 285 and 385. Each column uses the same exam.
One work unit buys a packed NAND or a vote count. Each trial has 180 units.

| Inheritance or control | Round 1 | Round 2 | Round 3 |
|---|---|---|---|
| FIFO, empty bank | 15 each | 15 each | 15 each |
| Solutions | 9/9/10/6/9 | 9/7/8/8/9 | 8/6/9/8/8 |
| Priority only | 15 each | 16/16/15/16/15 | 16/16/15/16/15 |
| Both | 9/9/10/6/9 | 13/5/8/7/9 | 10/5/9/7/8 |
| Randomised leaves | 15 each | 10/16/15/8/15 | 8/16/15/8/15 |
| Supplied equality | 0 each | 0 each | 0 each |

All arms scored zero on all 64 reserved four-input targets at this cap.
Training used 488,051 units across five lineages. The independent audit
verified 1,277 successes including repeats and training. Read CP87/summary.txt
for per-seed costs of training and CP87/evidence.jsonl for individual records.

The winners were FIFO or [0,1]. The latter favours candidates with fewer
true bits overlapping the requested true bits. It was available from the
beginning. Reusing learned solutions with a fixed coin flip hurt every
lineage at the final exam. This tests one reuse mechanism. The randomised
control can reproduce its original rule and several lineages are identical.
The runs do not constitute five independent exams.

## Post hoc budget check

Protocol committed at 6f274a88ed8cdb9c2baaf02acbc05eb78934a731 after the
primary outcomes. This analysis reuses exposed tasks. It includes all 205
three-input nonprojections outside training and the original 64 four-input
targets. Each cell is FIFO / NAND priority / equality priority.

| Work cap | Three inputs | Four inputs |
|---:|---:|---:|
| 180 | 50 / 59 / 1 | 0 / 0 / 0 |
| 720 | 98 / 121 / 5 | 0 / 0 / 0 |
| 2880 | 190 / 173 / 14 | 0 / 0 / 0 |
| 11520 | 205 / 205 / 60 | 5 / 1 / 0 |

At 720 units NAND covered 23 additional targets in aggregate and spent
93,518 units against FIFO's 97,196. At 2880 it covered 17 fewer and spent
227,800 against 163,402. At the largest cap FIFO reached every three-input
target at lower cost. The primary four-input panel had a floor effect.
The next test should let a term observe remaining work and choose when to
use a learned operation. Compare against fixed choices on new tasks and
charge all selection work. Keep that change separate from these results.

## Reproduction

Python 3.12 standard library. From the extracted project root run
`python3 replay.py`. The script writes temporary outputs and compares all
records byte for byte. The included history.bundle contains the local
freeze commits and tags. Clone it with `git clone history.bundle review`.
No upstream publication or change to CP85. The upstream archive verifier
concerns the original zip history and was not run for this standalone pilot.

## NOT IMPLEMENTED

* A self-created interpreter, primitive language, iteration or memory.
* Self-modifying mutation, resource accounting, stopping, verification or
  policy selection. Generation uses a supplied substitution sampler.
* Learning to remove scaffolding in one continuing lifetime, transfer back
  to CP85, unrelated domains, Qwen amplification or novel general proofs.
* Independent blind benchmarks, open-ended improvement, deployment of a
  general solver or proof of necessity of any foundation.
* A hard process sandbox for untrusted terms or exact CPU and memory costs.
  Run only the supplied bounded experiments. The scalar audit shares the
  declared truth-table indexing convention. It checks successes. Replay
  separately checks determinism of misses and costs.
