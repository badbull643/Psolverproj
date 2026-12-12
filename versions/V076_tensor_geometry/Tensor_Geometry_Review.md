# Can tensor geometry help us choose the next question?

**Shape of a Problem · Reading note and exploratory experiment · 12 December 2026**  
Prepared for Daniel · Supplement to V76 · The V77 trial remains open

**Recommendation.** Test whether a score can suggest an ordering of questions that the solver can then prove. On the four exposed V76 examples, 28 unresolved questions fall into four chains. Within each chain a single answer can settle several others. Geometry proposed the order, elementary inequalities certified every link, and ordinary binary search then sufficed. The important discovery target is the implication between questions. A probability near one half is only one way to find a promising question.

## 1 · What the paper contributes

I take the reference to be OpenAI’s [Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf), 24 November 2026 edition. I read the theorem, examples, proof strategy and relevant technical sections from the manuscript source. This is an applicability review. I did not independently verify the long proof or run Lean. The [repository note](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/README.md) describes a conditional formalization of the mean-width identification.

**A common bit and three separate bits behave differently.** Put three sites at the corners of a unit equilateral triangle. Send an independent bit along each edge and the paper’s price is 3. Give all three sites copies of the same bit and the price is 1.5. This distinction matters for a solver whose subproblems share information. Simply adding up the information requested by each subproblem can count the same dependency several times. The numerical example concerns tensors. Measuring the cost of shared work in our engine separately would require an explicit computational model.

The [main theorem and examples](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex) place indices at sites in a real Hilbert space. A spectral point takes direct sums to sums and tensor products to products, and cannot increase under local linear maps. A scaled base-two logarithm gives a price H. A binary wire costs its length. One q-valued label shared across a finite nonempty set S costs

$$H(\Delta_S(q))=W(S)\log_2 q,\qquad W(S)=\sqrt{2\pi}\,\mathbb E_g\max_{s\in S}\langle g,s\rangle,$$

where g is standard Gaussian in the finite span. W is normalized mean width. In the plane it is half the convex hull perimeter, with a segment assigned its length. Adding an interior point leaves W unchanged. The substantial tensor claim is that these prices extend compatibly to **all** placed tensors, over any field, subject to the spectral rules. Averaging logarithms of matrix ranks across cuts can recover certain prices while losing the sum rule.

**Two possible uses have different evidential requirements.**

- **Direct obstruction.** If an allowed construction has a faithful encoding by restrictions of a resource tensor, then a strictly higher target price rules it out. For a product of resources compare against the sum of their prices. This would give the programme a numerical failure witness. It still leaves the task of constructing an affordable stronger operation. Our present questions, branch costs and proof searches have no such encoding here. There is no inference about unrestricted circuit complexity or the parked slack conjecture.
- **Method for discovery.** The paper’s [protocol](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/protocol.tex) and [compression argument](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/compressor.tex) use local tests, replacements and a potential to account for probing in a contradiction argument. A useful design question for us is what a failed test purchases. Can it certify an implication, exclude a whole class, or supply a counterexample that changes the next operation? The paper's accounting does not automatically pay for our probes.

## 2 · From V76 intervals to a measure on candidate rules

V76 required one scalar comparison to split every group G the remaining solver cannot finish. For a direction u, group G demands

$$\min_{x\in G}u\cdot x\le t<\max_{x\in G}u\cdot x.$$

The length of this interval averaged over directions is proportional to W(G). **The solver needs the intersection.** Even two wide intervals can be disjoint. For example, at a fixed direction the intervals [0,3) and [4,7) each have length three and no shared threshold.

Here is a tractable special case. Suppose one affine comparison explains all labels. Write A for the nonempty set of observed zeroes and B for the nonempty set of observed ones. Predict zero when the projection is at most t. A finite valid cut can be moved to leave a strict gap. Let

$$D=\{b-a:b\in B,a\in A\},\quad M(A,B)=W(D\cup\{0\})-W(D).$$

**Identity.** Up to a dimension-dependent constant, M measures the compatible cuts when directions are isotropic and thresholds are measured by length. In the plane,

$$M(A,B)=\pi\,\mathbb E_u\big[\min_{b\in B}u\cdot b-\max_{a\in A}u\cdot a\big]_+.$$

**Proof.** Write h for the support function of D. Adding the origin raises h(g) by the positive part of −h(g). Replace g by −g using Gaussian symmetry. The gain is now the positive part of the least projected difference. Split g into its independent radius and unit direction. In two dimensions the mean radius is $\sqrt{\pi/2}$, giving the factor $\pi$. In any dimension the gain is positive exactly when a strictly separating direction exists, since a strict gap persists over an open neighborhood. Equivalently the two convex hulls are disjoint, since their intersection is equivalent to $0\in\operatorname{conv}(D)$. This argument needs only elementary convex geometry and the paper's normalization.

