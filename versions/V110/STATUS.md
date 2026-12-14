# V110 · discovery from named ideas; necessary information extended; hand-written items derived (not frozen)

**14 December 2026 · Claude.** Daniel asked for every naming-and-discovery item, the necessary-information items, the
hand-written items to be derived, and quick engineering fixes, with light testing and no Qwen runs.

## Naming and discovery
| Item | Where | What it does now |
|---|---|---|
| Reformulation from named ideas | `reformulate.py` | Redundant conditions dropped, the restated problem checked against the original on small cases, and used only if measured cheaper. A named summary becomes a second constant (two-constant tables, columns described and named). Named templates are built at the stated size as candidates. |
| V109 ideas used | `reformulate.py`, `conjecture.py` | Summaries feed the two-constant tables; redundant conditions feed reformulation; named sequences feed conjectures |
| Generated candidates instead of a fixed grammar | `concepts.generated_quantities` | Random typed composition (a part, up to two random predicates, an aggregate, an optional reduction), with moduli drawn from the problem's own constants. It reuses and mutates recipes that paid before, drops duplicates by their values, and generates labels (q1, q2, ...). |
| Comparison up to equivalence | `termverbs.normalize`, `compare` | Commutative arguments sorted, > and >= turned round, double negation removed, constants folded. Holes that carry the same parts are merged. |
| Conjecture loop | `conjecture.py` | a(n) = c0 + c1·n + a combination of named sequences, fitted exactly. It is accepted only if it predicts the held-out terms; refuted conjectures are kept as certificates, and refinement adds sequences. |
| Self-generated curriculum | `concepts.variants` | Variants with one condition dropped are analysed, and their named summaries are stored with the variant as origin |
| Broader witness templates | `witness.py` | Coordinates quadratic in the size (with at least 4 sizes), and predicate templates, where the special cells are the ones satisfying a predicate, so their number can grow with the size |

## Necessary information (Daniel's V16–V27)
| Item | Where | What it does now |
|---|---|---|
| V27 construction rule | `compare` (hole merging), witness fitting | What is forced equal is merged into one hole; what is constant across sizes is fixed |
| Lemmas (V17) | `concepts.indispensable_conditions` | Indispensability is tested recursively, inside quantifier bodies |
| Certified switching (V20) | `reformulate.drop_redundant` | A switch needs cost(original) > cost(restated) + cost of the transformation, measured on small cases (empirical, and stated as such) |
| Transport through definitions (V16) | `reformulate` | A return obligation: the restated problem must agree with the original on every small case |

## Hand-written items derived
- **The four numeric families are off by default.** The verb relations now use the same evidence standard (at least
  3 checks), and they cover what the families did: O05 (Fibonacci) and O10 (Catalan) are now described by verbs.
  `PSOLVE_FAMILIES=1` turns the families back on, for ablation.
- **The quantity grammar is replaced** by random composition from the problem's own constants (above). Only "what an
  object is made of" stays declared.
- **Naming anchors are found up to negation equivalence** (`push_not`). More conditions take the two quantifier shapes,
  instead of the shapes being matched only literally.
- **Direct evaluation's share is no longer fixed:** half the budget when there are interleaved unbounded searches,
  otherwise from the engine's own record (10–35 %).

## Engineering fixes
- The Qwen format guide now shows `named`, real numbers, sets of integers, and divisibility in a minimum.
- Named summaries are rebuilt from their stored recipe.

## Test (only the problems these changes reach: 18, at 60 s each)
- **18/18, with the numeric families off.**
- **C09** gave its answer as "search" (not proved) at 60 s; V105 proved it at 90 s.
- **Random composition rediscovered O03's key fact by itself:** the number of entries whose place equals their value
  (fixed points) is a sufficient summary.
- **Not exercised by these problems:** reformulation by dropping conditions, accepted conjectures, and template
  transport. Nothing in them triggered these: no condition was both redundant and costly, and no conjecture was needed.
- **Self-record:** the necessary-information stage has not paid in 6+ attempts, so it now gets less time. That is the
  self-application working as designed; its value is discovery, not answers.

## Still not built
- Symmetry orbits in search; lazy ordering by score; polynomial proofs beyond quadratics.
- Turning sample-checked assumptions into proofs.
- The adapters from older engines; the research-register items.
- Qwen and held-out runs.
