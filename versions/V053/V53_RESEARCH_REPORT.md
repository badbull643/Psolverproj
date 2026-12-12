# V53 · What does a sequence of elementary operations usually mean?

The Shape of a Problem · 12 December 2026 · Internal mathematical results and a reproducible synthetic pilot

**The type of object changes which idea is worth trying first.** From ordinary maps the program learned to reverse an arrow and compose it with the original relation. This tests whether a point has a predecessor. On permutations every point has one. There it learned to test short cycles instead. Neither a predecessor predicate nor a cycle predicate was a primitive.

A sequence learned on permutations recovered a familiar algebraic condition on a set of homomorphisms. We can explain exactly why sequences of return tests are sufficient on finite permutations, and why that explanation breaks for functions that lose information. This establishes a narrow connection between a grammar, the structure of its inputs and the utility of a construction.

On three new families, a library chosen by relation type found **2,580 of 3,577 achievable distinctions in 16 operations**, versus 1,502 with a pooled library. The conditional order was weaker at 64 operations. A conventional counting method made 4,970 distinctions among all 6,115 raw ties in these families, including many outside the bounded grammar. Learning transferred some useful priorities. Probabilities estimated on training data were badly miscalibrated.

## 1. A discovery one can check by hand

Take all linear maps from the two-dimensional binary vector space to itself. These are 16 homomorphisms represented by 2 by 2 binary matrices F. Let J exchange the two coordinates. One transformation swaps rows, R(F) = JF. The other swaps columns, S(F) = FJ. This is held-out example hom 03, zero-based. The program saw only two tables of arrows on 16 anonymous positions.

The raw questions ask whether each operation fixes F. Ten matrices answer no twice. What else can we ask? On its sixth evaluation the learned permutation order tried following R by S and testing return to the starting point. Thus it selected the condition

\[
JFJ=F\quad\Longleftrightarrow\quad JF=FJ.
\]

This is the **commutation condition**. More generally, when the right action uses an invertible B, the corresponding return equation AFB = F says AF = FB⁻¹. On this instance J is its own inverse. Writing F with entries a,b,c,d gives a = d and b = c. There are four solutions. The zero and all-ones matrices were already fixed by both swaps. The identity and J themselves were hidden among the ten double negatives. The test separates those two from the other eight, making 16 new distinctions.

The full four-operation grammar makes exactly those 16 new distinctions. Standard vertex colour refinement makes none here. The two inputs and the diagonal question were supplied. Search recovered a test. The symbolic interpretation above was made afterwards. This is a rediscovery of a familiar condition through composition, with no evidence that the program invented the concept of a homomorphism. The same expression appears in several cheap control orders.

## 2. The grammar and the obligation

V26 asked what verbs can construct a mathematical idea. V27 showed that identifications of copied records can be forced by the information that survives. V52 found that a necessary condition can still leave many poor first choices. V53 isolates a general question within one type of mathematical object.

Let X be a finite set. Inputs are binary relations R,S on X and equality I. A point x is tested by asking whether (x,x) belongs to a constructed relation. Every pair x,y giving equal raw loop answers is an obligation to find some further yes/no question on which they differ. A list of tests partitions X. An unseparated pair is a concrete remaining obligation. For a given test, if a cell of size m splits into sizes a and m−a, exactly a(m−a) pairs are resolved. This supplies a utility for a construction without prescribing a target partition.

| Elementary move | Exact semantics | What is preserved |
|---|---|---|
| Shuffle the two positions | Converse ~R(x,y) holds when R(y,x) holds | The direction of a question is reversed |
| Combine constraints | (R & S)(x,y) requires both | Both conditions concern the same endpoints |
| Copy, identify and hide | (R * S)(x,y) requires some z with R(x,z) and S(z,y) | Compatibility of the two steps through one witness |
| Compare endpoints | Test E(x,x) | One bit per point, invariant under consistent renaming |
| Collect and repeat | Reuse intermediate relations and refine the partition | Earlier distinctions survive |

Composition itself is shorthand for lifting two constraints to triples, intersecting and projecting out the middle slot. Consequently one can use simpler set operations at the price of larger intermediate types. It would be misleading to call composition one free bit operation. Arbitrary point labels, inverse functions, counts, kernels, fixed-point solvers, personalised coordinates and target masks are absent from the learned expression vocabulary.