For an unlabelled z put $M_0=M(A\cup\{z\},B)$ and $M_1=M(A,B\cup\{z\})$. Each compatible cut chooses one label, so $M_0+M_1=M$. For positive M, a zero branch mass excludes that answer. If both branches are possible, $p=M_1/M$ is the share predicting one. The measure becomes a probability after restricting it to fitting cuts. There is no uniform probability distribution over all real thresholds. Under this weighting, expected eliminated mass as a fraction of current mass is $2p(1-p)$. This explains aiming near half for equal-cost queries. It does not optimize every downstream objective.

**Three distinctions matter.** The proof of impossibility is independent of units under invertible affine coordinate changes. The weights depend on the geometry. The assumption that one affine cut suffices is itself open to challenge. No coefficient or winning line was supplied to the geometric computation, but the single-comparison class was supplied.

## 3 · What changed on the V76 examples?

The original tables contain every point in a positive integer square of side 7 or 9. Extend each side to twice its length and exclude the original square. The four cases give 780 case–input pairs. They are known regressions, with strongly related points. No statistical generalization or novelty claim follows.

| Case suffix | Extra | Forced | Ambiguous | V76 tree errors | Of which forced opposite | Width vote errors | Simple rule errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7_0 | 147 | 139 | 8 | 21 | 16 | 1 | 0 |
| 7_2 | 147 | 143 | 4 | 24 | 21 | 0 | 0 |
| 9_0 | 243 | 235 | 8 | 8 | 4 | 0 | 0 |
| 9_2 | 243 | 235 | 8 | 5 | 0 | 0 | 0 |
| **Total** | **780** | **752** | **28** | **58** | **41** | **1** | **0** |

All 752 forced answers matched the generator. V76's first successful two-question tree had more freedom than a single cut. Its remaining 17 errors are at genuinely ambiguous points for the one-cut class. V76’s small-integer comparison won on prediction. The generator itself is a small integer inequality, so this is a favorable test for simplicity. Existing V76 timing losses remain in force.

**An example with a two-line proof.** In case 7_0 the original (2,4) has label 0 and (3,6) has label 1. If (4,8) were 0, the zero half-plane would contain both endpoints and therefore their midpoint (3,6). Contradiction. Thus (4,8) must be 1 under any single cut. The original tree asks whether $7x-6y\le-11$ and then requires $x\le3$ for a 1. It predicts 0. This is a good **challenge to the model class**. A reliable 0 would rule out every single affine rule, while a 1 rules out this particular tree.

By contrast, asking for (7,12) splits the remaining single cuts approximately 47.17% for 1 and 52.83% for 0. The true answer is 1. This is the sole geometric majority error. Stretching x tenfold changes the closest-to-half question to (5,9), at 50.26% for 1. No feasibility decision or majority label changed in these data.

## 4 · A more useful object than the winning line

The follow-up allowed one correct binary answer per case. We counted formerly ambiguous points settled, including the query. The guarantee is the sum of each chosen question’s worse branch size. For random choice both columns are expectations over the questions chosen.

| Selection rule | Worst branch total | Observed total out of 28 |
|---|---:|---:|
| Closest to half by geometric mass | 14 | 17 |
| Same after stretching x tenfold | 14 | 16 |
| Closest to half by count of answer patterns | 14 | 14 |
| Maximize the smaller number settled | 14 | 14 |
| Uniform random ambiguous point | 9 | 9.5 |

The two conventional deterministic rules break ties by increasing coordinates. There are 16 combinations of optimal worst-case choices across the four cases. They settle 14–17 on the observed answers, averaging 15.5 under uniform tie breaking. The 17 gives no established advantage over conventional selection.

**Post hoc finding.** For every point z let $E_z$ be the set of all surviving explanations answering 1 there. Try sorting questions by decreasing mass of $E_z$. The score suggests inclusion, which can fail. For every adjacent pair earlier i and later j, try to fit **earlier 0, later 1**. Infeasibility proves $E_j\subseteq E_i$. One feasible fit would refute that proposed link. This is an instance of Daniel’s necessary-information idea. Find the relation needed between two questions, combine their requirements, and try to disprove the relation with a small feasibility check.

All 24 adjacent implications held by exact arithmetic. The reverse mixed assignment was feasible for each pair and both constant extensions were feasible in each case. These extra tests establish strict inclusions and attainable extremes. Full enumeration independently of the sorting step confirmed 9, 5, 9 and 9 possible answer patterns.

