# The Shape of a Problem · V34
## How many measurements can one contradiction replace?

11 December 2026 · Internal mathematical and computational checkpoint

**Result.** Given a finite family of mutually inconsistent constraints and a hidden state, return one original constraint the state violates. Let s be the fewest constraints that cannot all hold. For binary affine equations, real polyhedra or compact convex sets, a schedule with at most rⱼ simultaneous linear measurements in round j works exactly when

    (1+r₁)(1+r₂) ··· (1+rₜ) ≥ s.

This counts worst-case information in a specified model. It is an internal argument built from classical convexity, linear algebra and search. No literature priority or general problem-solving superiority is claimed. V33's graph result becomes one case. Here even an exact real-valued measurement, with infinitely many possible outcomes, cannot evade the bound.

**What was actually discovered by the programs.** Starting from equation coefficients, inequality coefficients or ball centres and radii, the programs identified contradictory subsets, constructed aggregate tests and generated branch-specific measurements. They received no graph partition, hidden coordinate change, answer table or optimal subset. The researcher supplied the input languages, algorithms, proof strategy and query model. Only the formal constraint stage is automated.

## 1. A worked example

Suppose a hidden point (x,y,z) must violate at least one of

    x ≤ 0,   y ≤ 0,   z ≤ 0,   x+y+z ≥ 1.

Any three can hold. Adding their four violation scores x, y, z and 1−x−y−z gives 1. Query whether x+y is positive.

* If yes, ask whether x is positive. Either x or y supplies the answer.
* Otherwise ask whether z is positive. If it is not, the fourth constraint fails.

Before the first measurement, three independent linear quantities are necessary for any fixed scheme. On the first branch all changes in z are irrelevant. On the other branch, redistributing x and y at constant sum is irrelevant. The new permission to discard information depends on the answer already obtained. The first useful mathematical object is a sum of two obligations. Neither variable alone describes it.

## 2. Statement and lower bound

Take all of real n-space, with each condition membership in a convex set Cᵢ, or all of a vector space over a field, with affine subspace conditions. There are finitely many conditions and their joint intersection is empty. States have no other promise. The output is any i for which x is outside Cᵢ. Exact deterministic algorithms can choose each round's linear maps from earlier observations, with no adaptation inside a round. Arbitrary computation and decoding are allowed. For the upper bound below, real convex sets must admit the stated separating certificate. This holds for closed polyhedra and for compact convex sets. The lower bound holds for all convex sets. An empty individual condition gives s=1 and costs zero.

**Adversary lemma.** Suppose every group of up to (r+1)k conditions can hold at some state in the current affine fibre. After r simultaneous linear observations there exists an outcome leaving every group of up to k conditions individually feasible as a group within the new fibre.

For each group of at most k, project its feasible region in the current fibre through the measurement map. Include the empty group, whose projection is the possible outcome set. These are convex subsets of real r-space. Every r+1 projections intersect, because the union of the corresponding constraints has size at most (r+1)k and has a simultaneous witness. By the finite Helly theorem [1] all projections share an outcome. Over a field the projections are affine subspaces and the same Helly bound follows from elimination. In an inconsistent collection of affine equations choose a basis of at most r independent coefficient rows and a contradictory extra row. Each row came from one of at most r+1 projected sets. Empty projections are already excluded.

If the product is smaller than s, take k at each step to be the product of the remaining factors. The lemma maintains feasibility for every single condition at the end. Any proposed output can still be true at some state with the same transcript. Thus no decoder can guarantee success. A real threshold query reveals no more than its exact underlying scalar, so the lower bound covers thresholds too. This argument avoids counting real-valued branches.

## 3. Constructive upper bound

Seek one affine score lᵢ for each of s conflicting conditions. In real space require lᵢ≤0 on Cᵢ and a strictly positive constant sum for all x. Over a field require lᵢ=0 on Cᵢ and a nonzero constant sum.

