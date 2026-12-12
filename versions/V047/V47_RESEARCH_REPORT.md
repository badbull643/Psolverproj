# V47 | When can we stop looking for a better plan?

The Shape of a Problem · 12 December 2026

A plan can cost 19 with one visit to a block of information, still cost 19 with two, then fall to 18 with three. Even arbitrarily long runs of equal prices can precede a saving. So a failed attempt to improve a plan gives poor grounds for stopping.

**A stronger question works. After any partial answers, can a single read reduce the remaining restricted price by more than the read costs, even under the less helpful answer?** If this never happens, the restricted plan is optimal. If it does happen, the sizes and locations of these drops put a ceiling on what any number of returns can save.

V47 follows the second route proposed in V46. It constructs a lower bound from a feasible but constrained strategy. It also tests whether that strategy can guide short proofs. The block is supplied. No optimal read order, proof replies or price correction are supplied to the search. This is a controlled test of constructing a mathematical object from existing information. It does not establish general representation discovery.

## 1. What price means

A total Boolean table has independent input bits split into X and Y. A deterministic tree reads bits adaptively at positive integer prices and must always answer correctly. Cost is the largest path sum. A visit is a maximal consecutive run of X reads. The outside Y can be read before, between and after visits. At a residual problem s (some answers fixed), let D(s) be unrestricted minimum cost and U(s) the minimum with a fresh allowance of v visits, v ≥ 1. Write T for U at the root. Restriction cannot raise either price, since a tree can simulate known answers for free.

The pathwise cap of v visits corresponds to v−1 unresolved exits in V44–46 after pruning useless reads. At each switch out of X with distinct remaining rows, some fixed remaining Y assignment still distinguishes two X completions. On that continuation another X read is necessary. Thus a v-th unresolved exit would force a path with v+1 visits. Conversely each return follows an unresolved exit once redundant X work is pruned. A row is the function on remaining Y obtained by fixing X.

The V45 k=2 construction was rerun by capped feasibility search. Budgets 18, 18, 18 respectively failed, failed and passed with zero, one and two exits. Both failures became feasible at 19. More generally, V44's proved premium at exit cap k is max(0, ceil((N−k−2)/(2k+3))) above 5N+4. For N ≥ 5 this equals one from ceil((N−5)/3) through N−3, then zero at N−2. The plateau length grows without bound. Its relative height shrinks, so this argument leaves the fixed-relative-slack question open.

## 2. A necessary obligation for any improvement

For each residual and available read of cost c, record a = U(s) and b = max U(child) over possible answers. Call a > c+b a violation. Only X reads can violate the inequality because prefixing one Y read uses no visit.

**Theorem.** The following conditions are equivalent across all restrictions of a fixed instance.

1. There are no violations.
2. The v-visit optimum equals the unrestricted optimum everywhere.
3. The v-visit and (v+1)-visit optima agree everywhere.

For the first implication, answer each query by retaining a child of price b. The price falls by at most the spending. At a leaf the price is zero, so every exact tree has a path costing at least the starting U. Feasibility gives the reverse inequality. The second implication follows by nesting. For the last, prefix any read and then allow v fresh visits. This costs at most c+b and uses at most v+1 visits. Equality therefore rules out a violation.

In particular, along the indicated replies to an optimal tree, the sum of the excess drops a−b−c is at least T−D(root). Some positive excess must occur if any improvement is possible. It might occur well below the root. Conversely, a violation can be confined to a restriction that never determines the root cost.

## 3. Inventing a lower bound from the upper prices

Keep only the triples (a,b,c), losing the identities of the residuals. Seek a nondecreasing correction φ with φ(0)=0 and φ(a) ≤ c+φ(b) for every triple. The preceding adversary proof then lower-bounds D(s) by φ(U(s)). The strongest such correction has a short construction.

    L(0) = 0
    L(t) = min { c + L(b) over triples with a ≥ t > b },  1 ≤ t ≤ T.

For every positive attained price a, the first move of an optimal restricted tree has c+b ≤ a, since refreshing the visit allowance can only help its children. Iterating from T to zero gives a crossing for every threshold. Hence the recurrence is finite. To see monotonicity, a candidate for t+1 with b < t was already available for t. A candidate with b=t costs more than L(t). Each strict drop satisfies the required inequality at t=a, and a flat edge satisfies it by positivity. Finally any admissible φ obeys φ(t) ≤ φ(a) ≤ c+φ(b) for each crossing. Induction gives φ(t) ≤ L(t). This proves maximality **within this scalar monotone class**.

