# PSolver CP82 — learning across generations

CP82 runs a persistent laboratory over numerical observations from several branches of mathematics. The main result is mixed. PSolver learned rules for abstracting parts of expressions and discovered exact relationships between fitted definitions. On a separate transfer exam the fifth generation solved the same four of six problems as the cold start. These runs do not establish sustained recursive self-improvement.

## How the loop works

Each task supplies observations with one or two integer coordinates and a measured result. The initial search uses CP81's scalar language with input reads, 1, 2 and elementary arithmetic. It merges expressions that agree on observed inputs. A disagreement with another observation splits an alias and restarts search. Candidate expressions must replay a concrete equality for every training row. Each new generation restores a complete serialized B state in a fresh arena, including the programs, hole selectors, usage accounts and induction history. The experiments use five waves of four tasks. Held-out labels do not update this state.

**Learning how to abstract.** The learner compares two acquired programs and looks for a shared substitution explaining their differences. It synthesizes a B program that selects where to place holes in another tree. It accepts that selector only after reconstructing the demonstration. A new selector can extend a previously learned selector with a child operation or combine selected addresses. Only previously available selectors can serve as parents. The interpreter, edit grammar and comparison algorithm are supplied.

For example, in the first study PSolver learned to vary the right operand, then extended the selector to the right operand inside it. It used that deeper edit to move from x + (y − 1) to x + (y − 2) for an exclusive-or count. That request cost 6,736 units versus 22,949 in the one-level arm. The histories of those arms differ. The later paired test isolates the effect of removing selectors from the same snapshot.

**Direction and repair.** The controller creates B requests, prioritizes tasks with partial matches to existing models, and chooses a boundary experiment where a prediction is undefined or unexpectedly nonintegral. It can ask for that observation and retry after a contradiction. One clique formula x / (2 / (x − 1)) matched interior data but failed at x = 1. A replacement x × ((x − 1) / 2) also covered the one-vertex case. The host supplies the objectives, probe pool and scoring policy. Task ranking and proof authority are separate.

**Theory formation.** The final variant exposes stored subexpressions as reusable coordinates. After about a third of an attempt's budget it can search for combinations of those coordinates that explain the observed output. It also generates equalities among its own fitted expressions without a requested target. A separate sparse polynomial checker cross-multiplies exact numerators and denominators, carrying all nonzero guards. For example it checked that twice the learned clique expression equals the learned ordered-pair expression. This establishes an identity between formulas wherever defined. It does not establish that a learned formula models the originating graph for every input. No polynomial result becomes a new proof rule in the inherited kernel.

## Evidence

A task counts as solved only when a fitted expression predicts all four held-out values and all four concrete proofs replay. The internal worlds cover set operations, geometry, graph theory, logic, discrete dynamics, combinatorics and elementary number theory. The representations are numeric features of these worlds. The experiment measures finite-data induction, not general theorem proving across all of those subjects.

The first comparison ran two orderings. All six arms scored 17/20 internal and 4/5 reference tasks per ordering. Recursive abstraction increased work in the original order and reduced it in the shuffled order. This motivated the second experiment with fresh inputs, three independent draws and explicit boundary probes.

| Follow-up arm | Internal /60 | Reference /15 | Charged units |
|---|---:|---:|---:|
| Frozen, no accumulation | 51 | 12 | 2,516,938 |
| Passive memory | 51 | 12 | 2,540,440 |
| Named coordinates only | 50 | 12 | 2,496,158 |
| One-level abstraction | 50 | 12 | 2,493,052 |
| Recursive, supplied order | 50 | 12 | 2,500,855 |
| Recursive, adaptive order | 50 | 12 | 2,499,220 |
| Recursive without named coordinates | 51 | 12 | 2,450,188 |
| Recursive plus relation search | 54 | 12 | 2,276,719 |

The last row is a follow-up developed after inspecting the preceding results. It reuses the same draws, so its gains are exploratory. The final variant solved 19, 18 and 17 internal cases respectively. It missed the coprime count on all three runs, grid edges twice and ordered triples once. No previously successful stored model lost its four test predictions on restoration. This checks retained expressions directly. Search efficiency on unfamiliar problems is a different question.

The reference tasks use established OEIS families, with values regenerated locally from definitions. The same five families recur in each run. PSolver solved triangular numbers [A000217](https://oeis.org/A000217), squares [A000290](https://oeis.org/A000290), pentagonal numbers [A000326](https://oeis.org/A000326) and hexagonal numbers [A000384](https://oeis.org/A000384). It missed tetrahedral numbers [A000292](https://oeis.org/A000292). These are independently documented mathematical families chosen by the experiment author. Some overlap structurally with training. They are not an independent blind benchmark.

## Did the fifth generation improve?

The transfer experiment measured every checkpoint against the same six additional tasks. Each request restored a disposable snapshot and no answer was fed back. The final three arms remove selector levels while holding acquired expressions and starting state fixed.

| Lineage | Cold | G1 | G2 | G3 | G4 | G5 |
|---|---:|---:|---:|---:|---:|---:|
| Original order | 4 | 3 | 3 | 3 | 4 | 4 |
| Shuffle 1 | 4 | 3 | 3 | 3 | 3 | 4 |
| Shuffle 2 | 4 | 4 | 4 | 4 | 4 | 4 |

All final arms solved cubes, exclusive-or counts, ordered pairs with an extra choice, and a recurrence. They missed knight moves and divisor sums. The full fifth-generation runs cost 364,283, 358,593 and 369,709 units versus 358,836 cold per run. Removing all learned selectors gave 368,169, 367,714 and 361,301. Deeper selectors did not consistently pay for themselves. The snapshots demonstrate persistence and learned abstraction, but no general advantage over the supplied abstraction mechanism on this exam.

## Verification and limits

The audit checks 1,248 ledgers, 154 recorded selector reconstructions, 8,919 point proofs, 118 edits, 20 counterexamples, 12 repair attempts and 90 conditional identity records. Counts include repeated checks across arms and generations, including equivalent or symmetric identities. The identity checker is additional experimental code, not a formally verified prover. Its algebra applies to rational variables under the recorded domain restrictions. Pointwise certificates use the unchanged CP70 kernel. The verifier rebuilds the equalities and replays the proofs.

The 130,000-unit cap applies per attempt. Boundary repair receives another attempt and its cost is included. Work includes in-engine acquisition, experimentation, checkpoint export and restoration. It is a deterministic proxy, not CPU time. Host data generation, serialization to disk and separate audits are excluded. The first experiment includes forecast work. In the follow-up and final variant, internal forecasts and retention use a separate audit meter and reference forecasts remain charged. Compare rows within a study. Repeated tasks and the small, related evaluation sets limit generality.

See START_HERE.md for reproduction and resuming a lineage.