* For real inequalities Ax≤b, Farkas multipliers y≥0 with yᵀA=0 and yᵀb<0 give scores yᵢ(Aᵢx−bᵢ). For polyhedra, combine the scores belonging to each original condition. Over a field elimination gives the analogous equality contradiction. No minimum subset member can have identically zero contribution in such a certificate.
* For nonempty compact convex sets choose pᵢ in each set to minimise the sum of squared distances to their mean m. A minimiser exists by compactness. The minimum is positive since there is no common point. Differentiating along the segment from pᵢ to any z in Cᵢ gives (pᵢ−m)·(z−pᵢ)≥0. Thus lᵢ(x)=(m−pᵢ)·(x−pᵢ) works. The slopes cancel and the sum equals the minimum. This is an existence proof. The experiment implements specific ball certificates.

Partition the active indices into at most r+1 groups, each of size at most the remaining product. Query the sums of the first groups except the last. If any is positive, keep such a group. Otherwise the final one has positive sum. Over a field substitute nonzero for positive. The maintained obligation is only that the active sum is positive or nonzero. Its numerical value is unnecessary. Continue to a singleton. Real comparisons suffice. For fields other than the binary field the observation can be an exact scalar followed by a zero test.

Inside a branch, translating along any vector annihilated by every surviving score slope leaves all remaining tests unchanged. It need not preserve discarded constraints. This supplies conditional transformations directly. The construction does not enumerate all allowable transformations.

**Consequences.** Fixed cost is s−1. Fully adaptive cost is ceiling(log₂ s). Given q total measurements across t positive-numbered rounds, equalising batch sizes maximises capacity. If a≥b+2, moving one measurement from a to b increases (a+1)(b+1). Padding empty rounds is harmless. These are claims about worst-case schedules, independent of arithmetic work.

**Boundary.** In the plane take C₁ to be the open lower half-plane together with (0,0), and C₂ the open upper half-plane together with (1,0). These disjoint convex sets have s=2. Every scalar projection with nonzero horizontal coefficient maps both onto the entire line. Vertical projections share zero. No single linear measurement suffices. Two do. This refutes an unrestricted convex upper bound. The example uses nonclosed sets. It does not classify all unbounded closed families.

## 4. The cost of discovering the contradiction

A smallest contradiction minimises the public schedule requirement. An inclusion-minimal contradiction can be larger. Finding **any** certificate may be sufficient because many sizes round up to the same number of rounds.

### Binary equations

Rows are binary masks aᵢ and RHS bits bᵢ. A certificate is a selection XORing to (0,1) in the augmented rows. Gaussian elimination tracks the original row combinations. A basis of dependencies of the coefficient rows gives all candidates by Gray-code enumeration. With nullity d this visits up to 2^d combinations, with bitset XOR and population count. The first elimination contradiction and deletion to irreducibility are conventional controls. These controls also support exactly the same aggregate branching procedure.

The 28 cases include 24 seeded full-column-rank systems with 8 through 256 variables, three linearly mixed cycle systems, and a 64-row, 32-variable challenge. Five systems were consistent, including one random extra. For the 23 inconsistent systems the first elimination certificate used more rows in 18, but required more binary rounds in only **8**. Deletion used more rows in 16 and more rounds in 6. For the eight-variable cases an independent minimum-cost computation over attainable augmented sums checked the optima.

The challenge exceeded the original nullity limit of 18. The fallback tree initially used 15 rows. Deletion found 13. A meet-in-the-middle search storing subsets through size four ruled out sizes through eight, taking 0.70 s and 75,016 KiB peak RSS. It found no solution. A compiled follow-up took one odd dependency as offset and made the other 31 independent directions even by adding that offset where necessary. All 2,147,483,648 odd candidates were visited in 1.25 s in the compiled loop on one machine, plus 0.36 s to build. The minimum was **nine**, with witness mask 299685688643616. The prior exclusion through eight plus the witness checks this independently. Both 15 and 9 require four rounds. This is a concrete case where extra optimisation bought no reduction in fully adaptive depth.

### Real linear inequalities

