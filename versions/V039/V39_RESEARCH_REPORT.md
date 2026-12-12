# The Shape of a Problem · V39
## Recovering necessary information from compact equations

12 December 2026 · Internal research checkpoint

**Question.** V38 selected measurements from a supplied Walsh expansion. Can the original circuit tell us which terms force a first move without generating that expansion?

**Result.** Yes, when the function admits a manageable layered linear representation. An exact calculation retains a basis of partial products at each boundary and recovers the largest nonzero spectral weight, a term achieving it, and the best term omitting each coordinate. A second test checks whether the surviving coordinates can be combined into a parity. On the largest constructed case it found the unlisted question “do inputs 308 and 517 differ?” and verified a 40-reading optimum on 542 bits. The mathematical model and algorithms were designed by the researcher. The program received a gate list, variable prices and an output index. No selector labels, tree decomposition or spectral coefficients were supplied.

**Boundary.** A well-ordered conventional decision diagram also achieved 40 readings and matched all twelve structured optima. The new evidence concerns the ability to derive a lower bound and an explicit intermediate quantity. There is no demonstrated general speed advantage. The successful ordering was developed after several failures on these same inputs. The structured circuits deliberately contain recoverable relationships.

## 1. Why the new question can help

Imagine two switches. One controls the choice between two calculations. The other controls whether the first switch has its usual meaning or its reversed meaning. The combination that matters is whether the switches disagree. A circuit may implement this by crossing two paths, without computing a separate disagreement bit anywhere.

In the smallest structured example, all ten possible single-coordinate readings left nine other relevant variables in the worse branch. The solver instead derived the parity of bits 0 and 3. Its value selects one of two four-variable calculations. Reading those two bits and then the four needed bits costs six. The first question is a mathematical summary. Its evaluation still costs two raw readings. A direct diagram in the input index order took eight readings. A better ordering also took six.

Three separate claims are involved.

1. A lower bound forces the first coordinate into a set.
2. A symmetry check shows that only the parity of that set matters for the continuation.
3. Constructing both continuations proves the bound is attainable.

The second and third steps can fail even if the first succeeds. Section 6 gives an explicit failure.

## 2. From equations to an exact lower bound

Let x consist of independent binary coordinates, with positive integer reading costs wᵢ. The task is to evaluate a Boolean circuit g on every x, using adaptive coordinate readings with minimum worst-case cost. Computation after reading is free in this observation model. We measure discovery time separately. The sign output F(x)=(−1)^g(x) has the unique expansion

    F(x) = Σ_S c(S) (−1)^(Σ_{i in S} xᵢ).

As in V38, the indicator of any leaf expands into characters supported on subsets of coordinates read on its path. Therefore every nonzero term must be contained in at least one path. Put

    D = max { w(S) : c(S) ≠ 0 },
    D_without(i) = max { w(S) : c(S) ≠ 0 and i outside S }.

Use minus infinity for an empty maximum, encoded as −1 in the program. Any tree costs at least D. At budget D its first coordinate must be in

    H = { i : D_without(i) < D }.

Indeed a term of weight D omitting that coordinate would require a path costing strictly more than D. Strict positivity is used here. Irrelevant variables have D_without(i)=D and are skipped. For a constant output no question is required. For positive D an empty H disproves a D-cost plan. A nonempty H only gives necessary candidates.

### The compact input to the calculation

Compile the circuit to a reduced ordered binary decision diagram (ROBDD) using a unique node table, elimination of equal children and memoised Boolean Apply. The variable order is chosen by a separate heuristic. At the boundary before a variable, list the possible residual diagram nodes. A node skipping the variable stays where it is. Terminals similarly persist. Let Aᵢ(0), Aᵢ(1) be the two transition matrices from this list to the next. Starting at a single node α and ending with the column β of terminal signs,

    F(x) = α A₁(x₁) A₂(x₂) … Aₙ(xₙ) β.

The index order here is the chosen diagram order on relevant variables. Define Mᵢ(0)=Aᵢ(0)+Aᵢ(1) and Mᵢ(1)=Aᵢ(0)−Aᵢ(1). For a support mask s the unnormalised coefficient is

    2^n c(s) = α M₁(s₁) … Mₙ(sₙ) β.

This follows by distributing the character sum. The factor 2^n counts only relevant inputs in this formula. Each bit of s specifies whether a variable enters the proposed mathematical term, independently of the hidden input x. A negative contribution may cancel a positive one. Merely counting paths through these matrices is unsound.

### A weight-ordered basis