Under a bijective relabelling of X every operation commutes with relabelling, by substitution of the shared witness in the composition case. Thus a valid separation certifies that no automorphism preserving both named relations takes one point to the other. Failure under a size cap generally certifies much less. A bare set with only equality has no such nonconstant test.

## 3. A precise boundary for the grammar

**Proposition.** Suppose the named transformations are permutations of a finite set. The following are equivalent for points x,y.

1. All finite forward words in the transformations have identical return answers at x and y.
2. An automorphism of the named transformation system sends x to y.
3. All diagonal tests in the unbounded grammar agree at x and y.

**Proof.** The permutations generate a group G. Every inverse can be written as a nonnegative power because the orders are finite. Condition 1 gives equality of the stabilizers of x and y as subgroups of this same G. The map gx ↦ gy is well defined and bijective between the two orbits, since gx = hx exactly when h⁻¹g fixes x, equivalently y. It commutes with G. If the orbits coincide use it on that orbit. If disjoint, exchange the two orbits using this map and its inverse. Fix all other orbits. This proves 2. Invariance of each grammar expression gives 3. Every nonempty forward word is a composition, and the empty word fixes everything, giving 1. ∎

This is a project application of standard group action and automata arguments. It gives a legitimate simplification of the search language **for expressibility**. It gives no equality of shortest expression lengths. In the example, two commuting involutions have only four possible group elements, I, R, S and RS. Once raw tests are known, RS is the only extra return test needed, at any depth.

A direct algorithm follows both points through the same word in a breadth-first search. Stop when exactly one coordinate returns to its own start. There are at most |X|² product states per pair. If reachable, a shortest distinguishing word has length at most |X|²−1. For each negative case the implementation also constructs and checks the commuting orbit bijection.

On the 24 permutation tests all 2,306 raw ties separated, 23,376 product transitions total. Fifteen pairs needed a forward word of length six or seven, although all separated within four grammar operations. On the three bijective homomorphism cases, 16 of 237 ties separated and 221 had orbit certificates. Together these specialised searches took 9.35 ms excluding certificate checks. This retrospective conventional alternative is compelling when its assumptions hold.

**Three-point counterexample.** Let both functions send 2 to 1, 1 to 0 and 0 to 0. No nonempty forward word returns 1 or 2 to itself. Yet (~R * R)(x,x) says some z maps to x. This holds at 1 and fails at 2. The same operation sequence learned for ordinary functions captures the missing information. A useful next test thus depends on whether earlier operations lost predecessors.

## 4. What was learned and what was supplied

The protocol and the trained orders were saved before generating test data. There were 72 training structures and 144 test structures, all of size 16. Each structure contributes every unresolved pair. A structure with more ties receives more weight. The three supplied classes are both relations bijective, both total single-valued with at least one nonbijective, and all other cases. A class describes observable structure. It is selected by a hand-coded check. The experiment does not discover these classes.

Enumerate expressions up to four operation occurrences, at zero cost for input leaves. The resulting 5,342 nonleaf expressions include semantically redundant ones. The enumeration removes double converse and converse of equality, redundant repeated intersections, intersection order duplicates, identity factors and left-nested compositions. Associativity allows right nesting without extra cost. Exact search via an independent implementation storing the cheapest representative per relation agreed at every size threshold. If two children have the same relation, substitution in any parent preserves its result, justifying that second search.

For each candidate take its as-yet uncomputed dependencies including itself. Divide the number of remaining training pairs split by **any** of those nodes by the number of new nodes. Choose the maximum and repeat after retiring the newly resolved pairs. Equivalently at a fixed step this maximises empirical conditional probability of a split per new node. Reuse earlier nodes. Each node costs one relation operation and yields a diagonal observation. After training, the order is fixed. The next test does not inspect held-out answers to select its successor. This is a cost-aware greedy coverage rule with shared dependencies. The learned object is a small ordered library, not a calibrated probability model of arbitrary mathematical ideas.

### At the primary budget of 16 relation evaluations

Entries count previously tied pairs. The cap column is the full four-operation tree language. Colour refinement uses different information and can exceed the cap.

