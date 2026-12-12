# The Shape of a Problem · V58
## Discovering laws from elementary operations

12 December 2026 · Internal mathematical results and reproducible experiments

**What changed.** In V57 we gave the engine the instruction to try intersections and look for violations of upward closure. In V58 a generic search generated forbidden answer patterns directly from tables of elementary operations and their inputs. A second search reconstructed intersection on sets and subspaces, addition modulo two on bit vectors, and a four-point equation for affine arithmetic. The starting operations, feature columns, search language and costs are human choices. The winning equations and instances were outputs of a finite search.

**The strongest result concerns what to do after finding a contradiction.** Suppose the smallest inconsistent part of a transcript uses ten answers. Under two different mathematical models, three more adaptive yes/no questions always suffice to exhibit a contradiction on just three answers. Two cannot guarantee it. With fewer kinds of example available, the same sizes can require five more questions, or the smaller proof can be impossible. The theory below makes the access assumptions explicit.

**The strongest negative is about selection.** The number of laws an example could test was a poor proxy for how useful it would be. On sets our weighted strategy exposed a short contradiction in 60.08% of omitted cases by eight questions. Conventional probability-weighted binary search achieved 77.12%. Discovering valid laws, deciding which law to test and learning the entire rule are three distinct problems.

[Interactive proof experiment](V58_Contradiction_Lab.html) · [Plan](PLAN.md) · [Exploratory extension](EXTENSION.md) · [Reproduction guide](README.md)

## 1 · What can be learned from the operations alone?

We assume a finite set of inputs. Each primitive is a column giving one bit at every input. Each allowed gate takes two columns and combines their bits at the same input. Any finite expression built from the primitives and gates is a candidate rule. We can observe the answer of a hidden deterministic rule on a chosen input. The hidden rule can lie outside the proposed language.

Fix k inputs and write down the k-bit answer pattern of each primitive on those inputs. Close this collection under the allowed gates, applying each gate coordinate by coordinate until nothing changes. Any missing k-bit pattern is forbidden. Retain it as a **minimal forbidden pattern** only if deleting any one of its answers makes the remaining pattern possible.

**Why the test is exact on these inputs.** An induction on an expression shows that its output is included. Conversely, each time a new pattern enters the collection, an expression for it is obtained by combining the two expressions that produced its parents. Thus membership in the closure is equivalent to the existence of a single legal expression explaining those particular answers. Rejection proves impossibility for expressions of every size. This argument applies to finite output alphabets and gates of arbitrary fixed arity as well. It is an elementary use of the classical relationship between operations and invariant relations.

The calculation examines no target answers. For k binary outputs there are only 2^k possible patterns, although there may be 2^(2^k) possible relations on them. Sets of inputs with the same initial collection of primitive patterns share a cached calculation. An independent control enumerated every relation through k = 3, kept those closed under the gates, and intersected all the closed relations containing the primitives. The two procedures agreed everywhere. A further control projected the complete base functions directly onto every tested tuple.

### Inputs and languages

| Domain | Primitive columns | Composition | Additional primitive option | Second extension |
|---|---|---|---|---|
| All 64 subsets of six letters | Point membership and true | AND | Complemented membership columns | OR gate |
| All 67 subspaces of four-dimensional binary space | Membership of each nonzero vector and true | AND | Complemented membership columns | OR gate |
| All 16 four-bit strings | Coordinate bits and zero | XOR | Constant one | Six pairwise bit products as new columns |

The product columns in arithmetic are products of *original coordinates*. We did not add an arbitrary multiplication gate. The resulting largest arithmetic class is precisely the degree-at-most-two multilinear polynomials over the two-element field. There are four coefficients of degree one, six of degree two and a constant. Evaluation at zero, then at unit vectors and then at their pairwise sums recovers those coefficients, so the 2,048 truth tables are distinct.

The set and subspace populations reuse V57. Their tested targets are bounded to at most two terms and one exclusion per term, for 24,353 and 35,337 meanings. The law computation permits unlimited composition using the specified primitives. Removing an operation from this larger grammar and finding a violation is a stronger claim than eliminating the bounded alternatives. We do not extrapolate that operation's necessity to other languages with substitute primitives.

### Census before the target experiment

The following counts are minimal forbidden label assignments on particular subsets of inputs. They do not count abstract theorems or independent mathematical ideas.

