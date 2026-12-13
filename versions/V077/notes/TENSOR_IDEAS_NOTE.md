# Shape of a Problem · What transfers from the tensor-geometry papers

13 December 2026 · Research note for Daniel · Supplements the [V77 design note](V77_DESIGN_NOTE.md), the V76 handover and the tensor geometry review · Exploratory

## Summary

Five recent papers on the geometry of Strassen's asymptotic spectrum are long, unreviewed, and in places explicitly conditional on one another. Their headline theorems may not all survive. Their **methods**, however, contain reusable patterns that map closely onto this programme. Nine are catalogued below, ranked by value to the programme. Two were tested here: the small-certificate pattern (in the V77 design note) and a new discovery task built from a coset construction (§3).

The most important points:

1. **Obstructions appear on few points.** Kirchberger's four points in the plane, the four-point inequality that separates tree metrics from Euclidean ones, and the three-point triangle tensors are all instances. Certificates for V77 should be searched for at bounded size.
2. **"The price of sharing" gives counting bounds.** Forcing independent choices to agree has a price. If each local move pays at most f, the price divided by f bounds how many moves, or how many objects, are possible. This is the cost-theorem template Strand A has been looking for, and it gives Daniel's "link through b" a cost model.
3. **The coset task worked and failed in an informative way.** With moves limited to subgroup, translate and union, the engine rediscovered the published 35-point structure in five dimensions, which is optimal for that language and beat greedy search. In four dimensions the same language is provably capped at 14, below greedy search's 16 and the known 17. A divisibility-and-size witness says the language must change.

## 1 · The sources and what is used from each

| Paper | Claim | Status | What this note uses |
|---|---|---|---|
| OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors* (24 Nov) | Compatible tensor prices exist on Hilbert space; shared label costs mean width | Unreviewed; one restricted part in Lean | Patterns 1, 2, 3, 6 |
| OpenAI, *Arithmetic tensor geometry* (11 Dec) | Two-error lower bound across places of a number field | Unreviewed; tensor bounds outside Lean | Patterns 5, 6, 9 |
| OpenAI, *Matrix multiplication exponent is 9/4* and *Sunflowers* (24 Nov) | Lower bounds via prices | Unreviewed; partly in Lean | Patterns 2, 6 |
| Tomar, *Euclidean prices for tensors and graphs* (hexagon 2612.00226v4) | Strassen region, graph tensors, Shannon capacity | Parts I–II conditional on OpenAI preprints; Part III unconditional | Patterns 4, 7; §3 task (construction verified here) |
| GPT-6, Claude, Gemini, *Explicit spectral points and the rank metric* (hexagon 2612.01168v1) | Known explicit spectral points give only tree metrics | States that no human has checked it | Pattern 8 |
| Anthropic (Claude), *VP ≠ VNP over every field* (hexagon 2611.00954v1) | Superpolynomial permanent lower bound | Unrefereed; Lean claimed | Pattern 7 |

Nothing below depends on these headline theorems being true. Each pattern is used either as a classical result restated, or as a design idea to be tested on the programme's own tasks.

## 2 · Nine transferable patterns

### P1 · Obstructions live on few points *(tested; V77 core)*

- **Source.** Kirchberger: separability fails on at most d + 2 points. Tree metrics are characterised by a four-point condition, and the Euclidean square violates it: the multi-model paper's gap (√2 − 1)/2. Cut tests miss three-way structure: the triangle tensors in *Arithmetic tensor geometry*.
- **Project form.** Every class of explanations has a *dual Helly number*: the largest certificate it can need. Implication certificates between V77 questions need at most that many points.
- **Evidence.** 90 implications on V76, each certified with at most 2 data points; constructed three- and four-point obstructions that pairwise checks miss (V77 design note).

### P2 · The price of sharing bounds counts *(new; Strand A cost template)*

- **Source.** The sunflower proof makes r independently chosen words agree through local tests. Turning independent labels into one shared label costs at least ρ log N. If each local test costs at most f, then ρ log N ≤ k f, which bounds the family size N. The matrix multiplication proof treats a rank decomposition as *one shared label* (the term index) that must pay for the three wires it reproduces.
- **Project form.** A lower bound on discovery work has the shape *(price of what the obligation forces to be shared) ÷ (largest price any single elementary move can add)*. This is a potential-function argument. Its strength comes from choosing the price to fit the obligation.
- **Application to Daniel's divisibility link.** In "a | b and b | c, find a link from a to c", b is a shared hub between two relations. The paper's geometry gives the general rule: **an intermediate object pays for itself only through sharing.** One label shared by three sites costs half a triangle's perimeter, while three separate links cost the whole perimeter. A hub that serves a single relation saves nothing.
- **Test.** For V72's combined parity questions, take cut rank (log state count) as the price. Check whether "price needed ÷ largest price per reading" reproduces V72's lower bounds on readings. Then try the mean-width price on V76-style geometric families.