Twenty-four shuffled difference-constraint systems on 6 to 48 variables, each with three extra directed edges, were also tested after invertible linear mixing. The generic solver saw only matrices and right-hand sides. It used rational elimination to compute a basis of the left null space of A. Write every multiplier as y=Dt in d free parameters. Intersecting y≥0 with sum yᵢ=1 gives a bounded polytope. Whenever a negative bᵀy is possible on a chosen support, minimising on the face defined by its zero coordinates yields a negative vertex with no larger support. A vertex requires d−1 independent zero-coordinate equations besides normalisation. Enumerate such choices and take the signed cofactor kernel vector in each case. Reject wrong signs and nonnegative objectives. Proportional nonzero coordinate equations can be deduplicated for enumeration, with original inequalities retained for sign checks. This is the classical alternative-polyhedron viewpoint [2]. The code uses direct determinant expansion, appropriate only for small d.

All these examples have nullity four. There were 2,364 candidate subsets across 48 systems, far below the per-case cap of 30,000. A conventional LP minimised the sum of multipliers with bᵀy=−1. Returned supports were reconstructed exactly and checked. A second reference on original graphs computed minimum negative closed-walk length by edge-count dynamic programming. A shortest negative closed walk contains no repeated internal vertex, since splitting a repetition gives a shorter negative part. Summing bounds around such a cycle proves inconsistency. Without a negative cycle, shortest distances from a new source give feasible potentials. Hence the graph reference gives the smallest possible number of conflicting rows. Invertible recoding preserves every subset's feasibility.

All 24 original sizes matched the graph reference, as did all 24 mixed versions. Of 28 inconsistent records, the LP used larger supports in six and needed an extra binary round in four. All 20 other records were feasible. Paired recodings are repeated mathematical instances.

### Query plans and work

Each inconsistent linear instance received a one-at-a-time plan, a plan allowing up to three queries per round, and a fixed plan. Every aggregate coefficient and branch membership was recomputed, every root contradiction checked, and every depth checked against the theorem. The audit also ran 64 random integer or binary states per plan, for 9,792 replays across 153 plans. The algebraic checks give universal validity in these models. Random replays check execution.

| Instance | s | Fixed queries | One at a time | Up to three per round | Worst path coefficient counts, fixed / one at a time |
|---|---:|---:|---:|---:|---:|
| Random 256, first record | 100 | 99 | 7 rounds | 4 rounds, 10 queries | 12,712 / 921 |
| Recoded cycle of 256 | 256 | 255 | 8 rounds | 4 rounds, 12 queries | 25,733 / 1,034 |
| Difference system g48_1 | 24 | 23 | 5 rounds | 3 rounds, 7 queries | 46 / 32 |
| Same after linear mixing | 24 | 23 | 5 rounds | 3 rounds, 7 queries | 692 / 194 |
| Repaired challenge | 9 | 8 | 4 rounds | 2 rounds, 5 queries | 124 / 69 |

Counts sum nonzero query coefficients along the most expensive syntactic path, with no reuse between nodes. This is a work proxy. Packed bit operations, parallelism and caching can change actual runtime. Input mixing leaves optimum depth fixed but can change evaluation work substantially.

### Follow-up on arithmetic cost

For binary branching, choose a half by repeatedly adding the row minimising the support of its partial sum. Break ties by index. Across 51 instances this reduced worst-path coefficient counts against interleaving on 38 and tied on 13. Against the median of 32 seeded random balanced plans per instance, it improved 36, tied 13 and lost two. On g48_1 it reduced 32 to 12, on its mixture 194 to 169, and on the recoded cycle 1,034 to 896. Construction took 0.019 s for a full greedy sweep versus 0.0030 s for an average random sweep. This is a post-hoc heuristic and it uses a different balanced split orientation for odd sizes. The original verifier accidentally returned just the left leaf list, triggering an assertion on the first tree. The corrected version checks both lists. The failed code and diagnostic rerun log are retained.

## 5. Nonlinear transfer

