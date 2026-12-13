# Shape of a Problem · V77 design note

**Certificates between questions, and the rung after modular proofs**

13 December 2026 · Input to the frozen V77 protocol · Exploratory, on exposed and constructed cases only · Supplements [MASTER_HANDOVER.md](../MASTER_HANDOVER.md) and the [tensor geometry review](../Tensor_Geometry/Tensor_Geometry_Review.md)

## Summary

1. **Implication certificates are provably small.** In a class of explanations, the largest set of observations ever needed to show that no explanation fits is a fixed number of that class: its *Helly number*. For straight cuts in the plane it is 4 (Kirchberger). So every certificate that one question's answer forces another's needs at most 2 original data points. On the four V76 cases, all 90 such implications were certified: 81 with one data point and 9 with two.
2. **Pairwise links are not always enough.** On the V76 cases, pairwise checks already capture every constraint, which is why the questions form chains. But simple configurations hide constraints that only three or four points reveal. V77 must include such families.
3. **"Combine, bound, round" is the natural rung after modular certificates.** It combines divisibility with the 0/1 bounds, which signed covers ignore. Generic half-integer rounding cuts refuted every odd-component instance where parity and the LP relaxation pass. They stayed silent on every feasible control, and recovered the hidden odd components without graph knowledge. They cost far more than plain search. This is a capability result, not a speed result.

Recommendation: build V77 around **Helly-bounded certificates**. Treat the rounding rung as a separate Strand A question. It does not reopen the policy stopped at V65.

## 1 · Certificates for "this answer forces that one"

**The principle.** The supplement certifies "q = 1 forces p = 1" by showing that no explanation answers p = 0 and q = 1. Kirchberger's theorem bounds how much evidence that proof can need. Finite sets in d dimensions are strictly separable by a hyperplane exactly when every subset of at most d + 2 points is. In learning theory the general quantity is the **dual Helly number**, also called the *strong consistency dimension*: the smallest k such that every unrealisable labelled set contains an unrealisable subset of at most k examples. It already appears in work on proper learning and on learning from equivalence queries. The two queried points are always in the certificate, because each is ambiguous on its own. So the certificate needs at most k − 2 data points.

**On V76.** All 28 ambiguous questions, all ordered pairs, smallest certificate by exhaustive search over data subsets:

| Case | Ambiguous questions | Certified implications | 1 data point | 2 data points |
|---|---:|---:|---:|---:|
| integer_fee_2_7_0 | 8 | 28 | 24 | 4 |
| integer_fee_2_7_2 | 4 | 6 | 6 | 0 |
| integer_fee_2_9_0 | 8 | 28 | 26 | 2 |
| integer_fee_2_9_2 | 8 | 28 | 25 | 3 |
| **Total** | **28** | **90** | **81** | **9** |

The supplement's two-line proof, that (4,8) is forced via the midpoint of (2,4) and (3,6), is one of the one-point certificates. Each certificate is a proof object that a person can check by drawing at most four points.

**Pairwise is not always enough.** On all four V76 cases the patterns allowed by pairwise checks equal the true feasible patterns (9, 5, 9 and 9). Two constructed configurations show the general gap:

| Configuration | Feasible patterns | Allowed by pairwise checks | Missed by pairwise |
|---|---:|---:|---|
| Three collinear points | 6 | 8 | 010, 101 |
| Four points in convex position | 14 | 16 | 0101, 1010 |

These are the three- and four-point obstructions that Kirchberger's bound allows. They are the same phenomenon as V71's groups that force a question when no pair disagrees, the graph pairs that 2-WL could not separate in the V63 addendum, and the tensor paper's triangle tensors that agree on every two-way cut.

**What V77 should add.**

- **State each family's dual Helly number in advance** (straight cuts in d dimensions: d + 2) and test the prediction that no certificate exceeds it. A family with no finite bound is a useful hard control: then no certificate size is promised.
- **Return certificates, not just verdicts.** Search data subsets of size up to k − 2 before a full feasibility call. Charge that search.
- **Include configurations whose answer structure is a partial order with genuine three- and four-point constraints.** Report what pairwise chains miss and what the bounded search recovers.
- **Measure sharing exactly.** Compare the number of feasible patterns with 2^m. A chain of m questions has m + 1 patterns. This replaces per-question probabilities as the guide to how much one answer can settle. It is an analogy with the tensor paper's shared-index price, not an application of its theorem.

## 2 · The rung after modular certificates

**The principle.** V62's modular certificates use divisibility alone, so a signed cover, with negative choices, defeats them. The arithmetic tensor paper's central device pairs divisibility with size: a nonzero integer divisible by 2^q is at least 2^q. In exact cover the size information is 0 ≤ z ≤ 1. Here is the three-triangle bridge:
- Within each triangle, the vertex equations sum to 2 × (internal edges) + bridge = 3. With the bridge in {0, 1}, it must equal 1.
- At the centre, the three bridges sum to 1. Contradiction.