### P3 · Design probes that pay either way *(new; V77 query rule)*

- **Source.** The Euclidean paper's routing protocol: a failed local test permits a local replacement, and a successful one identifies a link whose effect on later prices pays for its use.
- **Project form.** Before asking a question, state what each answer buys. One answer should certify an implication or exclude a class (P1). The other should give a counterexample that changes the representation. Charge each query against a potential, such as the number of possible answer patterns, and drop questions where one answer buys nothing. This sharpens the supplement's "what does a failed test purchase?"

### P4 · Relaxation ladders, with the place each rung fails *(Strand A exemplar)*

- **Source.** Tomar bounds graph-tensor exponents through a ladder: metric, Ptolemaic, CAT(0), then the true exponent. He certifies where each rung is exact, and exhibits a configuration in a product of two trees where the needed inequality fails. Section 7 maps exactly where the certification method stops working.
- **Project form.** This is witness-driven escalation at research level, with an explicit failure witness for a rung. Adopt the practice: **for every method, publish the boundary where its certificates stop**, as V63 did for the progression ceiling.

### P5 · Averaging over cuts works for linear structure only *(new; profile measure)*

- **Source.** *Arithmetic tensor geometry*, Gaussian cut formula. For tensors of abelian group codes, the price equals the average, over random hyperplane cuts, of the log of the state-space size at the cut (a trellis state count). For general tensors this fails: the little Coppersmith–Winograd tensor has the same cut ranks as a shared index but a different price.
- **Project form.** Strategy guide §5 asks for "exact deterministic state count" across cuts. For linear (Fourier-type) problems, cut state counts averaged over random cuts form a genuine invariant. For nonlinear problems they are only a lower bound. It is the same Crofton-type integral the V76 supplement uses to weight explanations.
- **Test.** Classify V77 families as linear or nonlinear in advance. Predict that cut-averaged measures guide question choice well only on the linear ones.

### P6 · Uniform certificates, amplification and the limits of reuse *(V66 and amortisation)*

- **Source.**
  - *Polynomial certificates* must keep their bound at **every** parameter assignment, so a single certificate covers a whole family.
  - Tensor powers amplify even a shrinking per-copy gap.
  - In the boundary argument, error bounds improve with the number of tiles while external interaction grows only with the boundary.
  - Conversely, the matrix multiplication and VP ≠ VNP proofs both show that a hypothetical saving would *compound* under reuse until it violates a counting bound.
- **Project form.**
  - Certify rules over parameter families, not instances (V66).
  - Expect reuse to amplify small advantages when cross-instance interaction scales like a boundary.
  - Use the compounding argument as a sanity bound on any claimed reuse speed-up: if a saving could be iterated, it must eventually contradict a known lower bound.

### P7 · Win in both cases of a dichotomy *(new; engine design)*

- **Source.** The Anthropic paper proves that at least one of two structural hypotheses holds (flat or contracting), gives a proof for each case, and never decides which one is true.
- **Project form.** When the engine cannot tell whether a cheap certificate exists, branch on the dichotomy itself, not on the input. For example: either a bounded-size certificate exists (P1), or the structure is tree-like and plain decomposition is complete. Prepare a method for each branch. This replaces "search until something works" with "show one of two things must hold".

### P8 · Explicit witnesses can be provably too weak *(tree versus crossing structure)*

