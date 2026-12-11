# The Shape of a Problem · V33

## What can change before we know the answer?

11 December 2026 · Internal research checkpoint

**Finding.** For quadratic intervals, the bounds alone generate an optimal space of changes that a valid answer can ignore. For finite lists of acceptable answers, we can construct such a space by recursively intersecting the lists. A voting example identifies precisely when a familiar algebraic object, a subspace with vanishing second differences, solves this search problem. A graph example shows why the useful representation may need to change during a solution.

These are exact results in specified observation models. The mathematical arguments and choice of languages were made by the researcher. The programs inferred directions, measurements and decision trees from matrices or complete answer tables. The programs did not invent the proofs, the linear observation model or the input encoding. The human experiment remains separate.

## 1. An operation that creates the next problem

Write A(x) for the nonempty set of permissible answers at state x. Suppose we want to ignore translations by every element of a subspace H. All states in a coset must then use a single answer. The exact remaining obligation is

    R_H(x) = intersection over h in H of A(x+h).

On a finite domain H is safe precisely when every such set is nonempty. For intervals the supremum construction of V32 gives the same test. When adding a binary direction v, compute

    R_(H + span(v))(x) = R_H(x) ∩ R_H(x+v).

This follows by splitting a larger coset into two smaller ones. If any set becomes empty, every extension fails. A surviving intersection can retain many alternatives. Choosing one prematurely may eliminate a later opportunity. The same rule holds over a finite field by intersecting all scalar shifts, or for a finite group by taking a coset decomposition of a larger subgroup. For group actions the order of action and coset representatives must agree.

The dual description is useful. Every collection of states with empty common answer forbids hiding the span of its differences from a selected member. Conversely every failed coset supplies such a collection. For a finite answer alphabet one can select at most one state excluding each answer. For real intervals a conflicting pair suffices. Arbitrary lists can require more.

For instance, on three bits, the majority-index answers for 001, 010, 100 are the complementary pairs of positions. Every two overlap. The triple has empty intersection. Translating by 011 or 101 alone is safe on the entire cube. Together they put the triple into one coset. Even checking **every** single translation separately misses this obstruction.

## 2. Quadratic bounds give the directions directly

Given rational symmetric A,B on all real n-space, seek a scalar between xᵀAx and xᵀBx. Count exact real linear observations, allowing an arbitrary decoder. Put D=B−A. A negative direction of D rules out feasibility. Otherwise a hidden displacement v must pass

    (x+v)ᵀB(x+v) − xᵀAx = xᵀDx + 2xᵀBv + vᵀBv ≥ 0 for every x.

First require Bv in the image of D, since a surviving linear term on its kernel is unbounded below. Take a basis V for that allowed space, solve DZ=BV, and form

    K = VᵀBV − (BV)ᵀZ.

For v=Vu, completing the square leaves exactly uᵀKu. Different choices of Z differ in the null space of D and give identical K. This is the V31 pair criterion. The constructive step here is to diagonalise K by rational congruence and **keep all nonnegative columns at once**, mapped back through V. Call the resulting basis H. The form is nonnegative on its span. Any larger subspace inside the allowed space intersects the strictly negative coordinate space by dimension, so it fails. This computes a maximum hidden space without an intermediate answer, eigenvalue approximations or a target rank.

Only afterwards choose M with kernel span(H) and maximise the lower bound along each hidden fibre. With Y=AH and E=HᵀAH, solve ET=Yᵀ. Finiteness follows from the upper bound at the starting point, hence E is negative semidefinite and Y kills its kernel. Completing the square gives C=A−YT. For a right inverse R of M, take W=RᵀCR and return (Mx)ᵀW(Mx). The zero-dimensional cases follow with empty matrices. Feasibility follows directly from the pair condition. This separates constructing the transformations from constructing a witness.

For example, between −x²−2xy and x²+y², the difference of the upper bound at (x+t,y) and lower bound at (x,y) is (x+t)²+(x+y)². Every horizontal translation passes. Maximising the lower bound over x then gives y². Removing the term −x² from the lower bound would still leave a feasible problem, yet that elimination would fail because −2xy is unbounded above at fixed nonzero y.

### Replay and cost

