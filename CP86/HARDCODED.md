# CP86 information experiment | freeze

G1. Daniel requested feature continuity and investigation of necessary information.
Codex supplied all code and panels. No Qwen. Pilot and CP85 stay separate controls.
Use Python 3.12, run retain.py and unittest, then run.py once to a fresh JSONL
and audit it with check.py. Freeze before evaluation. Preserve failures.

* Reuse the CP85 B arena, Boolean pilot search and independent scalar audit.
  Inputs are complete truth tables. The 253 three-input targets are development
  data. Generate 256 distinct four-input functions of all four arguments from
  random NAND circuits. Same language as the solver, author designed, no blind
  benchmark. Seed 86187. First 128 for training per panel, remainder for evaluation.
* Two fixed search orders, FIFO and NAND vote. Time sharing splits the budget
  equally, FIFO first, restarting on the second half after a miss. No hidden
  second budget. Each cap (180, 720, 2880) has separate training. All arms
  receive the same test goals. No changes from evaluation.
* Retain minimal observed successful routes. An exclusive win for each of two
  opposite routes generates a contrast. No success means unresolved.
  Multi-dependency cuts tested in isolation. The main routes are singleton sets.
* A shared immutable B graph represents queries and branch programs. Basic
  probes count true target rows and overlaps with each input. Generate alternate
  masks by two rounds of pairwise NAND with semantic deduplication. Select
  the probe splitting the most conflicting training pairs, first tie. Repeat
  to depth one or three, stopping when no contrast splits. Unseen outcomes
  fall back to the parent preference. Leaves maximise training successes then
  minimise work. Global selects once. Both generated and basic arms use this
  selector. No generated feature without an associated learned split.
* Pay for packed gates, counts, overlap AND and each branch comparison before
  search. Log common two-route training separately and count probe construction,
  observation and pair comparisons for fitting. These proxies exclude Python
  bookkeeping, B allocation, set operations, persistence, audits and task
  generation. Report total runtime and peak RSS separately when available.
  Report all scores, probe costs and changes vs global. Primary comparison
  generated3 vs basic3 and best fixed route on four inputs at 720. Other
  comparisons exploratory. A win requires higher coverage than both.
* No native execution of generated text. Only trusted experiment artefacts.
  The host supplies generation, selection, recursion, budget and audit. An
  observed contrast is local to those routes and caps. Success on Boolean
  synthesis does not establish general mathematical discovery.