| Base grammar | One answer | Two answers | Three answers | Four answers |
|---|---:|---:|---:|---:|
| Sets | 1 | 602 | 19,981 | Unsearched |
| Subspaces | 1 | 380 | 53,530 | Unsearched |
| Binary linear functions | 1 | 0 | 140 | 840 |
| Binary affine functions, adding one | 0 | 0 | 0 | 1,120 |

For sets and subspaces, the singleton is a rejection at the universe. A positive smaller input and a negative larger one supply the pair constraints, except where the singleton already suffices. In the language allowing OR but no exclusions there are no additional minimal triples. In the language with exclusions but no OR there are 19,264 set triples and 8,655 subspace triples. Independent interval checks reproduce these last counts. These recover short instances of V57's exclusion and branching arguments using only the elementary tables.

For binary linear functions f, a violation of f(0) = 0 is a singleton. For distinct nonzero x, y and z with x + y = z, inconsistent outputs have odd parity. The search found 35 such triples with four forbidden assignments apiece. With a constant term permitted there is no restriction at three distinct points. Every three distinct points over the binary field are affinely independent. The first restrictions arise at four points, and the search found 140 scopes with eight forbidden assignments each.

## 2 · Turning local prohibitions into equations

This was an exploratory extension after the locked comparison. A list of forbidden examples is useful for checking. A short equation can also tell the engine how to *construct* a fresh example.

Write r(x) for the row of primitive values at x. Enumerate all 16 binary truth tables t. Require dependence on both arguments. Check two conditions.

1. For every allowed composition gate g, t and g commute on all four-bit arrays. In formulas, g(t(a,b),t(c,d)) = t(g(a,c),g(b,d)).
2. Applying t coordinatewise to r(x) and r(y) must give a row r(z) for every x and y. Here the primitive rows distinguish inputs, so z is unique.

The search defines the new input operation T(x,y) = z by row lookup. Then **every generated rule f obeys f(T(x,y)) = t(f(x),f(y))**. The row test establishes this for each primitive. Commutation carries the equation through each composition. This is a sufficient test for such equations. Failure of this search never establishes that there is no useful law outside it.

| Primitive system | Unique surviving genuinely binary table | Discovered operation on inputs |
|---|---|---|
| Set membership with true and AND | AND | Intersection |
| Vector membership with true and AND | AND | Subspace intersection |
| Coordinates with zero and XOR | XOR | Bitwise addition modulo two |

All three recovered operations were unchanged after randomly permuting rows and columns and undoing the input renaming. Knowing the supplied gate makes these examples favourable. The engine still had to find an operation on legal inputs and establish its equation. Neither coordinates as labelled geometric objects nor a set-intersection routine entered the lifting search.

In each single-extension system no binary table passed both tests. We increased the arity for arithmetic. Among all 256 ternary tables, the only fully dependent one passing for affine arithmetic was **three-way parity**. This gives

    f(x + y + z) = f(x) + f(y) + f(z)       over the binary field.

Its distinct four-point instances recover exactly the 1,120 forbidden assignments of the affine census. The law also characterises affine functions. Put z = 0 and define h(x) = f(x) + f(0). The equation makes h additive. Over the binary field an additive function is linear, giving f as a linear function plus a constant. With the pair-product columns and no constant, neither a binary nor ternary fully dependent table passed the same test.

**An example of an ambiguous repair.** On inputs 01, 10, 11 the answers 0, 0, 1 violate linearity. They fit the product of the two bits. They also fit the affine rule 1 + x₁ + x₂. On input 00 the former gives 0 and the latter 1. With the first answer at 00 the four outputs have odd parity, proving a nonlinear term is needed under the repair menu. With the second, a constant is necessary. This shows why a rejection can leave the reason for rejection unresolved.

For the original set domains, if a full rule preserves intersection and accepts the universe, its positives are closed under intersection. They are upward closed since X ⊆ Y and f(X) = 1 imply 1 = f(X ∩ Y) = f(X) AND f(Y). The intersection of all positives is therefore the single required set. For the binary linear domain additivity characterises every base rule by its values on the unit vectors. In each case short equations suffice to characterise *full functions*. A partial record can still require far more than three observed answers to refute the language.

## 3 · How many questions does it take to shorten a proof?