At a boundary, associate each partial choice with its row vector, weight and mask. Sort by decreasing weight and retain a vector only when it is linearly independent of previously retained vectors. Keep the actual generating mask and a scaled copy of its original vector. Elimination residues are used for independence checks only.

**Invariant.** Every original partial vector of weight t is in the span of retained vectors of weight at least t.

This holds at the start. Suppose it holds before a step. Multiply a representation of the original vector by the same next matrix. All representing vectors acquire the same weight increment, so the property holds among the generated candidates. Scanning in decreasing weight expresses each rejected candidate in terms of earlier vectors with at least its weight. Substitution proves the invariant at the next boundary. The argument also holds for columns built from the right.

If an original prefix has a nonzero product with some continuation, at least one retained prefix of at least that weight has a nonzero product with that same continuation. Otherwise linearity would force the original product to vanish. This proves preservation of the best nonzero weight. It also explains why keeping just the single heaviest vector can fail. A continuation may annihilate it while accepting a lighter independent vector.

**All exclusion tests.** Keep a forward prefix basis before each position and a backward suffix basis after it. At position i, force Mᵢ(0) and maximise the combined weight among retained pairs u,v with u Mᵢ(0) v ≠ 0. This gives exactly D_without(i). First replace an optimal prefix while holding its actual suffix fixed, then replace its suffix while holding the selected prefix fixed. The invariant prevents a loss at either step. Every retained pair is itself represented by a genuine mask, which gives the reverse inequality. We also retain one witness for each finite maximum.

This two-sided test matters under ties. Keeping one arbitrary witness for D and declaring all its variables necessary would generally be wrong. Even keeping a basis at the final scalar output alone loses information about alternatives. Testing the omission at the appropriate boundary restores it.

### Generality and cost

The proof only requires a chain of linear maps over a field and additive choice weights. Each layer can offer more than two alternatives. One can similarly constrain the allowed alternatives at any one position. For a tree of bilinear combinations on disjoint sets of choices, the same substitution works one child at a time. The outside of a fixed subtree acts as a linear functional when the other choices are fixed. This is an internal extension of the argument, not an experiment on general tensor networks. Repeated variables across subtrees require consistency constraints and may destroy the small representation.

At most W vectors survive a layer of width W. With two choices there are at most 2W extensions. Ordinary dense elimination and the pair tests cost O(nW³) field operations with matrix products shared across pair tests, plus sorting. Storing suffix bases takes O(nW²) field elements and mask bookkeeping. The implementation uses sparse transition pairs, Python integer masks and fraction-free elimination with greatest-common-divisor normalisation. These bounds do not treat arbitrary-precision arithmetic as constant in practice. The program records the bit size of normalised retained entries and pivot rows, excluding temporary products. Width can itself be exponential in the circuit input size. Construction, repeated conditioning and searching for a good order are outside the single two-sided pass.

The method draws on established decision diagrams [1], Walsh transforms [2], linear representations and white-box polynomial identity testing [3]. The weight and exclusion proof above is supplied to make the application checkable. No claim of literature priority is made.

## 3. When to invent a parity

For a nonempty candidate set H, choose one anchor i in H. For every other j in H, hold all other variables symbolic and check both identities

    g(i=0,j=0) = g(i=1,j=1),
    g(i=0,j=1) = g(i=1,j=0).

The anchor-pair flips generate all even flips of H. Thus these tests are necessary and sufficient for the answer to depend on the coordinates of H only through their parity, together with the remaining inputs. Equality of entire residual diagrams checks the identities exactly. Evaluate both parity branches by fixing all of H to zero or setting only the anchor to one. Recurse on the new residual functions.

If D equals the cost of all relevant inputs, direct evaluation after reading those inputs already attains the lower bound. This provides a terminal case. Otherwise an empty intersection or a failed parity test stops this particular synthesis heuristic. Even when parity suffices, committing to reading every member may waste work. The program accepts an optimality claim only after recombining the plan to the original diagram and checking its worst path equals D. Costs in the recursive structured runs are unit prices. The weighted small runs test spectral bounds, not a general optimal weighted plan generator.

## 4. What was supplied, constructed and checked

The primary protocol was recorded before execution. Seed 3901 generates acyclic lists of AND, OR, NOT and XOR gates with shuffled input roles and random commutations. The solver sees all gates, so structural clues remain available. There is no source-code parsing or independent problem formalisation.

### Small direct checks

The 120 circuits have five through ten input variables, positive integer prices from one to four, and twenty cases per size. Half include cancellation between two syntactically different distributive forms. For those cases the final answer is a single surviving bit. A simple local folder propagating constants and identical arguments recovered exact support on 39 of 120, including zero of the 60 cancellation cases. This is a deliberately limited comparison. The ROBDD itself recovers exact relevance in all 120.