In standard terms these are Chvátal–Gomory cuts with multipliers in {0, ½} (Caprara and Fischetti). They include Edmonds' blossom inequalities, which have Chvátal rank one for matching, and they correspond to Tutte's odd components. Finding a violated {0, ½}-cut is NP-hard in general.

**Test.** Instances are V64-style: r hubs and r + 2 odd cliques of sizes 5 and 3, each with one port joined to every hub, and controls with r cliques. The engine saw only anonymised incidences. The rung solves the LP relaxation, adds the most violated half-integer cuts over odd item subsets of size at most 5, and repeats.

| Instance | Cover exists | Parity consistent | LP feasible | Rounding verdict (rounds) | Hidden odd components among cuts | Plain search nodes | Subsets scanned |
|---|---|---|---|---|---:|---:|---:|
| Bridge: centre + 3 triangles | no | yes | yes | refuted (1) | 2 | 6 | 372 |
| r = 2, k = 4 | no | yes | yes | refuted (2) | 4 | 35 | 18,768 |
| r = 3, k = 5 | no | yes | yes | refuted (2) | 4 | 788 | 89,056 |
| r = 4, k = 6 | no | yes | yes | refuted (3) | 6 | 3,143 | 304,668 |
| Controls r = 2, 3, 4 | yes | yes | yes | no cut found | 0 | 6, 9, 14 | 372 to 16,644 |

In one local run the largest refutation took about 1 s against 16 ms for plain search.

**Reading.** On these instances the rung is strictly stronger than parity and the LP relaxation, sound on the controls, and it rediscovers odd components from incidences alone. It also costs far more than search, for the same reason V65 stopped: brute-force subset scanning grows quickly. A fair successor would use a polynomial blossom separation (where the structure allows it) or a {0, ½} heuristic, and would face Tutte's test, which V64–V65 already use as a specialist baseline. Infeasibility was judged by the LP solver and confirmed independently by exact search; no exact Farkas certificate was extracted.

## 3 · Smaller items

- **Olympiad transfer (V78–80).** Include a number theory problem. Code whether solutions use the *size against divisibility* move. It links Daniel's divisibility proposals (V70, V73), the V63 determinant argument and the new arithmetic tensor papers.
- **Amortisation (V66, V76).** Report cost per copy as the number of reused tasks grows. The asymptotic spectrum is the exact theory of per-copy cost, and this makes "equal opportunity to amortise" measurable.
- **Invariance (V68).** The periods paper's key move, that every relation survives the monodromy group, is V68's question at research scale. It is worth a reading note, not an experiment.

## Limits

- The V76 results use exposed regressions and confirm a classical theorem's prediction. They are not fresh evidence about which question to ask.
- The constructed cases and the rounding-rung instances were chosen by the author of this note.
- The tensor-paper links in §1 and §3 are analogies. The OpenAI tensor and arithmetic papers are unreviewed, and their general tensor bounds are outside OpenAI's Lean checks. Every proposal here rests only on Kirchberger, Helly, Chvátal–Gomory, Caprara–Fischetti, Edmonds and Tutte.
- No stop rule, negative result or earlier claim is superseded. Qwen stays paused and the human pilot stays with Daniel.

## Reproduce

Requires Python 3.10 or later, NumPy and SciPy (§2 only). From this folder:

    python v77_design_checks.py ../Tensor_Geometry outputs

This regenerates `outputs/A_implication_certificates.csv`, `B_pairwise_vs_patterns.csv`, `C_rounding_rung.csv` and `run_log.txt`. Two runs gave byte-identical CSV files. Timings appear only in the log. `SHA256SUMS.txt` covers every file.

## Sources

- Kirchberger's theorem and its d + 2 bound: Lángi and Naszódi, [Kirchberger-type theorems for separation by convex domains](https://www.math.u-szeged.hu/~zlangi/publications/separation.pdf); De Loera et al., [The discrete yet ubiquitous theorems of Carathéodory, Helly, Sperner, Tucker, and Tverberg](https://arxiv.org/pdf/1706.05975).
- Dual Helly number and strong consistency dimension: Bousquet, Hanneke, Moran and Zhivotovskiy, [Proper Learning, Helly Number, and an Optimal SVM Bound](https://arxiv.org/abs/2005.11818); [Online learning with simple predictors](https://arxiv.org/pdf/2102.01646).
- {0, ½}-cuts, blossom inequalities and separation hardness: Caprara and Fischetti, [{0, 1/2}-Chvátal–Gomory cuts](https://doi.org/10.1007/BF02592196); Koster, Zymolka and Kutschka, [Algorithms to separate {0, ½}-cuts](https://opus4.kobv.de/opus4-zib/files/953/ZR_07_10.pdf); [Chvátal rank one of the perfect matching polytope](https://arxiv.org/pdf/1207.5813).
- OpenAI, [Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) and [Arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf). Unreviewed preprints.
