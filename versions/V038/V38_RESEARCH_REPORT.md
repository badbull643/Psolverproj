# The Shape of a Problem · V38
## What can a measurement change before it changes the answer?

12 December 2026 · Internal research checkpoint

**Main finding.** Two problems can agree on the distribution of the answer after every observation of fewer than k bits and still have very different exact costs. Every bit can matter in both problems. What an observation changes first may be **which future observations matter**. That distinction gives a constructive rule for a family of nonlinear problems and shows where V37's method stops working.

We also proved an extension of V37 to affine promises. A separate test found that choosing one cheapest expression for a piece of information could exclude every optimal first move. The computations below use exact arithmetic and include failures. The mathematical models, polynomial language, examples and proofs were researcher choices. No general reasoning or originality claim follows.

## 1. Two problems that look identical to short tests

A hidden input contains r address bits and 2^r blocks of k data bits. Its length is n=r+k·2^r. All coordinates are independent fair bits when comparing probability distributions. The strategies must be correct on every input.

* Task A returns the parity of the data block selected by the address. Permuting the block labels or complementing the answer separately for each address is allowed.
* Task B returns the parity of all n bits.

Fix any set of fewer than k coordinates and any values for them. Every block has a free bit. Even if we now condition on the whole address, the answer to A is still fair. The answer to B is also fair. The same argument applies at every feasible transcript of an adaptive coordinate policy up to that length. Thus even exact low-order conditional probabilities cannot distinguish their costs. This does not cover arbitrary parity queries or access to the equations defining the tasks.

All coordinates are relevant. For a data bit choose its block. For an address bit, set the two selectable blocks to give opposite answers. Consequently a fixed nonadaptive list of coordinate reads must include all n coordinates in either task.

The optimal adaptive cost of B is n. For A it is exactly r+k. Reading the address followed by the selected block gives the upper bound. Section 3 proves the matching lower bound.

| Address bits | Block length | Input bits | Guaranteed identical answer distributions through this many reads | A optimal reads | B optimal reads |
|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 10 | 1 | 4 | 10 |
| 3 | 4 | 35 | 3 | 7 | 35 |
| 5 | 8 | 261 | 7 | 13 | 261 |
| 7 | 8 | 1,031 | 7 | 15 | 1,031 |

For k=r the first r−1 readings reveal no bias in either answer, while the ratio of optimal costs is (1+2^r)/2. Padding by irrelevant variables plays no role.

**Inside one problem.** Add a switch bit selecting A or B. After learning it, both children have the same set of unread coordinates, possible answers, number of completions, distribution of answers and conditional distributions through k−1 further reads. Their optimal remaining costs are r+k and n. This is a counterexample to merging states using any of those summaries alone.

A direct enumeration of all 65,536 four-bit functions tested the first coordinate as a switch. In 12,868 cases both children were nonconstant with equal answer counts. Their remaining depths differed by one in 3,168 cases and by two in 408. The AND versus OR diagnostic had equal ranges but different biases and equal cost two. The marginal checks also directly enumerated all short restrictions of the two tasks at (r,k)=(1,2),(2,2),(2,3).

## 2. Exactly where V37 breaks

V37 groups input readings until the possible affine outcomes first shrink. We can keep the **same linear outcome formula** in both tasks and change just the promise on legal inputs.

Append p extra bits z to the n original bits x. Promise that parity(z)=g(x), where g is A or B. Return parity(z). The output map on the enlarged cube is linear. The promise for B is affine and that for A is generally nonlinear. For either g the exact adaptive and fixed coordinate costs are

    adaptive = min(p, D(g)),    fixed = min(p, number of relevant coordinates of g).

Here D denotes optimal worst-case deterministic coordinate depth on the full x cube. Either read all p shares or compute g directly. Conversely a tree of worst depth below p cannot have read every share on any path. Simulate every share reply by zero. For any x the observed shares still extend to a legal input, since at least one share remains free. The simulation must therefore compute g on every x. The fixed-set proof is identical with a fixed observation list.

Under the uniform distribution on legal inputs, any proper subset of shares is independent of x. Thus for p≥k the two promises also have identical short transcript laws, including observed values and answer probabilities. Computations for r=1,k=2 and p=2,4,5 confirmed both formulas. At p=5 the nonlinear promise costs three adaptively and five by fixed readings. The affine one costs five either way.