For each circuit and both primary orders, an independent full truth-table Walsh transform matched the maximum weight, the intersection, every omission maximum and all returned witness masks. The full transform and direct gate evaluation took 0.049 s combined. The DFS symbolic run including order calculation took 0.015 s, including about 0.008 s to compile. Local simplification took 0.0007 s. These were tiny, often highly reducible circuits. The direct check found only 1,082 nonzero terms across all 120.

### Structured selection problems

A complete tree of height h uses two fresh switch bits at every internal node. Crossing the two continuations implements an exchange without a dedicated gate for the parity of those bits. Every leaf has k fresh bits and outputs the XOR of k/2 disjoint pairwise ANDs. The generated inputs contain the expanded gate network. The solver receives neither h nor k as parameters, and has no access to the generator's role lists. The analysis below uses their known construction as a check.

For the sign of one AND all four two-bit Walsh coefficients are nonzero with magnitude 1/2. Multiplying the independent pair signs gives 2^k nonzero terms in each leaf, including a common constant 2^(−k/2). A leaf's selection indicator multiplies h factors of the form (1±χ_pair)/2, hence has 2^h terms. A term with at least one data bit identifies its leaf, so cannot cancel against another leaf. The common constant parts of all leaves add to a single constant because selection indicators sum to one. The exact number of nonzero terms is therefore

    1 + 2^(2h) (2^k − 1).

Every highest-degree term uses all k bits of one leaf and both switch bits at each of its h ancestors. Its weight is 2h+k. Their common set is precisely the root pair. Conditioning on its parity exposes a smaller copy of the same problem. This proves why the compact algorithm can recover the entire selector plan for these inputs. It also establishes the answer independently of the programme's reported degree.

**Largest case.** The input has 542 variables and 651 gates. Its expansion contains 1,099,511,627,521 nonzero terms by the formula above. We did not enumerate them. The successful order had maximum live width 20. The initial spectral pass considered 23,786 candidate vectors, with normalised sizes up to 20 bits. It found the parity of zero-based inputs 308 and 517. Four successive two-bit choices and 32 final data readings cost 40. The successful full calculation including diagram construction, recursive synthesis and verification took about 0.276 s locally, excluding earlier failed orders.

Across the twelve cases the checker verified 78 internal parities and 90 terminal blocks. None of the 78 recovered parities or their complements occurred as a gate output in the corresponding original circuit. This is an exact comparison of functions under the same diagram order, not a claim that a human could not spot the crossed switches. A second signed-count recursion checked the principal witness and 1,596 finite exclusion witnesses directly on the diagrams. Bottom-up recomposition verified the plans symbolically, and 768 seeded evaluations compared them with the raw gates. The smallest structured spectrum was also checked by a full transform.

## 5. The cost of discovering the order

The original orders were depth-first traversal (DFS) of reachable gate inputs, and numeric input order. Each run capped allocated nonterminal diagram nodes at 40,000 and live spectral width at 64. The node count includes intermediate diagrams. The width guard applies when analysing each residual. We kept the same caps on retries.

| Variable order | Direct diagram attains optimum | Verified parity plans | Total parity pipeline seconds, all 12 attempts |
|---|---:|---:|---:|
| Numeric index | 0 | 2 | 0.447 |
| DFS | 2 | 8 | 0.528 |
| Descending direct input uses | 2 | 7 | 0.744 |
| DFS, smaller input support first | 2 | 8 | 0.552 |
| Single-use input pairs last, other inputs by distance | 12 | 12 | 0.543 |

A count of zero includes cap misses. The direct diagram is evaluated by following its input decisions and skipping absent variables. The last three orders are informed retries. Sorting by input use was less successful than plain DFS. The final rule groups two primary inputs consumed only by the same binary gate, placing those pairs last in DFS order. Other inputs are sorted by shortest gate distance to the output, with DFS ties. The rule exploits structural regularities of this generator. In particular, the paired data inputs are easy to identify from their use counts. The result is not blind transfer.

Across all five orders the parity pipelines took approximately 2.81 s summed over structured cases including failed attempts. The final order alone used 0.0032 s for ordering, 0.0381 s for compilation, 0.260 s for root analysis, 0.239 s for recursive construction and 0.0021 s for final verification. If one only needs a working evaluation procedure on this family, a good ordering and the diagram are enough. The spectral pass supplies an optimality certificate and a derived expression.