**Model.** Fix a base rule class and a partial transcript of exact binary answers already inconsistent with it. Its width w is the number of answers in a smallest inconsistent subtranscript. The goal is an explicit inconsistent subtranscript of at most three actually observed answers, allowing new queries to the same deterministic oracle. The adversary may complete the unknown labels arbitrarily. We count extra queries only. Computing a smallest inconsistent subset and finding an intermediate input can both be expensive. We do not assume the oracle is a member of the repair catalogue.

### A lower bound independent of the operations

Suppose w > 3. Ask an unobserved question x. Let w₀ and w₁ be the new minimum widths under the two answers. If either is at least w, the adversary can keep the old difficulty. Otherwise take shortest contradictions on the two branches. Each must use the new answer, or it would already be a shorter contradiction in the original record. Remove that answer from each and unite the remaining observations. Their union is impossible under the base class. Any fitting rule would assign x either zero or one and violate the corresponding contradiction. Thus

    w ≤ (w₀ − 1) + (w₁ − 1).

On at least one branch, the new width minus two is at least half the previous width minus two. Consequently the worst case requires at least

    ceiling(log₂(w − 2)) additional binary answers.

The proof is a decision-tree argument related to binary resolution. It needs neither a uniform prior nor a particular algebra. The adversary is legitimate because answers to previously unseen inputs can be extended to a fixed full table. A stronger prior promise on the hidden rule could remove one of the branches.

### Matching upper bound in two settings

Start with a minimum contradiction. Divide its w observations into two groups of sizes floor(w/2) and ceiling(w/2). If an available new input is forced to opposite answers by these groups, submit it. Keep the group contradicted by the answer, together with the answer. The new witness has size at most ceiling(w/2) + 1. Hence its excess over two is at most ceiling((w−2)/2). Repeating attains the lower bound whenever such splits remain available. In fact any partition with the forced-opposite property gives minimal child contradictions from a minimal parent. Otherwise deleting a redundant old observation and uniting the reduced group with the other group would refute the original minimality.

**Required sets.** In an intersection-closed domain containing the universe, a minimal contradiction to a positive requirement has one negative N and some positives. Their intersection is contained in N. Choose floor(w/2) positives and form their intersection X. Those positives force X to pass. The remaining observations force X to fail, since accepting it would reproduce the original impossible intersection. Such a probe cannot already be present in the chosen minimal contradiction when w > 3. If recorded elsewhere, its known answer would already have supplied a smaller contradiction. The construction works on both ordinary sets and subspaces.

**Binary linear functions.** The observations give linear equations for the unknown coefficient vector. A minimum inconsistent subsystem has inputs summing to zero and labels summing to one. This follows by taking a dependence with inconsistent right-hand side in elimination over the binary field. Minimality makes its support the whole subsystem. Partition the observations as above. The sum of the inputs on either side is the same vector, but the two implied answers differ. That vector supplies the intermediate question when the full vector space is accessible.

Both arguments give an exact worst-case count for any given width w ≥ 3 under the stated promises. Width one or two is already small. The cost can grow logarithmically in the original witness size even though the final demonstration uses only three observations.

| Initial minimum width | Additional questions needed in the worst case | Final witness size at most |
|---:|---:|---:|
| 4 | 1 | 3 |
| 5–6 | 2 | 3 |
| 7–10 | 3 | 3 |
| 11–18 | 4 | 3 |
| 1,026 | 10 | 3 |

The large row follows from the proof. It was not run by enumeration.

### A search that does not know the intermediate formula

The generic planner in compress.py first closes the primitive columns under the gate on the complete input domain. It divides the conflict in every balanced way. For each side it computes the base functions consistent with it. It searches all unused inputs for opposite predictions unanimous within each side. It chooses the first valid input by anonymised index and recurses on both answers. The same routine serves both domains. Its selection code receives no intersection or vector sum operation on input indices.

The experiments used w from 4 through 10 in each domain. For sets, w−1 positives omit a different single letter each and the empty set fails. For parity, all w−1 unit vectors say zero but their sum says one. Every proper subtranscript is consistent. All 14 trees attained the lower bound. The verifier checked minimality at every node and regenerated every terminal contradiction from just its projected primitive columns. Seventy terminal branches were checked in the interactive implementation. At width ten, each domain had 512 possible inputs and 512 base rules. The exhaustive planner tested 158,544 partition-input pairs across 15 recursive states per domain. The short proof is much cheaper to *ask for* than to rediscover by this exhaustive search. In these families, the discovered equations explain how to propose an intermediate point directly.