**Why a fixed first group fails.** For a binary answer, reducing the range strictly on every branch means determining the answer. If a first batch must be chosen before seeing any replies, the cheapest guaranteed range reduction therefore costs the full fixed complexity. Choosing p=n for A separates that n-reading batch from an adaptive r+k solution. The individual readings before the first range reduction cannot be reordered freely.

### What survives on affine promises

Suppose the current legal states are an affine set x₀+U over the binary field, and y=b+Ax. Any acceptable relation on y is allowed. We observe individual coordinates, charge fixed nonnegative prices and allow unlimited rounds. Put K=U∩ker A. For a set H of coordinates let π_H be restriction to H.

Two replies to H yield identical possible y sets exactly when their difference belongs to π_H(K). Indeed translation by the corresponding kernel vector preserves y. Conversely, a common y value supplies two legal states with that difference on H and identical image. Thus equal-image children are related by a translation which flips specified future coordinate replies without changing their prices. The simulation must apply those flips to the subsequent plan.

Before seeing H, the possible replies form an affine translate of π_H(U). The number of distinct image classes is

    2^[dim π_H(U) − dim π_H(K)].

A group is informative when this exponent is positive. An inclusion-minimal informative group has exponent one, since adding one coordinate changes each projection dimension by at most one and dropping any member leaves exponent zero. All its replies split into two distinct image classes of equal dimension. One can construct the question as a parity of H that vanishes on π_H(K) but does not vanish on π_H(U).

**Exact recurrence.** Stop if an answer works on the full current image. Otherwise minimise, over minimal informative H, the sum of its prices plus the maximum continuation cost after reading H. Retain the actual restricted promise in each child. Equivalent children may be simulated by translation.

To prove sufficiency of these groups, take an optimal adaptive tree. Until the first image reduction, the reply classes are equivalent by the kernel translations just proved. At each such split, use the same optimal child implementation on both sides with appropriate flips. This fixes the sequence of coordinate names through the first informative prefix independently of earlier values. It must end because a nonterminal unchanged image has no common answer. Choose a minimal informative subset of that prefix and read it first. Reading the rest of the prefix next would still permit the original plan at the original cost. Optimising immediately after the smaller batch can only help. The reverse inequality follows because each such plan is an admissible tree. This proves the recurrence without assuming independent input coordinates.

The affine follow-up compared this rule with direct adaptive coordinate search on 90 small seeded promises in 5–7 coordinates, dimensions 3–5, prices 1–4. Half required the complete affine output. The other half allowed any true output index or a special answer at zero. All optima agreed and both trees were replayed on every legal state. Of 87 nonconstant tasks, 27 used more than one bit in the selected initial batch. The direct solver visited 8,771 states in 0.055 s. The grouped solver visited 1,474 in 0.021 s. Both used explicit small affine domains. The implementation checks the equivalence classes by enumeration and solves each actual reply. It does not benchmark a large implicit affine solver.

## 3. Constructing the first question from nonlinear information

Use the sign encoding F(x)=(−1)^g(x). For coordinate set S write χ_S(x)=(−1)^(sum of xᵢ over S). Each Boolean sign function has a unique real expansion in these Walsh characters. A query tree writes F as a signed sum of leaf indicators. An indicator is a product of factors (1±χ_{i})/2 for coordinates read on that path. Consequently **every nonzero spectral term is contained in the set of coordinates on some path**. Cancellation can remove terms. It cannot create a term absent from all paths.

With positive coordinate prices w, any exact tree costs at least the maximum total weight of a nonzero term. With budget B, a first coordinate must belong to every term of weight B. Otherwise a path covering that term would pay for the root in addition. At a tight bound the intersection gives candidate roots. An empty intersection refutes that budget. A nonempty intersection still requires checking both restrictions recursively. This uses the classical polynomial method [1] and is closely related to work on highest-degree monomials. The indicator argument works for any output with a fixed numerical encoding. For relations with many acceptable outputs one must justify which function or common certificate is being represented.

### Why it discovers the address

Write Z for the address coordinates and B_j for a data block. Each address indicator is a product of r factors as above. Multiplying it by ±χ_{B_j} gives terms on B_j∪T for every subset T of Z. Distinct blocks have disjoint data coordinates, so no terms cancel between blocks. The maximum degree is r+k. Its supports are exactly B_j∪Z, whose intersection is Z for at least two blocks. The minimum degree is k, consistent with correlation immunity [2].