Equivalently draw free upward edges between price levels and a downward edge of length c for each drop. L is shortest distance to zero. Free upward moves can combine incompatible histories, explaining why the bound can be weak. With real prices the same construction works on the finite set of attained levels. The adversary and correction arguments extend to finite answer alphabets by taking the largest child price. More generally they need a terminating observation tree, feasible upper prices zero at terminals, and the stated crossing property. The visit equivalence additionally uses the rule for prefixing a read.

Consequently **all future savings together are bounded by T−L(T)**. A sufficient stopping test at relative tolerance ε is T ≤ (1+ε)L(T). A simpler comparator sets λ=max(1,max (a−b)/c). The rounded function ceil(t/λ) is feasible for integer c, so L always dominates it.

A conventional way to restore context is to start H₀(s)=L(U(s)) and set Hⱼ₊₁(s) to the minimum over reads of cost plus the larger child Hⱼ, with zero on constants. The inequalities above give H₀ ≤ H₁. Monotonicity and the minimax equation give Hⱼ ≤ Hⱼ₊₁ ≤ D. After as many rounds as free bits this is exact by induction. We added one and two rounds as an exploratory follow-up.

## 4. Two tiny tests that separate the claims

Both use three X bits then two Y bits, unit cost, bit zero fastest. The table strings are in input.txt.

| sweep5 case | One visit | Two visits | D | Rate | L | Degree | Violations at root / total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 403 | 5 | 4 | 4 | 3 | 4 | 4 | 0 / 2 |
| 925 | 4 | 4 | 4 | 2 | 3 | 4 | 0 / 1 |
| 4 | 5 | 5 | 5 | 5 | 5 | 4 | 0 / 0 |

In 403, fixing bit 1 to one makes reading bit 0 drop the price from 4 to 2 even in the worse branch. The symmetric restriction also works. The correction at levels 0 through 5 is (0,1,2,3,3,4). It proves that only one unit can be saved. Case 925 retains the first violation but degree rules out any root saving. In case 4 the price argument succeeds where degree falls short.

V46's indistinguishable last-visit summaries also separate here. On the one-outside-bit test both cost 5 initially. The g6 correction ends at 4 and g7 at 5. In the original seven-bit context both start at 7 and the bounds end at 6 and 7 respectively. All four match unrestricted minimax. V47 uses additional information from restrictions, consistent with V46's impossibility result.

## 5. Full sweep and conventional controls

These are all 82,136 inherited representative and stress records from V43–46. They are dependent, selected examples. The 23,847,048 residuals count repeated tables separately. Four further witness records are excluded from aggregate counts. We rederived unrestricted and limited optima from truth tables, checking inherited root figures. No random resampling or fresh holdout was used.

| Inputs | Records | One visit suboptimal | Missed by opening check | Violation despite optimal root |
|---|---:|---:|---:|---:|
| Five bits, unit prices | 11,484 | 54 | 23 | 29 |
| Five bits, prices 1 through 5 | 67,452 | 476 | 174 | 140 |
| Stress | 3,200 | 9 | 8 | 65 |
| Total | 82,136 | 539 | 205 | 234 |

The opening check asks whether any first read followed by a fresh one-visit plan beats T. Every root in this sweep reached D by two visits. V45's separate 19-bit case prevents extrapolating that observation.

| Lower bound | Equals D | Proves one visit optimal |
|---|---:|---:|
| Weighted real polynomial degree G | 74,533 | 74,377 |
| Worst drop rate | 81,363 | 81,363 |
| Scalar correction L | 81,737 | 81,365 |
| Larger of L and G | 81,826 | 81,440 |
| One refinement | 81,805 | 81,401 |
| Two refinements | 81,981 | 81,491 |

L strictly improved the rate 773 times. It matched D on 372 of 539 genuine gaps. It beat degree on 7,486 records and lost on 107. Two refinements combined with degree matched D on 82,037. A matching lower bound is a certificate of the optimum only when accompanied by a feasible matching plan. The first column measures agreement against exact search. The second uses the one-visit upper cost itself. L certified the 5% condition on 81,370 records, only five beyond exact equality.