| Family, 24 each | Raw ties | Cap | Semantic enumeration at 16 | Individual frequency | Pooled coverage | By type | Colour refinement |
|---|---:|---:|---:|---:|---:|---:|---:|
| Permutations | 2,306 | 2,306 | 775 | 1,849 | **2,002** | 1,989 | 1,706 |
| Total maps | 2,190 | 2,189 | 877 | 2,021 | 1,932 | **2,090** | 2,190 |
| Directed relations | 1,684 | 1,683 | 1,251 | 1,656 | **1,665** | 1,647 | 1,684 |
| Direct images of subsets | 1,522 | 1,343 | 576 | 1,024 | 958 | **1,154** | 1,421 |
| Homomorphisms | 1,713 | 798 | 52 | 383 | 426 | **610** | 782 |
| Partial grids | 2,880 | 1,436 | 88 | 88 | 118 | **816** | 2,767 |

Only the last three families were absent from training. They use direct images on the power set of four elements, pre- and post-composition on the linear maps of the binary plane, and distinct same-row or same-column neighbours among 16 occupied positions in a 5 by 5 grid. None of the input tables exactly repeated a training table. Two homomorphism records repeat earlier test tables. Keeping only the 22 distinct homomorphism tables gives 547 versus 387 of 715 for type versus pooled. Isomorphisms under relabelling may still repeat. Four homomorphism records have no feasible new distinction. All are retained.

Among the 72 transfer structures at budget 16, type conditioning beat pooled on 48, lost on two and tied on 22. Within the training families the pooled order beat type conditioning on two of three family totals. There is no universal ranking and no inference based on treating individual pairs as independent samples.

| Transfer only, 3,577 attainable | 4 operations | 16 | 64 |
|---|---:|---:|---:|
| Short syntax first | 0 | 624 | 2,495 |
| Semantic enumeration | 0 | 716 | 2,853 |
| Random expression draws, mean of 32 | 242 | 771 | 1,834 |
| Individual frequency per cost | 624 | 1,495 | 2,939 |
| Pooled coverage | 425 | 1,502 | **3,402** |
| By type | **1,901** | **2,580** | 3,315 |
| By type after swapping R and S | 1,777 | 2,321 | 3,282 |
| Per-instance greedy after exhaustive evaluation | 3,034 | 3,576 | 3,577 |

The last row pays for all outcomes first. It is a retrospective comparator and is not necessarily optimal under the node budget. The short orders begin with converses and intersections which cannot distinguish raw ties on their own. The random control draws full expressions with replacement, skips already calculated nodes and truncates at the operation budget. A zero at four for the enumeration baselines reflects the iteration order.

**Challenging the comparison.** After observing the results, two fixed conventional libraries used converses, all length-two forward paths, image membership, shared output, common predecessor and six length-three forward paths. They reached 2,023 and 1,495 transfer distinctions at 16 operations. Their grid results were 616 and 88, illustrating how an apparently small change of order matters. A standard iterative counting comparison starts from loop bits and refines by incoming and outgoing neighbour colours for each relation. It resolves 4,970 transfer ties. Of these, 1,409 lie outside the capped grammar. The grammar resolves 16 it misses. A practical solver should keep the counting method. These outcomes concern the supplied observation model, with no claim to resolve graph isomorphism.

**Probability failure.** Applying the training survival fractions through step 16 predicted about 1,633 splits among 1,713 homomorphism ties. Only 610 occurred and the grammar allows at most 798. For grids it predicted 2,875 of 2,880 and obtained 816. A prior learned on general functions misses restrictions such as linearity. The estimates are in-sample frequencies selected on the same training data. They may help order attempts, but they cannot certify impossible branches or be read as confidence scores.

## 5. Scaling one class without listing the points

For homomorphisms F between d-dimensional vector spaces over the two-element field, the points are binary d by d matrices. The inputs are R(F)=AF and S(F)=FB. Each relation is a homogeneous linear constraint on its endpoints. Swapping arguments exchanges blocks. Intersection stacks constraints. Composition introduces a fresh matrix Z and two compatible constraints. Identifying the final endpoints yields a linear system on F and hidden variables. Pivot on hidden columns first and retain rows with no hidden terms. The retained equations are necessary and sufficient because any satisfying F allows back-substitution into the pivot rows. Thus **every diagonal test in this grammar is a subspace** in this representation.