**Elementary consequence for any class of explanations.** If all m questions pass the forward implication tests, the answers consist of an initial run of ones followed by zeroes. Only the position of the boundary remains unknown. Each reverse mixed witness realizes its particular boundary. With both extremes there are exactly m+1 possibilities. A binary query can halve the interval of possible boundaries. The optimal worst-case number of unit-cost binary answers is therefore $\lceil\log_2(m+1)\rceil$ by binary search and the binary decision-tree lower bound. This gives 4, 3, 4 and 4 per case. It identifies the finite answers, leaving potentially infinitely many fitting formulas.

For 7_0 the order is (7,13), (6,11), (8,14), (5,9), (7,12), (8,13), (6,10), (9,14). A 1 at the fifth position settles the first five. A 0 settles the last four. The interactive Question_Lab.html displays every feasible pattern and both branches.

**Counterexample to an automatic ordering.** With observed zero (0,0) and one (1,1), the new points (1,0) and (0,1) are incomparable. Thresholding x or y at one half realizes either mixed pattern. Thresholding x+y at one half or three halves realizes the two constant patterns. No score can turn this into a genuine chain. Even unequal scores alone would not prove inclusion. A failed link supplies a pair of labels to retain when replacing a chain by a partial order.

## 5 · Cost, replay and next decision

The planar implementation first takes convex hulls, forms all pairwise differences of hull vertices and uses half-perimeter increments. With a and b hull sizes a mass computation uses O(ab log(ab+1)) sorting work and O(ab) storage, plus the original hull computation. Each new point needs two updates. Cancellation in nearly equal perimeters can harm precision. The independent checker tries both signs for the normalized first coefficient and intersects strict rational slope bounds for every positive–negative pair. A vertical separator permits a small perturbation on finite data. This takes O(|A||B|) pair checks per feasibility call, with rational arithmetic costs depending on coordinate bit length. Only this exact test decides impossibility.

On one local Python 3.12 run the unscaled and rescaled geometry passes took about 36 and 38 ms. Uncompressed rational checks for both answers at all 780 points took about 1.38 s. After scoring, enumerating the small remaining tables with hull reduction took about 33 ms. The post hoc chain check including reverse and endpoint checks took about 3 ms **given** the prior scores and ambiguity flags. The latter check uses 24 forward, 24 reverse and 8 endpoint calls. Exhaustive enumeration can be exponential. The geometry and exact implementations have different preprocessing. These are component costs, excluding legacy V76 search, human design, and external acquisition. No speedup claim follows. The four supplied answers were simulated from the original generators.

**Replay.** Extract the study, change to its directory and run the following with standard Python 3.12 and assertions enabled.

    python replay.py

The replay verifies hashes, recomputes the outputs in a temporary directory and compares predictions.csv, questions.csv and tables.json byte for byte. The plan and follow-up are separate. The chain test came after inspecting the results. The check.py totals are count, forced, forced errors, tree errors, tree errors on forced points, simple errors, geometric errors, ties, scaled errors, scaled ties and changed votes. Data files match the V76 directory of Shape_of_a_Problem_V76_Master.zip, SHA-256 88063fc8af1a888e805772744aa3fbb1b00d58f87c7f952ccb07e2c2fb7ee87e. The optional lab rebuild uses python build_lab.py and the interaction logic test uses node test.js. The HTML is standalone.

**Next V77 test.** Freeze a mix of nested, partially ordered, incomparable and misspecified families. Keep the intended formula hidden. Measure both (a) testing a whole representation against a rival and (b) settling predictions inside it. Compare geometric ordering with cheaper scores, small descriptions, ordinary balanced splitting, boundary probes, random selection and exact elimination. Charge ordering, counterexample search, failed links, proof verification, query cost and reuse. Count how often the method abstains correctly. Retain the direct small-rule baseline even if it wins. A useful target is an actual reduction in total cost after certifying implications, including when no chain exists. Keep Qwen and the human pilot separate.

### Sources and scope

The theorem, normalization and proof ideas are from the OpenAI manuscript linked above. The threshold identity, conditional reasoning and experiment are this review’s application. Related background includes [integral geometry of separating lines](https://templemathematics.us/sites/default/files/2024-12/Loveridge.pdf#page=21) and [version-space reduction in active learning](https://pmc.ncbi.nlm.nih.gov/articles/PMC7924427/). A priority claim would need a dedicated literature audit. Project sources are V76_THEOREMS.md §1–3, V76_RESEARCH_REPORT.md, CONTINUE_FROM_V76.md and the three unchanged JSON files. No earlier checkpoint, negative result or stop rule is superseded.