For an example where construction helps even with the same ordering, plain DFS on t2_32 yields a diagram that can read all 134 variables. Starting from that diagram, the reconstructed parity plan needs 36. The better final ordering already yields direct depth 36. This distinction separates improving a fixed representation from outperforming a conventional solver allowed to choose its representation.

**Other controls.** The one-step criterion minimising the worst remaining support tied all variables on t1_4 (nine remaining) and t2_4 (21 remaining). A cofactor baseline that first filtered for input reuse missed useful singly occurring switches. The stronger follow-up scanned candidate pairs in diagram order for simultaneous-flip invariance and preferred balanced support reduction. In the final order it matched nine optima and exhausted diagram allocations in three cases, taking 0.361 s over all twelve. Its repeated symbolic restrictions consume the node cap. This is one implementation of the comparison, not a lower bound for cofactor methods.

Generation and saving took 0.020 s. Whole-program times, partly overlapping the figures above, were 1.05 s for both initial orders including small cases, 1.38 s for the input-use retry with its comparator, 2.15 s for the two further orders with their comparator and 1.24 s for the completed audit. Highest recorded process peak RSS among these was 78,596 KiB. An initial audit stopped on a missing import before comparison. The corrected audit ran to completion. All times are single local runs excluding interpreter startup, research and manual proof work.

## 6. Challenge and failures

After the structured study we tested 28 ordinary circuits on four, six, eight and ten bits. Each size included unsigned greater-than, final addition carry, equality, parity of pairwise products, strict majority, and divisibility by three and five. The last two take the full input as one binary number. Every case had full degree and exact worst-case cost equal to the number of inputs. Ordinary diagram depth matched. These are useful correctness checks but give no evidence that a new selector is needed. Full Walsh and exhaustive minimax checks were run on these cases and on two inherited negatives.

| Case | Lower bound | Exact cost | Outcome |
|---|---:|---:|---|
| Four-bit truth mask 24 | 3 | 4 | Recursive attempt reached an empty forced set |
| Four-bit truth mask 965 | 3 | 3 | Candidate set failed the parity test |
| Two-level switches, equal leaf sizes 4, 6, 8 or 10 | 8, 10, 12, 14 | Same | All four reconstructed |
| Two-level switches, leaf sizes 4, 6, 8, 10 | 14 | 14 | Candidate set failed the parity test |

The final case is particularly instructive. Only the largest leaf contributes at weight 14. Its ten data bits and four switches all lie in the common maximum support. Their joint parity does not determine which smaller calculation to use. A direct diagram reading the decision variables in their supplied numerical order has worst path 14, proving equality with the bound. The lower bound correctly constrains the first move but pooling every candidate into one operation is too strong. These follow-ups used 1.58 s including exact small references. No order tuning was performed on them.

## 7. Research judgement and next question

The advance over V38 is a way to derive necessary spectral information without receiving an expanded spectrum. The most useful general principle is that a partial mathematical expression may be dropped when it is linearly generated by alternatives of at least equal weight and every future operation acts linearly on that boundary. This lets the search retain alternatives that can survive different cancellations. The generality depends on finding a small interface. Compiling arbitrary circuits to such a representation remains difficult.

**V40 proposal.** When a necessary set is too large to be a useful operation, which subsets should be combined? In the unequal-branch case a selector pair remains hidden among data variables. Investigate several weight levels or restrictions instead of relying on the leading level alone. Compare against symmetry generators, cofactor splits and direct diagram reordering. Include unequal and overlapping continuations, unstructured inputs and cases where the diagram alone wins. Count failed order searches. The human study remains separate.

### Background

1. R. E. Bryant, [Graph-Based Algorithms for Boolean Function Manipulation](https://doi.org/10.1109/TC.1986.1676819). Ordered reduced diagrams and Boolean operations.
2. [Decision diagram method for calculation of pruned Walsh transform](https://qcg.engin.umich.edu/wp-content/uploads/sites/393/2018/06/00908990.pdf). This work predates the present study. No priority claim is made for selective spectral computation.
3. R. Raz and A. Shpilka, [Deterministic Polynomial Identity Testing in Non-Commutative Models](https://www.cs.tau.ac.il/~shpilka/publications/RazShpilka_PIT.pdf), and M. Forbes and A. Shpilka, [Quasipolynomial-time Identity Testing of Non-Commutative and Read-Once Oblivious Algebraic Branching Programs](https://arxiv.org/abs/1209.2408), for related linear-algebraic methods.
4. H. Buhrman and R. de Wolf, [Complexity Measures and Decision Tree Complexity](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf), for polynomial degree and query complexity.

These sources locate related techniques. The proofs, checks and claims here are internal and do not establish research novelty or peer review.
