# The Shape of a Problem · V64
## What does a failed proof tell us to construct?

12 December 2026 · Framework, internal proofs, development results and a frozen V65 trial

**A blocking witness can tell us which combinations of choices a stronger proof must keep track of. It can also be misleading about the price of doing so.** In a family derived from the V62 bridge example, deciding one choice at a time before using additive contradictions requires exactly as many choices in the worst case as there are hubs. Counting pairs resolves one version at degree two for arbitrarily many hubs. With just two more triangles, even the entire degree-two test can fail.

The cheaper solution for a mathematician who recognises the graph is to count odd components. On the six-hub development case where the pair proof works, the guided engine spent 710,068 work units against 9,314 for ordinary search. This is a reason to charge for discovery. It supplies no positive evidence for a speedup.

[Proofs and boundaries](COST_THEOREM.md) · [Prior work](LITERATURE.md) · [V65 protocol](PROTOCOL.md) · [Reproduction](README.md) · [Claim ledger](CLAIM_LEDGER.tsv)

### 1 · Framework

Fix the input encoding, task, admissible outputs and proof checker. A **grammar** specifies the initial objects, their types, legal construction rules, terminal observations or certificates and cost model. Its language consists of the finite expressions those rules generate. Distinguishing power is relative to the task. Two points are indistinguishable if every legal observation agrees. In search problems, several inputs can share an answer only when their admissible answer sets have a common element. For a refutation task the relevant question is whether any accepted negative certificate exists.

A **blocking witness** is checkable evidence that all members of the specified language fail a specified obligation. It can be a symmetry relating two points, a set of outputs closed under all operations, or a solution to equations respected by all proofs in a class. The term “dual” here describes this logical role. There is no assumed common linear-programming dual. A time limit reports incomplete work. Even existence of small, efficiently recognisable witnesses requires proof for each class.

An **escalation rule** maps the input, a verified witness and the remaining resources to a new construction or to continued search. State the additional property required, enumerate possible constructions aimed at it, test the property, then verify the actual answer. A decisive test must account for *other* witnesses. Excluding one false solution leaves the possibility of a second one. Compare the remaining work saved with all fees for diagnosis, construction, unsuccessful attempts, reconstruction and checking. Probability can inform that comparison when calibrated evidence exists. V64 fits no probabilities.

### 2 · Three worked examples

These are three examples of the same logical question in different settings. They do not constitute a proved hierarchy by inclusion.

| Source | What is blocked | What to verify | Specification for a next step |
|---|---|---|---|
| V53 | Unary diagonal tests from the named relations cannot separate x and y | A bijection preserving every named relation carries x to y | Find legitimate additional information which the symmetry does not preserve, or an answer invariant across the orbit |
| V58 | No finite expression in the given gates realises the desired pattern on the chosen inputs | A set contains every primitive column, is closed under every gate, and excludes the target | Seek a new primitive outside that set or an operation that can leave it |
| V62 | No additive modular refutation exists on the given residual incidence | Integer weights z on choices satisfy Az = 1, entrywise | Exploit a constraint absent from these equalities, such as exclusivity, Boolean range, a conditioned obligation or positivity |

**V53.** If all primitives commute with renaming, so do converse, intersection, composition and testing the diagonal. No longer expression built only that way can separate automorphic points. For finite permutations, positive words already suffice to describe the orbits of the automorphism group through their return tests. Indeed inverses are positive powers. Equal stabilisers give a well-defined equivariant bijection gx ↦ gy on the generated orbits, extended by its inverse on the other orbit when distinct and by identity elsewhere. In the chain 2 → 1 → 0 → 0, points 1 and 2 have the same positive return answers, but only 1 has a predecessor. Failure of a smaller language can leave room for a construction already available in a larger one. An arbitrary label that breaks symmetry may change the task and must be justified.

**V58.** On fixed inputs start with the primitive answer columns and close under coordinatewise gates. Structural induction gives containment, and recording parents gives the converse for the least closure. A closed superset suffices for rejection. For a concrete parity example, affine functions on the four binary points 00, 01, 10, 11 have even total parity. The pattern 0001 is missing. Pointwise conjunction of the coordinate columns gives it. This example explains a possible escape. In general, leaving the closure need not reach the target, and the closure can have exponential size.

**V62.** If a signed cover z exists, any h annihilating the columns of A modulo m also annihilates Az = 1. This is an obstruction to every such contradiction even when the modulus is unrestricted. Every true cover is a signed cover. The check says nothing by itself about true feasibility. Conversely, if a single monitored child has a signed cover, a cut requiring all its children to close immediately by additive contradictions is blocked. This is the exact scope of the engine’s second trigger. Another cut might succeed.

**What the three examples rule out.** “Every language has a witness” is a research hypothesis when efficient certificates are intended. For instance, an unrestricted program language can encode whether a given computation ever halts. A uniform sound, complete, decidable checker for finite non-halting certificates would let us dovetail certificate enumeration with execution and decide halting. Scope the claim to named classes.

### 3 · What the engine actually constructed