G is the largest sum of variable prices in any nonzero multilinear monomial. Summing the indicators of accepting leaves represents the function, and each product of literals has weight at most path cost. This proves the weighted lower bound. See [Buhrman and de Wolf on decision-tree measures](https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf). The potential proof is related to [consistent search heuristics](https://inst.eecs.berkeley.edu/~cs188/fa23/assets/notes/cs188-fa23-note03.pdf), with a worst-answer choice for each query. Shortest paths, minimax backups and polynomial bounds are conventional. The visit application and scalar characterization are internal derivations with no claim of priority or external review.

## 6. Can we check only the obligations needed?

To prove D(s) ≥ b for a positive target on a nonconstant table, every read costing c < b needs at least one child with D ≥ b−c. Other reads already cost enough. A degree bound can discharge the entire obligation. Otherwise choose the child with larger U or larger degree, breaking ties toward zero. Exact search tries the other child on failure. Price-guided modes reject U < b immediately. The degree-guided mode uses T as its starting target and no descendant U. Failed greedy attempts are inconclusive.

| Reply rule | Proved D ≥ T | Distinct state and target pairs summed | Degree transforms | Search seconds |
|---|---:|---:|---:|---:|
| Larger U alone | 81,528 | 4,584,082 | 0 | 0.511 |
| Larger U with degree closure | 81,555 | 188,345 | 187,764 | 0.101 |
| Larger degree with degree closure | 79,176 | 168,650 | 257,939 | 0.052 |
| Try either with degree closure | 81,597 | 190,531 | 188,911 | 0.048 |

The exact method recovered the last 42 proofs at 2,186 extra pairs. No successful proof contradicted unrestricted minimax. The greedy price rule with degree proved 7,178 cases beyond root degree alone. Comparing the two greedy modes also changes access to U-based rejection. The counts include failed searches. Single-run timings are order-sensitive. The exact method's small overhead in states makes it the sensible choice here when U is available.

Saved proof graphs need neither U nor a visit policy to verify a lower bound at the stated target. A separate Python checker validated 724 nodes in 16 successful graphs covering four tasks, computing monomial coefficients directly by alternating sums. Across seven examples it recomputed prices for 5,589 restrictions using the V46 row menu and checked root corrections via all-pairs shortest paths. The stored certificates concern lower bounds. Feasible upper costs were checked by dynamic programming without exporting full trees.

## 7. What the experiment costs

The two C++ runs include four extra witnesses in the timers. On this host, encoding from saved inputs took 0.873 s. The full sweep took about 0.189 s in input and loop overhead, 0.108 s for relevance masks, 0.067 s for unrestricted minimax, 0.198 s for the one- and two-visit computations together, 0.199 s for scalar analysis including checks, 0.021 s for root degree and 0.101 s for refinement. The separate targeted run used 0.160 s for input and overhead and 0.222 s preparing all one-visit prices and masks before the search times above. The degree-only comparison could omit descendant price computation if given T. All runs start with full tables. Inherited data creation, reporting and compilation are separate. Full replay including compilation, summaries and sample verification is itemized in replay.log, with cumulative child peak RSS of 125,140 KiB including compilers.

For n bits there are 3^n restrictions and n·3^(n−1) candidate reads across them. Fixed-visit DP takes O(v n 3^n) operations. The dense scalar implementation adds O(n 3^n + T³) time and O(T²) price storage, with prebuilt adjacency using O(n 3^n) space. Root degree costs O(n 2^n). Memoized proof search can have O(T 3^n) distinct positive targets paired with states, plus branching, map and degree costs. Only small exact integers were used. The separate V45 feasibility replay uses binary-field degree and different code.

**Direct minimax is cheaper here.** The targeted proof search reduces the number of proof obligations but still constructs all U values. The high match rates partly reflect that one visit was already optimal in 81,597 cases. Sampling residuals and ignoring missing constraints would invalidate the scalar guarantee. The general discovery problem, a uniform return bound at fixed relative slack for three rows, and the equal-two-visit separation remain open.

## 8. Next experiment

Test whether the price-guided proof can be built without computing every restricted price. First freeze a set of tasks outside the inherited three-row collection. Compare lazy feasible upper estimates, degree-only proof search and exact minimax with common caching and charged target construction. Record false stops, inconclusive attempts, reconstruction costs and total time. A proof may use a guessed ordering because each obligation is checked. An unchecked guessed lower bound is unsafe. No human or controlled model trial was run.