The optimal first coordinates are therefore exactly the address coordinates. Every one works, since the same argument applies after either answer. Once the selector is known the remaining task is parity. This also completes the lower bound in section 1. The key distinction is between **changing the output distribution** and **changing which future variables can affect the output**. Each address reading halves the remaining candidate blocks without producing any immediate bias in the answer.

### Compact experiment and stronger control

The search was given only the number of coordinates, a common denominator and a shuffled expanded list of masks and signed integer numerators. The generator permuted coordinates, address labels and data signs. It withheld the roles of the variables and the selector. Restriction merges terms with the same surviving mask. A single character is implemented by reading all its coordinates. This terminal shortcut and deterministic low-index ties were shared across methods. An independent bottom-up reconstruction expanded each completed tree to check exact equality with the input polynomial.

| Method | Completed out of 12 | Optimal out of 12 | Search seconds |
|---|---:|---:|---:|
| Maximum-degree support intersection | 12 | 12 | 0.078 |
| Largest spectral influence | 7 | 0 | 0.522 |
| Largest immediate information gain | 4 | 0 | 1.028 |
| Support pairing, post-hoc | 12 | 12 | 0.109 |

Influence sums squared coefficients involving the coordinate. For uniform input the information gain ranking is by absolute singleton coefficient, since the two conditional means are the current mean plus and minus that coefficient. At the initial nodes all singleton coefficients vanish. These controls therefore depend on tie breaking. Runs stopped at 5,000 explicit split nodes, two million scanned term entries at split nodes or 128 nested explicit splits. Logged cap failures are incomplete attempts, not lower bounds on the best possible heuristic.

The stronger control looks for an index whose toggle pairs every support with another support. It can generate candidates from one anchor support. It matches the exact plans on this family because toggling an address bit preserves the support set. The structure is deliberately present in the supplied expansion. At 1,031 bits that expansion contains 16,384 terms, and its optimal plan costs 15 coordinate reads. The generation and saving of all inputs took 0.155 s, reading took 0.089 s, and verification of all intersection trees took 0.035 s. The initial compact script took 2.00 s with 150,192 KiB peak RSS. The comparator was added afterwards. Producing an exact sparse expansion from an arbitrary black box is a different task and can be expensive.

## 4. Exact tests and negative results

The primary finite experiment covered every four-bit Boolean truth table. It computed exact signed Walsh numerators by a fast transform, then solved the decision problem at increasing integer budgets with and without the term filter. A third solver recursively partitioned raw assignments directly and minimised over all coordinates. All three agreed on every optimum and every optimal first-coordinate set. They agreed again on 90 weighted cases using five through seven bits.

| Four-bit result | Number of functions |
|---|---:|
| Constant | 2 |
| Nonconstant with degree equal to exact depth | 61,014 |
| Exact depth exceeds degree | 4,520 |
| Degree budget impossible despite a nonempty candidate intersection | 2,704 |
| Degree tight but some surviving first choices fail | 864 |
| Tight budget forced one first coordinate by intersection | 2,792 |

For example, truth-table integer 24 means output one exactly at inputs 3 and 4, with bit zero first. Degree three leaves only the highest-index bit as a candidate at cost three. Full search requires four. For truth-table integer 965 the degree and optimal depth are three. The support intersection mask is 13, whereas only the coordinates of mask 12 can start an optimal tree.

The exhaustive batch shares a cache between functions in each method, so it is not a collection of independent timing trials. Both spectral solvers visited 319,274 cached states across the batch. Filtering reduced expansion work inside states and took 1.52 s versus 3.19 s unfiltered. The raw reference took 4.12 s with its cache reset for each function, and transformation took 0.388 s. On the 90 weighted tasks with new caches per task, the direct reference was fastest at 0.104 s. Filtering took 0.512 s versus 1.238 s without filtering, visiting 38,150 versus 98,856 states. The transform took 0.0034 s. The whole finite script took 11.96 s and 145,452 KiB peak RSS. These are single local measurements excluding startup, human analysis and research. The supplied small truth tables already require exponentially many entries.

## 5. Why equivalent expressions must sometimes be retained

A post-hoc extension combines the affine promise with a nonlinear Boolean answer. Parameterise the legal coordinates by xᵢ=cᵢ+ℓᵢ·u over binary latent variables u. A measured coordinate is a signed character in u. Distinct products of readings may now give the **same** character up to sign. For each nonzero spectral term s in the latent answer let

    m(s) = minimum cost of a coordinate subset whose ℓᵢ XOR to s.