### What breaks under restricted access

With only the original minimally inconsistent inputs available, no smaller witness can be obtained. A more informative counterexample still allows short proofs for every inconsistent *complete* table.

Take a cycle of w ≥ 4 vertices and one centre. Inputs are the binary vectors with ones at the endpoints of either a cycle edge or a spoke joining the centre to a vertex. Base rules assign the XOR of the two endpoint bits. The original answers on the cycle have odd parity. They are minimally inconsistent since any proper subset of cycle edges is a forest. The only possible contradictions on at most three inputs are triangles consisting of a cycle edge and its two spokes. If every triangle passes, assign zero to the centre and the observed spoke values to the outer vertices. This realises the entire table. Thus the short laws are complete.

The exact worst extra cost is **1 + ceiling(log₂ w)**. Ask one spoke. Walk once around the cycle from that vertex back to itself. The two known endpoint spoke values disagree with the sum of the intervening edges. Bisect the arc by asking a middle spoke. At least one subarc still disagrees. Repeat until a single edge remains. For the matching adversary, after the first spoke maintain exactly one disagreeing arc between consecutive known spokes. For queries in other arcs answer consistently. For a query in the disagreeing arc choose which subarc stays inconsistent by setting the newly asked bit, keeping a longest one. No triangle fails until the remaining disagreeing arc has length one. No initially unobserved input other than a spoke is allowed.

An independent minimax recursion on partial spoke assignments confirmed the formula for w = 4 through 10. At ten edges it took five further probes versus three with unrestricted binary vector inputs. Even when the same three-answer law always suffices on complete data, available intermediate constructions govern the cost of exposing it.

## 4 · The locked comparison of question selection

We tested 61,738 distinct rules across the three domains. The V57 populations were previously studied. The arithmetic test is a separate synthetic population. Each policy was constructed with both branches, without knowing which target it would face. The direct law miner ran and its results were hashed before generating these target tables. The experimental plan, miner and selection code have separate local hashes. These document the run without providing an external timestamp. The equation searches and proof-shortening experiments in sections 2 and 3 were exploratory. They did not change the scores below.

**Primary endpoint.** By eight labels, has the observed record contained a contradiction to the base grammar on at most three inputs? An omitted target needs the first added feature type, the second, or both. We average uniformly within each of these three groups and give the groups equal weight. This prevents the largest group from dominating. For ordinary sets the group sizes were 192, 1,351 and 22,746. For subspaces they were 240, 1,765 and 33,265. Arithmetic had 16, 1,008 and 1,008.

- **Law count** examines all compatible small forbidden patterns. For each unasked input count how many would be fully queried by asking it, then how many would still need one or two additional questions. Maximise this three-entry vector in lexicographic order. This scoring rule uses no repaired hypothesis list. The surrounding simulation keeps the enlarged catalogue for stopping and recovery.
- **Weighted laws** first maximise the posterior mass of candidates whose reply would immediately exhibit a short contradiction. Break ties by the same counts. Either law strategy changes to uniform balanced search after the first short contradiction or eight questions. During the initial phase a question can be redundant for the enlarged catalogue.
- **Wide GBS** balances the number of surviving functions with both repair options available from the start. **Prior GBS** balances probability mass with initial group weights 4, 2, 2 and 1 for base, option one, option two and both. Within a group weights are uniform. These are fixed assumptions.
- **EC²** chooses a split minimising expected surviving pairs from different operation groups using equal table probabilities, then prefers balance. **First informative** takes the smallest informative input index. **Random** averages four uniformly informative trees with seeds 58001–58004. **V57 hand-designed** replays the exact previous law-first trees on both original populations.
- Conventional controls skip questions on which all live candidates agree. Residual ties use the smallest input index. Sets and subspaces are ordered by point count and then mask. Arithmetic uses integer order. This can help simple arithmetic controls since the initial bit strings already contain structured sets of points.