- **Source.** The multi-model paper shows that every previously known explicit family of spectral points produces only tree metrics, a fixed distance from the Euclidean square. New existence theorems were needed for crossing structure. Its finite algebraic certificates for "not a price" transfer between fields with the same characteristic.
- **Project form.** Decompositions along a tree (laminar cuts, the programme's tree composition and residual interfaces) cannot represent crossing interactions, and the gap can be measured. When a family needs crossing cuts, say so and do not expect tree-structured witnesses to suffice. The field-transfer result matches V62's modular certificates and V64's note that proof degree can depend on characteristic.

### P9 · Combine size with divisibility *(tested; Strand A rung)*

The rounding rung from the V77 design note: Chvátal–Gomory {0, ½} cuts, the exact-cover analogue of the arithmetic paper's two-error principle. It refuted every odd-component instance that defeats parity and the LP relaxation, and was correctly silent on feasible controls. It cost far more than plain search.

## 3 · New discovery task: coset constructions for independent sets

**Why this task.** Tomar's unconditional Shannon-capacity bound comes from an explicit set: a union of five cosets of a cyclic subgroup of Z₇⁵. My independent check found all 35 points pairwise separated, so the set is independent in the fifth strong power of the complement of the 7-cycle. The task is a good test of the programme's moves:
- the answer is easy to check;
- the winning structure is built from *collect, repeat, translate, union*;
- necessary-information ceilings are available. A union of k cosets has 7k points, and the Lovász bound gives θ(C̄₇)^d, about 19.8 for d = 4 and 41.9 for d = 5.

**Engine.** It uses only those moves. It tries cyclic subgroups in a generic order (most compatible cosets first), searches the coset compatibility graph with a fixed node budget, and stops at the language's proven ceiling. The baseline is randomized greedy maximal independent sets. Every reported set is re-verified pairwise.

| d | Vertices | Lovász ceiling | Coset-language ceiling | Engine best | Subgroups tried (of separating) | Greedy best (restarts) | Known α |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 2,401 | 19 | 14 | 14 | 1 of 128 | 16 (500) | 17 |
| 5 | 16,807 | 41 | 35 | **35** | 881 of 1,360 | 32 (200) | ≥ 35 |

**Reading.**

- **Five dimensions.** The engine found a 35-point set with generator (1, 1, 2, 2, 3), the published generator (3, 2, 2, 1, 1) with coordinates reordered. 35 is the best any union of cosets of an order-7 subgroup can achieve, since 42 exceeds the Lovász bound of 41. Greedy search reached 32. The search took 18 million clique nodes, about 65 s on the linked computer and 42 s in the cloud workspace, against 3–6 s for greedy. Greedy was not given equal time.
- **Four dimensions.** The language's ceiling is 14, which greedy beats with 16, and the true maximum is 17. The *witness* is pure necessary information: sizes in the language are multiples of 7, and 7 does not divide 17 (nor 15 or 16). So no amount of search inside the language can succeed, and the move set must grow. Natural candidates are products with the two-point independent set {0, 3}, which give 16, and unions of cosets plus single points.
- **Status.** The language was taken from the paper, so this is a *rediscovery with a supplied grammar*, like E1–E6 in the V63 addendum. The value lies in the exact ceilings and in the failure witness in four dimensions, which is the programme's core mechanism on a real problem. No new capacity bound is claimed.

**Proposed use.** A Strand A or C task with a frozen protocol:
- **Regression.** Recover 35 in d = 5 and diagnose the language failure in d = 4.
- **Held out.** Complements of the 9- and 11-cycles, where Tomar reports open questions and Zhu-style constructions.
- **Rule.** The engine may add a move only when a ceiling witness proves the current language insufficient.
- **Comparisons.** Greedy and local search, the counting bounds, and the published constructions as references.

## 4 · Priorities

1. **V77:** P1 certificates, P3 pays-either-way queries, and the three- and four-point families. This is already designed in the V77 note.
2. **Strand A theory note:** P2 (price of sharing) as the cost-theorem template, applied first to V72's parity questions; P5 (linear versus nonlinear cut aggregation); P8 (tree versus crossing).
3. **Next engine task:** the coset task with witness-triggered move growth (§3), plus the rounding rung on fresh exact-cover families (P9).
4. **Methodology:** map each method's certification boundary (P4); bound reuse claims by the compounding argument (P6); consider dichotomy branching (P7).

## Limits

- All source papers are unreviewed. Several are conditional on each other, and one says no human has checked it. Patterns are used as ideas to test, not as established results.
- The only external claim verified here is the 35-point construction. The coset engine's language came from the paper. The greedy baseline is simple and was not given equal time.
- P2–P8 are untested proposals except where a test is listed. P2's application to Daniel's link is an analogy until the V72 test is run.
- No stop rule, negative result or earlier claim is superseded. Qwen stays paused and the human pilot stays with Daniel.

## Reproduce

From this folder, with NumPy:

    python coset_discovery.py outputs

This writes `outputs/D_coset_discovery.csv`. Timings appear only on screen. The V77 checks script is described in the design note.

## Sources

- OpenAI, [Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf); [Arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf); [The matrix multiplication exponent is nine fourths](https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf); [An exponential bound for sunflowers](https://github.com/openai/math/blob/main/preprints/An-exponential-bound-for-sunflowers-November-24-2026/paper.pdf).
- T. S. Tomar, [Euclidean prices for tensors and graphs](https://hexagonmath.org/2612.00226v4), hexagon:2612.00226v4.
- GPT-6 Astra, Claude Opus 5.5 and Gemini 4 Neon, [Explicit spectral points and the rank metric](https://hexagonmath.org/pdf/2612.01168v1), hexagon:2612.01168v1.
- Anthropic (Claude), [VP ≠ VNP over every field](https://hexagonmath.org/pdf/2611.00954v1), hexagon:2611.00954v1.
- Classical background as cited in the V77 design note: Kirchberger, Helly, Lovász's θ function, Chvátal–Gomory, Caprara–Fischetti, Edmonds.