For equal-radius closed balls in real d-space, a common point is a centre enclosing the given centres within the allowed radius. A smallest enclosing ball has its centre in the convex hull of its boundary points [3]. Otherwise a small move towards their convex hull decreases every active distance while preserving strict slack elsewhere. Reducing a convex combination by affine dependencies leaves at most d+1 affinely independent points with positive weights.

Enumerate such supports in increasing size. Find their circumcentre m in the affine hull, squared circumradius R² and barycentric weights wᵢ. If R² exceeds the allowed squared radius ρ and weights are positive, the scores

    lᵢ(x) = wᵢ [ R² − ρ + 2(m−cᵢ)·(x−m) ]

sum to R²−ρ and are nonpositive on their respective balls by expanding squared distance and dropping the nonnegative quadratic remainder. The support is therefore inconsistent. The smallest-enclosing-ball argument ensures a support no larger than any inconsistent family. This constructs affine tests for a nonlinear membership problem.

The follow-up used three origin-and-unit-vector examples and 18 seeded clouds in dimensions two through four. All 21 outcomes agreed with a separate subset-coverage calculation solving equal-distance equations in ambient coordinates, without checking barycentric signs. Eight were feasible. Eleven needed only two balls, one needed three, and one needed four. Thus most successes were simple separations. Both methods use the same geometric theorem and SymPy. The reference is an internal audit, not a competitive high-dimensional solver. The main search took 0.259 s, the reference 2.35 s, and building and testing trees another 0.013 s. Exact rational calculations were used. This study does not warrant scaling claims.

## 6. Cost ledger and research judgement

| Primary linear experiment stage | Seconds |
|---|---:|
| Generate and serialise formal inputs | 0.081 |
| Read both input files | 0.003 |
| Binary dependency search up to cap | 0.061 |
| First binary elimination | 0.016 |
| Binary deletion filter | 2.775 |
| Exact real support search | 0.197 |
| LP with exact reconstruction | 0.093 |
| Graph reference on 24 original cases | 0.029 |
| Build all primary plans | 0.012 |
| Separate final linear audit | 0.411 |

The primary script including serialisation took 3.20 s, peak RSS 95,136 KiB. The separate compiled run took 1.62 s including build, after the failed subset search. The cost follow-up took 0.193 s. These are single local runs excluding interpreter startup, manual formalisation, design, web research and writing. Binary masks used up to 256 input bits and 272 selection bits. Real input coefficients had absolute value at most 16. Elimination and reconstruction used exact integers and rationals except the floating LP proposal. Intermediate bit growth was not instrumented. No claim of asymptotic numerical efficiency follows.

The main explanatory result is a link between a global contradiction and the exact capacity of each round of local observations. How to find the contradiction efficiently is a separate discovery problem. For the linear tasks a conventional proof of infeasibility already provides a valid plan. Spending more work to shorten it is attractive only when the target schedule or arithmetic cost merits it. No result here establishes a general advantage over conventional mathematics.

**Next test.** Given a compact presentation and a budget, search for a certificate that fits the budget and has cheap aggregate tests. Avoid optimising size beyond the next useful threshold. Challenge the idea with tasks where the output must satisfy several conditions simultaneously and a single violated constraint no longer suffices. Preserve cases where ordinary elimination or direct problem-specific search wins.

## Prior art

1. H. G. Eggleston, [Helly's theorem and its applications](https://www.cambridge.org/core/books/abs/convexity/hellys-theorem-and-its-applications/3DF1A6945664E99B82A22BC98959C0D8). The adversary argument applies the finite theorem to projected feasible regions.
2. John Gleeson and Jennifer Ryan, [Identifying minimally infeasible subsystems of inequalities](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/RyanJennifer2.pdf). The distinction between minimal and smallest is important here.
3. [ETH Zürich dissertation, §3.2, Lemma 3.2](https://www.research-collection.ethz.ch/server/api/core/bitstreams/9a4297ec-f7cb-424f-8048-870ddc9607d6/content#page=60), support property of the smallest enclosing ball.

The literature check is limited. V33 gives the earlier graph and finite-table work. Internal derivations and audits are not independent peer review.