All 199 original matrices were used, including the infeasible one. The first pass wrote directions.json before any decoder or V31 solver ran. All 198 feasible ranks agreed with V31's independent formula p(A)+q(B), counting positive and negative eigenvalues respectively. In 138 cases the new space was larger than the common endpoint kernel. In 126 of those the common endpoint kernel was zero. These are the same inherited records and gains as V32. The change is the order of construction and what the solver needed to see.

| Stage | Seconds |
|---|---:|
| Read matrices | 0.012 |
| Construct directions | 0.473 |
| Through saving directions, inclusive | 0.489 |
| Construct and check decoder | 0.557 |
| V31 exact elimination including rank and checks | 1.868 |
| Endpoint rank only | 0.188 |
| Separate characteristic-polynomial and block audit | 1.174 |

The combined real script took 3.20 s and 83,208 KiB peak RSS. Maximum reported rational numerator or denominator length was 209 bits in both certificate collections, excluding intermediates. Sizes were 2 through 8. Dense elimination takes cubic arithmetic work with standard implementations, with potentially substantial fraction growth. The timings are single local runs with different checks, shared exact arithmetic and no claim of a speed advantage over optimised solvers. The endpoint test solves a stronger preservation problem. Prior V31 spectral and coordinate comparisons remain in the earlier archive.

## 3. A bridge from voting to second differences

A hidden bit vector x records votes. Return **one index** agreeing with the winning side. The winning bit f is determined by positive weights and no ties. Each input exposes a set of permissible indices to the table solver. A fixed binary linear observation of rank r is equivalent to hiding its kernel of dimension n−r.

**Claim.** A subspace H is safe exactly when, for every u,v in H and every x,

    f(x) ⊕ f(x+u) ⊕ f(x+v) ⊕ f(x+u+v) = 0.

Necessity follows because on each coset a single index works, so f equals one coordinate there. Conversely the identity makes f affine on that coset, since subtracting its base value gives an additive function. Write F=(−1)^f and Xᵢ=(−1)^xᵢ. Pointwise F times the sum of wᵢXᵢ is strictly positive. Average over the coset. Each FXᵢ is a signed character and its average is 0, 1 or −1. At least one average must be 1. That coordinate agrees everywhere, yielding the required index. This argument extends to any positive weighted tie-free vote of affine binary functions, including recoded inputs. For arbitrary Boolean voters the character argument need not hold.

Thus the fixed query cost equals n minus the largest dimension of an M-subspace of the vote function. M-subspaces and the linearity index are established objects in Boolean function theory [1]. The connection to selecting a common witness is the point of the argument. Checking a basis pairwise **at every input** suffices by expanding finite differences of sums of directions. The primary solver saw only permissible answer masks. The later derivative comparator had access to f.

### Equal weights give an exact classification

For odd n at least three, every single translation is safe since any two strict majorities intersect. Yet a safe H has at most two distinct coordinate functions restricted to H.

To prove the restriction, suppose three different restrictions occur. Subtract the first from the other two. These two nonzero distinct linear forms are independent over the binary field. Choose a two-dimensional subspace of H on which they remain independent by lifting a basis of their joint image. Group voters by their restrictions to this plane. There are three or four groups. Signs at a starting input can be chosen independently within each group.

* If three groups have odd size, set each of their signed totals to 1 and balance the remaining even group to zero.
* If one has odd size, set its total to 1, two even groups to 2 each and any remaining group to zero.

In both cases the resulting sign on the plane is the majority of three distinct characters, since no one of the three positive coefficients outweighs the other two. Factoring out the first leaves a majority of 1 and two independent signs. It is negative at exactly one of four points and cannot be a signed character. This contradicts the claim.

Conversely, with at most two groups the two signed totals have different absolute values since n is odd (include a missing group with total zero). The larger magnitude controls the vote throughout the coset. An index in that group agreeing with its net sign works. Coordinate restrictions separate all vectors in H, so its dimension is at most two. Independently flipping two nonempty blocks attains two. Thus **the exact fixed cost is n−2**, even for arbitrary parity queries. Comparing within each block attains it.

