# Working moveset after the V63 addendum

This is a working vocabulary, not a proven minimal or complete basis. Evidence labels say where each move did real work.

## Neutral moves (never single anything out)

| Move | What it does | Evidence |
|---|---|---|
| Collect | Treat a group of things, actions included, as one set of objects | Galois origin idea; E2 actions into a group; E3–E4 groups of points |
| Compose | Do one action, then another | V53 commutation; E1 reverse-complement |
| Reverse | Undo an action, or ask backwards | Inverses in E2 |
| Compare | Check equality, especially return to the start | Every E1–E2 test |
| Combine | Require several conditions at once | Partitions built from kept tests |
| Restrict | Fix a choice and look at what is left | V62 branching |
| Group | Treat things that behave alike as one | Classes in E1–E4; quotients |
| Cancel | Add or subtract so unknowns drop out | V62 modular certificates |
| Repeat | Apply until it returns or stops changing | E2 order tests; E5 iterate; reachability |
| Count | Ask how many things satisfy a test | E2 square-root counts; E3–E4 group counts |
| Reify | Turn outputs of moves into new objects and apply moves again | E2 two levels; E3–E4 triangles and groups |

## Symmetry-breaking move

| Move | What it does | Evidence |
|---|---|---|
| Name | Use one specific object the input supplies | A5 escape (E2); Petersen marks (E5–E6) |

## Proposed

| Move | Why | Status |
|---|---|---|
| Multiply obligations | Signed covers defeat every additive proof | V62 proposal; untested |

## Witnesses: how the engine knows a move is missing

| Witness | What it rules out | Move it leaves | Seen in |
|---|---|---|---|
| A symmetry preserving everything a move reads | That move, and every move reading only preserved data | Name (if unused data exists) or stop: proven the same | V53, E1, E2, E5, E6 |
| Refinement no longer changes (fixpoint) | Iterate | Widen | E5, E6 |
| Equivalence at a given width, no symmetry | Moves of that width | Widen (reify bigger groups) | E3, E4 |
| Closed answer pattern | The current operation set | A specific missing operation | V58 |
| Signed cover | All additive certificates | Multiply obligations, restrict | V62 |

## Derivation principle (E6)

A move cannot help against a witness that it preserves. Two checks implement this without a table: (1) a symmetry that preserves everything the move reads; (2) one more step changes nothing. Take the cheapest move that survives.

## Open: selection

Scoring by pairs resolved works for neutral moves but misleads once naming is allowed (E2). Untested candidate: prefer constructions that break only the symmetry the witness identified.