| Policy | Sets by 8 | Subspaces by 8 | Arithmetic by 8 | Mean labels to identify an omitted rule, sets / subspaces / arithmetic |
|---|---:|---:|---:|---|
| Law count | 55.55% | 56.46% | 96.30% | 18.17 / 19.53 / 11.04 |
| Weighted laws | 60.08% | 60.34% | 96.30% | 18.04 / 19.35 / 11.04 |
| Wide GBS | 65.72% | 59.96% | 96.30% | 15.23 / 16.89 / 11.00 |
| Prior GBS | 77.12% | 70.14% | 96.30% | 14.43 / 16.60 / 11.00 |
| EC² | 76.92% | 73.14% | 96.30% | 14.80 / 16.52 / 11.00 |
| First informative | 4.12% | 2.95% | 96.30% | 47.09 / 49.25 / 11.00 |
| Random, four seeds | 27.50% | 26.81% | 94.31% | 25.20 / 28.38 / 11.00 |
| V57 hand-designed | 55.96% | 66.93% | — | 15.99 / 16.91 / — |

**The distinction from V57 matters.** V57's hand-designed strategy detected 93.27% on sets by eight labels when contradictions of any size counted. Only 55.96% already had a witness on at most three answers. A long logical contradiction is valid evidence. The new endpoint measures how much of that evidence can immediately be displayed in a very short proof. Section 3 shows how to obtain a smaller one at additional cost.

**What went wrong with counting.** The first selected example was the full set or full subspace, immediately detecting every exclusion-only omission. Law count exposed only 15 of the 1,351 alternative-only set rules by eight labels. Weighting raised that to 145. Prior GBS reached 993. A question can occur in many forbidden patterns whose violating replies are extremely unlikely given the previous answers. Simple one-step weighting still fails to plan for witnesses that require two or three coordinated questions. The results do not establish that the law-first approach improves recovery. In particular, after eight labels on sets its provisional first-survivor prediction was wrong on 20.31% of unasked inputs across omitted groups, compared with 14.06% for prior GBS.

**Arithmetic exposes a second bottleneck.** The law-count policy already detected 83.60% of omissions by four labels, versus zero for prior GBS with this ordering and prior. By eight labels both detected 96.30%. To prove that a product is necessary, however, we must eliminate every affine rule. Any three distinct arithmetic inputs can be fitted by an affine rule. For law count, direct evidence of every required operation was present in only 33.33% of omitted cases at eight questions using the three-input limit. Rechecking the very same answers with the four-input laws raised that score to **92.59%**. Prior GBS reached 77.78% on this second measure and wide GBS matched 92.59%. This is a scoring comparison with no extra oracle calls. It uses additional law generation.

The “every required operation” measure checks whether all the true target's necessary operation types have a witness. It does not prove that an unobserved extra operation will never be needed. The CSV separately gives the fraction where all survivors agree on the exact group, unique rule recovery, rejection by any transcript length, costs and prediction error. No base target acquired a false contradiction. This follows from soundness and exact labels.

### Out-of-language stress

We retained the 68 set and 73 subspace omissions from V57 and tried all 63,488 four-bit functions outside the quadratic catalogue. Every method still returned an incorrect singleton for every original V57 omission. On arithmetic the two law policies detected an empty catalogue for 2,048 of the 63,488 outside functions, with false singletons on the other 61,440. All conventional policies reached a wrong singleton on each outside arithmetic function. This follows for any full tree that asks only questions with two nonempty candidate branches and stops at unique membership. Querying laws can expose trouble when a current catalogue regards a question as settled, but our approach rarely did so. These figures are for deliberately unsupported functions, not a natural frequency estimate.

## 5 · Accounting and reliability

All measurements are single-process elapsed seconds on the execution host with CPython 3.12.16 and the standard library. These are offline costs of constructing complete policies or running the indicated audit. Real answer latency, obtaining a mathematical oracle, human formalisation and document creation are excluded.

| Stage | Sets | Subspaces | Arithmetic |
|---|---:|---:|---:|
| Generate laws for base and each single extension | 0.754 | 1.441 | 0.072 |
| Blind relation cross-check through three | 0.763 | 1.491 | 0.008 |
| Bounded population and ten policy trees | 6.013 | 9.975 | 0.215 |
| Law-count tree alone | 0.831 | 1.649 | 0.018 |
| Weighted-law tree alone | 0.828 | 1.677 | 0.019 |
| Prior GBS alone | 0.657 | 0.990 | 0.018 |
| Direct base projections plus repair-law checks | 0.342 | 0.353 | 0.047 |
| Independent target-by-target replay | 1.234 | 2.007 | 0.089 |