All optimal planes contain the global complement, and every plane containing it works. Their intersection recovers this one direction. For 3, 5 and 7 voters there are 3, 15 and 63 such planes. After recoding the common nonzero directions were 3, 27 and 14 in integer bit notation. The entire safe-subspace family therefore identifies only the complement direction up to linear change of coordinates. Every invertible map fixing that direction preserves the family. This information alone cannot recover the original coordinate system. Preserving the full answer masks also finds the complement more cheaply.

### How the classification breaks

Weights (1,1,1,2,2) give a counterexample with all five voters pivotal. Compare the two heavy voters. If equal, return either. If unequal, they cancel and one comparison among the three light voters suffices. Both comparisons can be scheduled in advance. The exhaustive solver found hidden basis 1,6,24, corresponding to three independently flippable blocks.

In general take one unit voter followed by k pairs of weights 1,2,4,…,2^(k−1). The highest agreeing pair dominates all lower voters, and opposite votes cancel. If none agree, return the singleton. This gives k fixed comparisons. To prove optimality, adjoining a new pair a,b changes the winning bit g into

    a ⊕ (a ⊕ b)(a ⊕ g).

Over the Boolean polynomial ring its degree increases by one from the initial degree one. The top terms involving g cannot cancel because the new variables are fresh. On each fibre of r fixed observations the winner equals a coordinate, so writing the winner as the sum of fibre indicators times these coordinates gives degree at most r+1. The same proof applies to adaptive depth r using path indicators. Thus **both costs are exactly k**. Every voter can be pivotal by cancelling higher pairs and arranging the lower votes. With the same 2k+1 voters ordinary fixed cost is 2k−1. Pairwise answer overlap alone sees no difference between these tasks.

## 4. When a representation should change during the solution

For a connected graph with m vertices, put a bit on each edge. At each vertex compare the parity of incident bits with a fixed charge. The total charge is odd. Return any violated vertex. This is the conventional Tseitin search problem [4]. The binary incidence map has image all even vertex vectors, since paths realise any pair of endpoints and edges contribute twice. Hence every odd violation vector is attainable.

A hidden change inducing nonzero syndrome difference d moves an even nonempty set of violations. Choose one vertex in its support and realise that singleton as the original violation set. The changed set is the rest of the support, disjoint from the singleton. Therefore only the kernel of the incidence map can be hidden. Fixed rank is exactly m−1.

Adaptively, split a known odd set of vertices into nearly equal halves and query the parity of the edges crossing the cut of one half in the original graph. Together with its known charge this tells which half has odd violation count. Continue there. This takes ceiling(log₂ m) queries, optimal since m singleton inputs require distinct leaves. On cycles one may always split contiguous intervals, using two edge bits per comparison.

A branch therefore creates a new permission to ignore information. An edge change that would be fatal on some inputs can be irrelevant once a different part of the graph is known to contain an answer. This distinction persists under invertible linear recoding for unrestricted parity queries. Pair queries may cease to suffice.

### Measured costs and controls

The finite solver was given 22 complete tables, eleven tasks and one invertible linear mixture of each. The table generators are hand specified. A fixed search extends bases in reduced row echelon order and updates residual sets. An adaptive search tries each possible parity split, keeping both resulting obligations, with memoisation and increasing depth. The latter is standard decision tree optimisation. No graph, vote formula, winning partition or branch rule enters either generic search.

| Original table | Preserve answer sets | Fixed parity | Adaptive parity | Adaptive pair |
|---|---:|---:|---:|---:|
| Ordinary votes 3, 5, 7 | 2, 4, 6 | 1, 3, 5 | 1, 3, 4 | 1, 3, 4 |
| Weights 1,1,1,1,3 | 4 | 3 | 3 | 3 |
| Weights 1,2,3,4,5 | 4 | 3 | 3 | 3 |
| Weights 1,1,1,1,5 | 4 | 0 | 0 | 0 |
| Cycles 3, 4, 5, 6 | 2, 3, 4, 5 | 2, 3, 4, 5 | 2, 2, 3, 3 | 2, 2, 3, 3 |
| Three pigeons, two holes | 3 | 3 | 3 | Impossible |

The pigeon task names a colliding pair **and its hole**. Complementing all bits preserves every comparison but changes the required hole. The cycle recodings also defeated pair queries in all four cases. Adaptivity improved 8/22 records, including recodings. In all three ordinary votes familiar pair comparisons matched optimal adaptive parity depth, consistent with prior work [2,3]. On a known cycle the explicit binary search above avoids building any table.