A signed solution reduced modulo two selects an odd number of incident choices at every item. If this is one everywhere, it gives a true cover. Otherwise some row has at least three odd choices. Compare all locally legal singleton selections with this extra pattern.

**Local experiment without a product template.** Starting with the individual choice indicators, the search in explore.py forms complements, symmetric differences and unions. It retains one expression per observed truth vector. The target is any expression false on every singleton and true on the odd pattern. A separate classifier evaluates the returned function on all assignments to its leaves. On 14 impossible triangle development graphs it returned 14 separators. Twelve were exactly products of two distinct choices. The other two were different separators. For example, complementing the union of the complement of a with the symmetric difference of a and b gives a AND b. No conjunction or requested pair was in this local menu.

An affine-only language cannot do this on an odd vector. Such a vector is the sum over the binary field of an odd number of singletons. Every affine function respects this odd sum. Conversely any two selected coordinates yield a separating quadratic. Thus the least polynomial degree for this particular local separation is exactly two. It does not follow that a global refutation has degree two. The four-extra-triangle example proves that implication false.

**Scored implementation.** The main algorithm gets more structure. We offer the role of an auxiliary choice a and a summand b, and ask for a transformation respecting every one-hot sum. The engine found a XOR (a OR b), which equals (1−a)b. Its expansion differs from ab by a base equation over the binary field. We supplied the compiler that introduces shared pair coordinates, reduces conflicts and performs elimination. The engine did not independently invent that whole method. The separate local experiment has no access to this compiler. A direct-product control and an ungated control test how much the extra machinery costs. For the details see [protocol](PROTOCOL.md).

### 4 · Development record

| Hubs | Extra triangles | Ordinary search | Guided cost | Outcome of guided search |
|---:|---:|---:|---:|---|
| 6 | 0 | 555 | 555 | Found cover before escalation |
| 6 | 2 | 9,314 | 710,068 | Quadratic proof |
| 6 | 4 | 12,373 | 2,295,339 | Projection inconclusive, search refuted |
| 7 | 2 | 20,052 | 1,569,369 | Quadratic proof |
| 7 | 4 | 25,473 | 4,027,686 | Escalation budget exhausted, search refuted |

All are deterministic work proxies from [dev.json](dev.json). They describe the listed orderings only. The 21 models use 1–7 hubs and gaps 0, 2, 4. The explicit countermodels in moments.py verify 192,192 original and multiplied equations in 24 further parameter combinations, covering 3–10 hubs and gaps 4, 8, 12. They also check symmetry, diagonal entries and conflicts. Independent checks rejected a damaged proof and a zero fake witness. Ten methods agreed with exact enumeration on 120 small random systems. The small systems usually finish before escalation. Additional tests directly exercised the projection, three longer paths and the external reference on development data.

**Corrections kept.** A first proof logger failed to add the base row back when transforming by (1−a)b. The independent checker rejected it. An overstrong induction assumed every legal edge preserves a signed cover. In the two-hub four-triangle graph only 12 of 20 first edges did. The proof now supplies one surviving reply per query. A proposed two-hub countermodel failed the multiplied equations. The correct construction uses three hubs and records the exception. An initial implementation of the explicit model also indexed edges in the wrong order. The conflict checks exposed the error. The solver, tests and corrected proofs were frozen after these development corrections.

### 5 · Placement review

The table uses the earlier claim ledgers and the reports behind the three main examples. It records relevance, without regrading the original proofs.

| Records | Placement confirmed or refined | Reason and retained limits |
|---|---|---|
| V36–39 | B background, also A | Witness prices and rank drops, hidden conditional interactions, compact equation recovery. Local witness bounds can miss location cost. Commitment can lose. Ordering and caps mattered. |
| V40–41 | A and B background | Translation classes and continuation rows specify summaries. One-step eligibility failed. Interleaving can matter. |
| V42–46 | B background with model-specific A results | Forced pauses, unbounded returns, exit budgets and later-visit summaries. Few states do not bound revisits. Fixed prefixes may miss a gap. |
| V47–48 | B background | Stopping and threshold certificates. A root plateau is insufficient. Direct dynamic programming beat price guidance on parity. Keep the V47 register open. |
| V54–56 | A and B | Shared witnesses, variable identification, generating examples. Seed saturation, fitting and timing costs, and 8,890 versus 8,889 questions for augmented versus random pools remain negatives. |
| V59–61 | B with some A | Adaptive planning, first informative intersections and proof cost. Keep reversals under weighting, fixed-pair wins, false external singletons, full-table dependence, V61 primary loss and matched tie. |

V53’s reversal at 64 operations and calibration failure, V57 omissions, V58 law-count losses, V62’s scheduler collapse and growth caps and V63’s direct enumeration win all remain in force. The earlier Qwen results establish no neural advantage. The [research direction](RESEARCH_DIRECTION.md) retains the inactive register. There is no new model, human or Olympiad trial.

### 6 · Decision

Strand A has an internal cost separation in a restricted model. Prior work makes a broad claim of inventing algebraic lifting inappropriate. Focus the project on when a verified witness justifies the **cost** of applying a known or constructed operation. V65 should run both frozen blocks before revising the method. The development loss does not count toward the two-trial stop rule.