If none exists, the term is unobservable. Otherwise the leaf-indicator expansion shows that some path contains a representative for s. Thus the maximum m(s) lower-bounds cost. At equality, for each tight s form the union of all its cheapest representatives' coordinate sets. Intersect those unions across tight terms. Every optimal first coordinate belongs to this result. Choosing a single representative before intersecting is unsafe.

In 240 follow-up cases with two extra linear coordinates, 22 functions were constant, 45 nonconstant cases attained the lower bound and 173 did not. Among the 45 tight cases the union rule preserved all optimal roots, and gave exactly the optimal set in 15. Choosing the first cheapest representative lost at least one optimal root in 26 and lost all of them in eight. Costs and roots were checked by direct minimax. Enumeration took 0.308 s. It used at most eight observable coordinates and is exponential in that number.

**Worked case.** Take three latent bits a,b,c. Up to known complements, observe b, a+b, a, a+b+c, c at costs 2,3,2,2,2. The target is one exactly when b=1 and c=0. Its nonconstant spectral terms are b, c and b+c. The last costs four and can be represented either by observing b and c directly or by observing a and a+b+c. The latter pair gives their parity but cannot determine the target. Selecting only this representation as a root filter loses both optimal choices. The cost-four tree must start with b or c. A cheaper expression for an intermediate fact can be useful for one purpose and leave the wrong information for the next step.

## 6. Public mathematical transfer

The [official 2013 Day 1 statements](https://www.imo-official.org/assets/documents/problems/2013/2013_eng.pdf) were selected as a complete day. The three manual attempts and the symbolic calculation were hashed before opening the [official shortlist solutions](https://www.imo-official.org/assets/documents/problems/2013/IMO2013SL.pdf). Prior exposure cannot be controlled. The detailed arguments in attempts.md form part of the checkpoint.

1. **Product decomposition.** Removing one unit-fraction factor according to the denominator's parity leaves the same obligation with exponent reduced by one. The frozen construction agrees with the parity induction in official N2, PDF page 53.
2. **Separating coloured points.** The proposed answer is 2,013 lines. The lower bound uses alternating points on a circle. The upper bound inducts on any odd number of points, temporarily removing the two ends of a hull edge. The arrangement for the smaller set determines whether one should isolate one endpoint or both. The official C-section solution on PDF page 23 also uses the hull, with a direct same-colour pairing construction. The induction illustrates conditional obligations. It was devised manually.
3. **Excircle geometry.** Weighted squared distances eliminate the contact circle's radius. The remaining condition factors into three possible right-angle factors and a strictly signed remainder. geometry.py records the exact symbolic factorisation. The official G6 treatment on PDF pages 49–50 includes a synthetic argument using arc midpoints, perpendicular bisectors and angles.

These are internally supported candidate proofs, with no official grading or inference that the automated method solved Olympiad problems. The human pilot remains separate.

## 7. Scope and next question

The main bridge from V37 is precise. On an affine domain and affine outcome, equality of reachable image classes comes with a translation transporting every continuation at equal cost. On general nonlinear problems the same outcome distribution may conceal different future dependencies. On a promised domain even a single spectral fact can have multiple equally cheap physical expressions.

For V39, ask whether useful representations can be recovered directly from compact local constraints when the full polynomial expansion is unavailable. Compare constructing only the necessary spectral or logical certificates against conventional simplification and decision diagrams. Charge for discovery and for checking that no missing term invalidates a proposed first move. Include adversarial cancellation, tied representatives and tasks where certificates must be abandoned. Distinguish worst-case guarantees from distributional estimation.

### Background and attribution

1. Harry Buhrman and Ronald de Wolf, [Complexity Measures and Decision Tree Complexity: A Survey](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf). The polynomial degree method and decision-tree complexity are classical.
2. Guo-Zhen Xiao and James L. Massey, [A Spectral Characterization of Correlation-Immune Combining Functions](https://www.isiweb.ee.ethz.ch/archive/massey_pub/pdf/BI431.pdf). The relationship between low-order independence and missing low-weight Walsh coefficients is established.

The address function, Walsh expansion and standard lower-bound techniques are familiar mathematical objects. This report develops their consequences for the project's cost and obligation questions. The prior-work search is limited. The internally derived claims have not received independent peer review.