For w = d², a diagonal system of rank r holds on exactly 2^(w−r) points. Initially this test alone can split only 2^(w−r) times (2^w−2^(w−r)) unordered pairs. After prior tests one needs the intersections. For each subset of tests, stack its equations and count the solutions by rank. Subtract strict supersets by Boolean lattice inversion to obtain each exact answer pattern's size m. The number of remaining ties is the sum of m(m−1)/2. This costs exponentially in the number of distinct tests, even when symbolic elimination is cheap.

On the small homomorphism cases the linear compiler matched all **128,280** expression diagonals, including inputs. It independently regenerated the two matrix actions and checked the intersection counts against direct pair scores. This extra audit cost 2.73 seconds.

For the seeded 6 by 6 example there are **68,719,476,736** maps. No list of them was built. The first four learned evaluations separated 6.01187% of raw ties. All sixteen separated 6.01196%. The two image tests each had codimension six. This explains why they are relatively rare. Extending the order bought very little. For the two controls the nilpotent shifts gave 6.01187% at 16 and the identity actions gave zero. These three cases illustrate feasibility and saturation. They are not a new statistical test.

In the random example, the largest compiled system had 144 rows and 144 columns. Constructing the two actions took 0.35 ms, compiling the raw and 16 learned tests took 6.37 ms, and exact counting took 200 ms over up to 4,096 intersections. Direct simple checks took 0.31 ms for a subset of the work. Input matrices, the linear representation and the method of elimination were supplied. Ordinary binary Gaussian elimination performs the central computation. There is no demonstrated advantage over specialised linear algebra.

## 6. Computational accounting and status

Single Python 3.12.16 runs on the analysis machine. All timings are order- and implementation-sensitive. Training including exhaustive evaluation and all five orders took 1.665 s. The 144-structure test pass including generation, controls, repeat timings and data writing took 7.54 s. That excludes later symbolic work, the retrospective controls, independent certificate audit and full reproduction. The separate timings below are for the entire test batch with inputs already built.

| Work | Batch time |
|---|---:|
| All 769,248 nonleaf syntax evaluations | 2,563 ms |
| Independent semantic enumeration, 246,102 attempted operations | 3,046 ms |
| Per-instance greedy selection after full syntax evaluation | 270 ms |
| Colour refinement through stability | 36.9 ms |
| 16 nodes, short / individual / pooled / by type | 11.9 / 12.0 / 10.9 / 12.7 ms |
| 64 nodes by type | 40.8 ms |

Timed schedules exclude lookup and classification and benefit from warmed diagonal caches. Test preparation and classification are included in total time. The 16-operation schedules charge intermediate expressions but do not equalise internal row work. Dense composition can take cubic scalar work, converse and intersection quadratic, and reading the original relation can already cost quadratic space. There is no demonstrated end-to-end speedup over cheap fixed rules after training. Probability here economises a small search budget.

**Decision.** Keep the algebraic boundary and the compositional search. Preserve the failures in calibration, swap sensitivity, late-budget reversal, counting comparison and scale saturation. The next experiment should ask whether one can infer a useful structural property such as reversibility or a restricted image from a small, charged probe, then choose or build a new sequence conditional on the actual remaining ties. A clean challenge withholds entire useful expressions from the training library. Compare against short paths, counting, product search and direct elimination. No V53 neural run or human experiment was performed.

## Intellectual context

- [Fletcher et al., Relative Expressive Power of Navigational Querying on Graphs](https://arxiv.org/abs/1401.8201) and [their work on indistinguishability in relation calculi](https://arxiv.org/abs/1210.2688) situate this operator language and the distinction question. The finite capped pilot uses a specific fragment.
- [Brosnan, G-sets](https://math.umd.edu/~pbrosnan/Teach/403-13-02/gsets.pdf) gives the orbit and stabilizer background. The product search and group-action proof above are self-contained applications.
- [Lee et al., Accelerating Search-Based Program Synthesis using Learned Probabilistic Models](https://pldi18.sigplan.org/details/pldi-2018-papers/30/Accelerating-Search-Based-Program-Synthesis-using-Learned-Probabilistic-Models) and [Ellis et al., DreamCoder](https://arxiv.org/abs/2006.08381) give precedents for probabilistic program ordering and reusable abstractions. This pilot trains finite coverage schedules. It does not implement those systems or claim novelty for their general ideas.

V26–V52 antecedents, earlier controls and failures remain in the nested continuation. This work tests a hypothesis within finite relational mathematics. It leaves open the stronger proposal that most mathematical tricks decompose efficiently into a small universal grammar.