| Fixed method on 22 tables | Candidates or trials | Seconds |
|---|---:|---:|
| Recursive intersection | 8,027 | 0.0093 |
| Enumerate all kernels and check cosets directly | 68,044 | 0.438 |
| Enumerate observation matrices by rank, stop at first valid one | 62,754 | 0.387 |
| Greedy first-fit | No optimality guarantee | 0.0015 |
| Periods of answer set and first answer combined | Restricted objectives | 0.0010 |

Greedy attained every initial optimum. The period baselines each lost on 12 records. Table construction and saving took 0.0016 s, optimal decoder generation and verification 0.0010 s, coordinate and pair filtering together 0.0177 s. The initial finite script ran in 0.473 s, 9,728 KiB peak RSS. The separate audit including the direct observation solver, real audit and random tests ran in 1.67 s. Adaptive follow-up on 25 tables including three paired cases took 0.258 s overall, of which 0.236 s unrestricted, 0.0061 s coordinates, 0.0115 s pairs. No 20 s cap was hit. A null result means infeasible in that query language. Every successful tree was replayed on every state.

**Challenge after the first results.** On 1,000 seeded uniform nonempty four-answer tables over four bits, greedy lost 28 times, once by two measurements. In zero-based table 46 the unique optimal hidden plane has basis 6,8. Greedy retained only one dimension. Independent enumeration by observation rank confirmed all 1,000 optima. The challenge script including the weighted scan took 0.372 s.

Among sorted positive weights through six with odd total and all voters pivotal, 33/97 five-voter tuples and 40/162 six-voter tuples admitted a safe plane missing the global complement. These tuples can encode repeated voting rules. Greedy matched all their optima. On these 259 tables plus three ordinary ones, all 523,530 subspaces were covered by the exhaustive reference. Recursive intersections and the derivative method returned exactly the same lists as that reference. Respective search times were 0.148, 0.249 and 2.325 s. The bridge script took 2.75 s including paired checks of algebraic degree and decoding through nine voters, with full optimal search on the paired examples only through seven.

**Cost boundary.** A table has 2^n masks. An intersection update costs up to that many mask operations. The number of binary subspaces grows as 2^(n²/4+O(n)), by counting independent ordered bases and dividing by the number per subspace. Caching adaptive restrictions can also take exponential space or worse in n. A parity query may read every bit. These are information costs, separate from computation and input acquisition. Scripts use one machine, exact arithmetic, single-run timings excluding startup and research time. Structured conventional algorithms are far cheaper when the original problem description is available. These experiments do not establish general reasoning amplification, priority, independent replication or practical speed superiority.

## 5. Interpretation and next question

V32's circularity is resolved for the two explicit access models here. The quadratic method starts from compact bounds. The finite method starts from a potentially enormous table of all acceptable answers, which can itself require substantial solving. Neither result supplies a universal invention grammar. The common operation is to carry forward the full remaining answer obligation and use it to construct the next permissible change.

For V34, try to discover **conditional** transformations from compact constraints without tabulating all answers. A demanding target is to infer useful parity tests from locally specified violations when no graph partition or linear representation is supplied. Compare with direct elimination and known cut search. Include instances where the number of answers is exponential, and charge for discovering the representation itself.

## Prior work and scope

1. [Cubic bent functions outside the completed Maiorana–McFarland class](https://link.springer.com/article/10.1007/s10623-019-00712-y), on M-subspaces and linearity index.
2. [Majority and plurality problems](https://www.sciencedirect.com/science/article/pii/S0166218X12004039), adaptive and nonadaptive ball comparisons.
3. [Parity Decision Tree Complexity is Greater Than Granularity](https://arxiv.org/abs/1810.08668), majority bit complexity. Returning a majority index allows computing the bit with one additional query.
4. [Tseitin Formulas](https://eccc.weizmann.ac.il/report/2019/097/download/), background for the parity contradiction.
5. [Lifting to Parity Decision Trees Via Stifling](https://arxiv.org/abs/2211.17214), parity trees for relations.

These references locate the models and methods. The elementary proofs above stand on their own. No claim that the specific consequences are new to the literature. V31 and V32 proofs, limitations and failed variants remain in the nested continuation.
