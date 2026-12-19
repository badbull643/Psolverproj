# Frozen transfer protocol

G1 solver-only pilot using the CP86 foundation. No human or external audit
feedback during search. Codex chose all settings below. Qwen is absent.

* PRNG 86087 partitions non-projection truth tables into three batches of
  16 training targets, 64 reserved three-input and 64 reserved four-input
  targets. These are synthetic tasks with every output specified. Holdout
  concerns synthesis of new functions, not prediction of missing outputs.
* Five search seeds, three rounds. Each round, substitute prior solutions,
  leaves, NAND and inherited priorities into each other, including newly
  constructed terms. Up to 96 draws, 12 distinct candidates including the
  incumbent, at most 12 gates per policy or inherited solution. These limits
  bound host expansion. Select by training wins then minimum work, first tie.
  Retain eligible solutions from that winner. No exam feedback. Frozen
  schedules, mutation sampling and selection remain supplied.
* A policy returns one bit per row given candidate, target and first parent.
  Pop highest vote count first. Without policy use FIFO. When a library
  exists, half of proposals on average substitute a sampled learned term
  for the primitive. Third argument sampled uniformly. Same 180 packed-gate
  units per task plus no carryover. Each vote count also costs one within
  this cap. Record actual costs including all training trials separately.
* Compare FIFO, solutions only, priorities only, both, random leaf labels
  on an identical priority shape and supplied equality priority. A null
  winner stays null in the random arm. Policy trees can encode knowledge.
  No pooling of repeated tasks as independent trials. Report coverage per
  seed and generation and independently check every emitted solution.
  Cross-width transfer remains Boolean. No extrapolation to CP85 work units.

## Post hoc diagnostic

After seeing the null four-input result and the selected primitive, compare
the three fixed policies with empty banks over all 205 nontraining three-input
nonprojections and the same 64 four-input tasks. Raise cap by factors of four
through 11520. No further training or blind claims. Report solved IDs and work.
