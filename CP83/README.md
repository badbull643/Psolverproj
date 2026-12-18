# PSolver CP83 — what changed when the solver chose its own follow-ups?

PSolver reached **12 of 17 transfer tasks in all three training orders** when allowed to investigate unsolved problems. Without that option it scored 12, 12 and 9. In the weakest order, it revisited a failed counting problem, modeled the sums of adjacent observations, then reconstructed the original sequence. It learned useful procedures earlier. This is a promising example of autonomous direction under a supplied research budget.

A cold search with a hand-written preference for short numerical descriptions also scored **12 of 17** and used less work. The experiments show improvement over the solver's own starting state. They do not establish a general advantage for recursive learning. CP82 used different inputs and tests, so its scores are not directly comparable.

## Five mechanisms in one loop

1. **Primitive invention.** The system enumerates ordered two-input arithmetic expressions for both an encoder and an update. It discovers six pairs that undo one another in both directions, carrying nonzero conditions. For instance, the encoder producing the ratio of successive observations pairs with multiplication. A generic fold turns each pair into an operator taking a seed and a further program as arguments. The host supplies adjacent observations, fold semantics, arithmetic and the inverse test. The learned pairs are derived operations within that language.
2. **Learning to abstract.** A successful sequence of transformations becomes a procedure for forming a new subproblem. Procedures compose up to four levels in ordinary search. The learner compares successful procedure trees, replaces differing subtrees with a shared variable and checks that substitution reconstructs both demonstrations. New substitutions generate further procedures. The host supplies the comparison and substitution algorithm. This extends CP82's expression edits to transformations of research procedures.
3. **Research direction.** Training records attempts and winners. Five proposed measures describe the transformed observations using distinct values, nonintegral values, bit lengths, changes and length. Pairwise votes learn which measure and sign best distinguish winners from other attempts on the same task. The solver uses this objective to rank both coordinates and outstanding problems. It can launch one extra investigation per wave, learn from the resulting residual and reconstruct the parent. A failed investigation stays in the record. The candidate measures, preference for simple terminal expressions and opportunity to revisit a task are supplied.
4. **Theory construction.** The solver extracts concrete update actions from learned folds, proposes composition and commutation equations, and checks them by exact polynomial arithmetic with domain guards. For example, adding 24 then 2 agrees with adding 2 then 24. The original-order directed run retained 30 records, including symmetric cases and trivial zero actions. The algebraic checker also supports primitive invention. Later mined equations remain descriptive and are not used as rewrite rules.
5. **Persistent evaluation.** Programs, trials, learned procedure trees, open problems, inquiry records and equations survive serialization as B objects. Each wave reloads its predecessor in a new arena. The objective and templates are regenerated from history. Each exam request uses a separate disposable copy. The reference labels never update the lineage.

## Transfer through five generations

Every row uses the same 17 tasks. Each wave contains four of 20 training tasks. G0 scores 1 with the initial primitive library. Columns show whole tasks solved. An exact match on all nine observed and four future values is required.

| Training order | Follow-ups | G1 | G2 | G3 | G4 | G5 | Training work | G5 exam work |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original | Off | 9 | 12 | 12 | 12 | 12 | 165,368 | 212,732 |
| Original | On | 9 | 12 | 12 | 12 | 12 | 180,907 | 213,083 |
| Shuffle 83 | Off | 1 | 2 | 2 | 9 | 12 | 82,377 | 183,986 |
| Shuffle 83 | On | 1 | 2 | 2 | 9 | 12 | 127,919 | 186,322 |
| Shuffle 183 | Off | 1 | 1 | 1 | 2 | 9 | 68,529 | 128,962 |
| Shuffle 183 | On | 5 | 10 | 12 | 12 | 12 | 230,528 | 239,606 |

Four of eleven follow-ups reconstructed a previously unsolved training prefix. Three came in shuffle 183. The extra attempts also add compute. This comparison does not isolate choice of question from the benefit of extra attempts. Giving directed G1 through G4 four times the normal exam cap left all twelve earlier scores unchanged. G5 beat G4 in one of three orders and tied it twice.

## Controls and negative results

| Search | Solved /17 | Exam work |
|---|---:|---:|
| Cold scalar enumeration, 4× cap | 1 | 1,176,344 |
| Cold breadth-first composition, 4× cap | 11 | 564,596 |
| Cold beam of four, fixed bit-length preference, 4× cap | 12 | 119,902 |
| Cold beam of two, fixed bit-length preference | 12 | 69,345 |
| Beam of two, untrained ranking | 0 | 103,548 |
| Beam of two, learned ranking and prefix counts at directed G5 | 12 in each order | 72,273 to 72,730 |

The narrow beam expands the six primitive operations at each step and keeps only two candidates. All three directed lineages eventually preferred minimizing bit length. The fixed comparison uses that same criterion from the start. Its success shows that learning recovered a useful heuristic. The complete library search incurs a cost for scoring every stored procedure.

On the three G5 snapshots without follow-ups, restricting search to single transformations scored 1, 1, 1. Keeping the procedures and turning off learned ranking scored 10, 11, 9. Retraining without applying generalized templates scored 12, 12, 9 at 116,991, 116,106 and 127,194 units. Templates increased cost with no observed accuracy gain. That ablation still allows composition and records possible templates for diagnostics.

## What the exam covers

The harness generates integer sequences from sets, counting, graph theory, geometry, logic, elementary number theory and discrete dynamics. The solver receives only ordered values. The five additional reference families reuse CP82's local definitions for triangular, square, tetrahedral, pentagonal and hexagonal numbers, starting at index one. All five were solved. Of twelve other tasks, seven were solved, including offset fourth powers, shifted factorials and edge tricolorings. Five remained open in every directed G5 run — five-element multisets, sums of fourth powers, Fibonacci numbers, divisor sums and hypercube edges.

These are related numerical families, with overlap between training and transfer. The three shuffles measure order sensitivity on one exam. The study is exploratory. Follow-ups and beam controls were added after inspecting earlier runs. New blind problems would be needed to estimate generalization.

## Evidence and cost

The audit checks 45 snapshots, 1,224 exam attempts, 441 algebraic law records and 3,592 concrete arithmetic proofs after deduplicating identical task and model pairs. The verifier reconstructs each step and replays its equality in the inherited kernel. Seeds come from observations. The recurrence interpreter connects the steps. Finite agreement cannot prove that an induced rule describes its source for every input.

The exam allows 18,000 charged units per request, or 72,000 in the larger arms. Scalar-only search has a high expression limit. Other arms try the first ten distinct terminal expressions per coordinate, including a constant drawn from the first residual. Work is an engine proxy covering B construction, arithmetic, expression enumeration and selected history and feature operations. Exam work excludes restoring the snapshot, label generation, proof generation, audit, disk I/O and unmetered Python bookkeeping. Training totals include wave restoration and snapshot export, exclude initial shared primitive synthesis and use no exam cap. An investigation can wrap a further four-step search. Promotion into ordinary search stays capped at four. Reproduction instructions are in START_HERE.md.