The blind search uses cached direct closures as a check. Its timing excludes producing and minimising a full duplicate list of forbidden assignments and stops at width three. The projection checker also tests the extension formulas. Exact implementations differ in work. No asymptotic or practical speedup is inferred from these timings. Per-tree timings include question scoring, packing and in-memory construction, plus loading laws for the two law arms. The ten-tree totals include the individual tree times. They exclude writing the trees and generating the inherited V57 tree. Scoring including external tests took 6.24 seconds across domains. Binary lifting, ternary lifting, generic proof compression and the sparse minimax checks took approximately 0.070, 0.025, 0.231 and 0.072 seconds respectively.

At arity three the largest domain has 47,905 input triples. Closure only needs eight output patterns on one triple, but listing all distinct triples is expensive. The subspace base reused just 26 distinct cached seed closures across all three arities. Its law-count prefix considered up to 1,563,419 law slots over 29 internal nodes, with early exit on contradiction. The complete subspace law-count tree visited 633,049 candidate occurrences compared with 566,019 under prior GBS. Weighted laws spent means of 62.60, 104.61 and 16.11 displayed points or set bits through recovery across the three domains. Prior GBS spent 56.68, 102.70 and 16.00. These are uncompressed descriptions. Mean label cost and mean input size are separate.

We used exact integer predictions, masks and comparisons. Truth tables require up to 67 bits. Packed counts use one 32-bit digit per input, at most 2,144 bits, and each catalogue is below 2³². The fully explicit planner grows exponentially with the input dimension. Its small-instance success alone is no evidence of scalable mathematical search. No peak memory figure is claimed.

The selection code, census and experimental plan were frozen by local hashes. A first independent audit incorrectly encoded the forbidden value at zero for zero-constant quadratic functions. Their value must be zero, so the forbidden answer is one. Fixing the independent expected value made it agree with the previously generated laws. No selection code or measured result changed. The independent replay checked all 677,070 policy-target paths, terminal labels, total questions and the primary score by operation group. A fresh rebuild reproduced 50 deterministic outputs byte for byte. The interactive lab's JavaScript was exercised over all 70 terminal paths in a minimal document stub. Browser appearance was not visually verified.

## 6 · Prior work and next research step

- [A Short Introduction to Clones](https://www.sciencedirect.com/science/article/pii/S1571066114000322) covers the Galois connection between operations and preserved relations. The projection and closure argument here is a direct finite construction within that tradition.
- [A Generalized Version of the Baker–Pixley Theorem](https://www.tandfonline.com/doi/abs/10.1080/00927872.2013.763256) provides context on when small projections suffice for interpolation. We do not assume that condition for arbitrary operations.
- [Proof complexity course notes, University of Washington](https://courses.cs.washington.edu/courses/cse599s/20au/notes/Proof_Complexity_Notes.pdf) provide background on decision trees and resolution. [The Query Complexity of Certification](https://arxiv.org/abs/2201.07736) studies a related black-box certificate task with a different oracle and output.
- [Generalized Binary Search](https://nowak.ece.wisc.edu/gbs.pdf) and [Near-Optimal Bayesian Active Learning with Noisy Observations](https://proceedings.neurips.cc/paper_files/paper/2010/file/1e6e0a04d20f50967c64dac2d639a577-Paper.pdf) supply the conventional GBS and equivalence-class edge-cutting comparisons. We use a noiseless implementation.

The proof-shortening statements are internal derivations in the specified models. The experiments are synthetic, the comparison has no independent blind replication, and no priority or peer-review claim is made. Earlier negative results remain, including V57's 141 unsupported targets, the V56 random-pool near tie, V55's size and timing losses, V54 saturation and V53 calibration problems. No live Qwen or human trial was run.

**Recommended V59.** Replace local counts by a plan for both possible replies. Estimate a law's probability of violation, the cost of reaching it, and the cost of resolving the surviving alternatives. Test whether planning one or two questions ahead helps under the same total computational budget as a strong conventional search. Charge for selecting the operation and generating intermediate objects. Include domains where the law language cannot expose an omission or where the best intermediate point is unavailable. A mixed olympiad transfer is due around V59–60 under the unchanged strategy guide. A controlled first attempt should test whether the structural insight helps when there is no reliable membership oracle.
