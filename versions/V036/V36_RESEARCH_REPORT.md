# The Shape of a Problem · V36
## When enough questions remain, what makes the next one useful?

11 December 2026 · Internal research checkpoint

**Result.** Work backwards from a possible final answer. A query can be cheap enough to ask and still consume resources that a later witness needs. If a particular answer is unavoidable on some input and certifying it uses the whole budget, the first measurement can involve only coordinates needed by that answer. Intersecting several such requirements can force one useful measurement even when the remaining number of questions permits every first choice.

The result concerns deterministic parity measurements and a specified coefficient cost. It does not establish a principle of human creativity. The formal problem and search languages were supplied by the researcher. The programs chose measurements from the equations. No human study or model evaluation ran.

## 1. A five-bit case discovered in the small run

One of the new examples, basis5_9, asks for any false equation among these six. Addition means XOR.

| Row | Equation |
|---|---|
| 0 | b + c = 0 |
| 1 | a + b + c = 1 |
| 2 | a + c + e = 0 |
| 3 | c + d + e = 0 |
| 4 | d + e = 1 |
| 5 | e = 1 |

Four questions are allowed. Their cost is the total number of coefficients used on the most expensive path. For instance asking for a+b+c costs three. Repeated use is charged again. A single bit costs one.

The coefficient rows have rank five and XOR to zero, while the right sides XOR to one. Every odd violation pattern is possible, including one in which only row 1 fails, another in which only row 2 fails, and another in which only row 3 fails. A correct strategy must be able to certify each of those three answers.

At a cost budget of three, the first question can only use coordinates common to all three rows. Their supports are {a,b,c}, {a,c,e} and {c,d,e}. Their intersection is **{c}**. No original equation asks for c alone.

* If c=0, rows 3 and 4 disagree on d+e. Read d and e to choose the false one.
* If c=1, read a. For a=0, rows 0 and 1 disagree on b. For a=1, rows 2 and 5 disagree on e.

Three readings suffice. Three are necessary because a possible sole violation has weight three. With four questions and no cost limit, every one of the 31 nonzero parities could come first, since the answer could be ignored and the three-step plan used afterwards. Under the cost limit, exactly one can come first. This is a post-hoc illustration from a seeded sample.

## 2. The general argument

Let a hidden vector x be binary. Each obligation gives an inconsistent list of equations a·x=b. Return one violated index in each list. A transcript restricts x to a nonempty affine fibre. Let W be the span of coefficient vectors already measured. For a row a define

    δ(a,W) = min over v in W of weight(a+v).

**Witness cost lemma.** Certifying this row as violated throughout any later leaf requires at least δ(a,W) further coefficient uses. At the leaf the row must belong to the span of all observed coefficients, since otherwise its value varies on the fibre. Thus a differs from an element of W by a sum of future queries. The weight of a sum is at most the sum of their weights. The argument also works with nonnegative additive coordinate costs.

Now suppose a first question q costs w and the remaining budget before asking it is B. The row can be used afterwards only if

    w + min(δ(a,W), δ(a+q,W)) ≤ B.

This follows by adjoining q to W. It is independent of the reply. In each obligation discard rows that fail this test. If any resulting list is consistent on a proposed child fibre, the question is impossible. Even when inconsistent, its smallest contradiction must fit the remaining depth capacity.

In detail, with d questions left including q, reduce the augmented rows using the transcript. For each retained list, a contradiction of at most 2^(d−1) rows must either already exist or be obtainable under both replies. In the latter case some subsets of at most that size must sum to (q,0) and (q,1) in the reduced coordinates. This is the V35 test applied to **affordable answers only**. Joint feasibility still requires recursion. The test can pass questions that ultimately fail.

**Why a tight answer forces the first question.** At the root W is zero. If a has weight B and must be reported on some input, a nonconstant first q must obey

    weight(q) + weight(a+q) ≤ weight(a).

For binary masks the left side equals weight(a) plus twice the number of positions used by q outside a. Consequently supp(q) is contained in supp(a). At an arbitrary transcript the analogous statement holds for some minimum-weight representative of a modulo W, by equality in the triangle inequality. Different mandatory rows may have multiple such representatives.

For a minimally inconsistent binary list all rows are mandatory. Removing any one permits the others to hold, and the omitted equation then fails. More generally, before any query the lowest coefficient budget that can possibly suffice is at least the smallest weight threshold for which the rows at or below that threshold are inconsistent, maximised across lists. The same threshold rule works on fibres with δ replacing weight.

**Redundancy matters.** In the list a=0, a=1, b+c=0, the last equation uses both units of a budget of two. Asking for a solves the task. Treating the last equation as mandatory would incorrectly forbid that choice. The general solver uses residual inconsistency to avoid this error.

**Beyond equations.** For any finite answer relation and positive coordinate costs, a transcript mentioning a set S of coordinates is constant under all changes outside S. Therefore for each input x the coordinates touched along its path must contain a certificate, meaning a set whose values force the reported answer to be valid. If every certificate at x costs at least B and a strategy costs at most B, its first support must lie inside a minimum certificate at x. This applies even to other query languages when each query is charged at least the total cost of the coordinates it uses. Finding those certificates efficiently is an additional problem. Parity equations give a tractable special case for mandatory rows.

## 3. Small exact experiment

We kept all 62 V35 small records, with depth set to the previous optimum plus one, capped at the input dimension. We added 30 connected graphs with an odd total charge and 30 randomly recoded minimally inconsistent binary systems. The latter two groups have four to six input bits and depth one above the single-list optimum. All 122 satisfy V35's local slack condition. This means every first direction passes each separate depth test. It does not imply every direction works jointly.

The discovery run increases cost from one until a tree is found. Prior costs are used only in checks. We then ask for every feasible first question at the optimum B and verify impossibility at B−1. Each split is represented by its cheapest lift modulo previous measurements. An independent audit enumerates actual states and minimises over all parity splits, with no row-based pruning. It checks every optimal root set and the actual leaf answers of the returned trees.

| Solver on the two decision budgets | Cached states visited | Seconds |
|---|---:|---:|
| V35 depth filter, memoisation and remaining-cost cutoff | 116,178 | 2.071 |
| Stronger control, affordable rows at each visited node | 49,654 | 0.797 |
| Test affordable future rows before branching | 16,910 | 0.516 |
| Coordinate questions only | 14,304 | 0.330 |

The stronger control was added after the initial results. Its matched rerun gave 2.059 s for the first method and 0.519 s for the proposed method. Restricting to coordinates changed the feasible set. It achieved the optimum at the allowed depth in 79 cases and missed it in 43.

At B, after dropping unaffordable first queries, 4,341 options remained across the 122 records. Looking ahead ruled out 3,054. Full recursion retained 694 of the remaining 1,287. Only seven records had a unique optimum first direction. The solver therefore often narrows the search without uniquely determining an operation.

| Group | Cases | Roots before lookahead | Eliminated | Actually optimal | Coordinate method matched |
|---|---:|---:|---:|---:|---:|
| Inherited | 62 | 2,237 | 1,604 | 283 | 45 |
| New graph | 30 | 1,037 | 608 | 232 | 17 |
| New recoded | 30 | 1,067 | 842 | 179 | 17 |

**Discovery costs.** Starting at cost one and stopping at the first solution took 0.180 s with lookahead, 0.233 s with the stronger control and 0.865 s with the basic control in the matched follow-up. Lookahead was faster than the stronger control on only 65 of 122 individual discovery runs. Its benefit was more consistent when enumerating all optimal roots, winning 115 of 122 comparisons for the two decision budgets. The small times are sensitive to noise. No statistical performance claim follows.

The primary run, including its own discovery and three decision arms, took 3.12 s and 9,344 KiB peak RSS. The separate exhaustive audit took 16.37 s and 21,980 KiB. The matched follow-up ran for 4.71 s in total. These are single-machine local timings. The small algorithm still enumerates up to 2^n masks per visited state and shortest XOR tables can be exponential in rank. Pruning a large fraction of candidates is different from generating the few useful ones directly.

## 4. Constructing questions without enumerating masks

### A high-rank graph family

Start with a three-edge star and designate its centre as the root. At each step join the roots of two copies by an edge and retain the left root. Call the maximum degree h, starting at three. There are 2^(h−1) vertices. Replace every edge with t independent parallel bits. Each vertex equation requires the XOR of incident bits to equal its assigned charge. The total charge is odd. The program receives shuffled equations and coordinates.

For a connected graph the incidence columns span all even vertex vectors, since a path produces a pair of endpoints. Every single vertex can therefore be the sole violation. The two highest-degree vertices for h>3 each have weight ht. Their incident supports intersect in exactly the t copies of the joining edge. At budget ht any first parity must use a nonempty subset of this intersection.

Ask for the XOR of the full bundle. Summing equations in each half identifies which half contains an odd number of violations. Adjust the boundary charge using the answer. The smaller task has budget (h−1)t. Continue recursively. At the terminal star, ask for the combined violation parity of two leaves. If odd, check one of those leaves. If even, check the third leaf to distinguish it from the centre. Cost is 2t+t in two questions.

Thus the construction attains cost ht and depth h−1 simultaneously. The mandatory maximum row proves the cost lower bound. The number of possible singleton answers proves the depth lower bound. With one extra question all first questions pass the depth test. At that depth and optimal cost, **exactly 2^t−1 first masks work** for h>3. Any proper nonempty subset can be followed by its complement in the bundle, recovering the combined parity at unchanged coefficient cost. The algorithm uses the full bundle. For t=1 the root is forced.

All 18 combinations of h in {3,4,5,7,9,11} and t in {1,3,6} were solved. Every emitted leaf implication was checked using elimination on the path. The connected incidence rank reaches 1,023. At h=11 and t=6 there are 6,138 hidden bits. With eleven questions allowed, cost 66 leaves 63 possible roots out of 2^6138−1 nonzero masks. The selected plan uses ten questions. Only its first intersection and subsequent graph components were needed to generate the splits.

| Example | Interleaved row sums, depth / cost | Balanced edge, depth / cost | Intersection with terminal shortcut, depth / cost |
|---|---:|---:|---:|
| h=4, t=1 | 3 / 14 | 4 / 4 | 3 / 4 |
| h=7, t=3 | 6 / 291 | 7 / 21 | 6 / 21 |
| h=11, t=6 | 10 / 8,616 | 11 / 66 | 10 / 66 |

**Conventional comparison.** The balanced edge method with the same terminal shortcut also achieved both optima on all 18. The performance gap against unstructured row sums reflects the construction and ordering. The structural bound explains the allowable roots without improving on this specialised control.

Input generation for small and large groups together took 0.072 s. Large JSON reading took 0.032 s. Across all 18, raw row sums, balanced edges and the intersection method took 0.010, 0.098 and 0.077 s respectively to build, plus about 0.019–0.021 s per arm to audit. The stronger balanced-edge follow-up took 0.091 s to build. The main large run including writes took 0.329 s and 21,020 KiB peak RSS. The initial compiler attempted an edge split on two disconnected leaves. We corrected the terminal handling and accounted for already queried bundles in the structured plans. The original attempt and failure log remain.

### A family outside ordinary graph incidence

The five-bit example in section 1 includes a column appearing in four rows. We used it as a seed after seeing the results. Take two copies on disjoint coordinates, select a maximum-weight row in each, add the same fresh bit to those two rows, and choose charges of odd total parity. Shuffle both kinds of indices. Repeat the join k times with two copies at each level.

The coefficient rank is one less than the row count. Inductively, any dependency must include all or none of each child by restriction to its old coordinates. The new column forces both choices to agree. Hence every odd violation pattern is possible. The only two new maximum rows each have weight 3+k and intersect in just the fresh bit. It is the unique cost-optimal first question. Deleting that column exposes two components, and its value indicates which has an odd residual obligation. The bottom problem has the same cost for any odd charges by translation of the input. This works more generally for a connected minimally inconsistent base with a cost-optimal plan attaining its maximum row weight and no zero coefficient rows.

The solver received equations, selected the bit by intersection, recovered components by shared support and used the small exact solver on up to six rows. Tests at k=0,1,3,5,7 reached 768 rows, rank 767 and optimal depth and cost ten in the largest case. The generated first bit in that case had index 589 from zero and was absent as a standalone equation. The largest case took 0.0019 s to generate, 0.041 s for the plan and 0.187 s for leaf checks, excluding a separate rank check. All five cases used a terminal seen during development. This demonstrates scaling of a deliberately constructed recurrence, not discovery on independent high-rank data.

The first follow-up verifier incorrectly required each output to occur at exactly one leaf. The seed can legitimately repeat an answer. A revised verifier permits repeats and checks leaf implications and coverage. A missing helper and a fresh-column indexing collision in the generator were then corrected. The failed runs are preserved. All reported large results use corrected inputs.

## 5. A limitation that grows without bound

Individual witness costs can badly underestimate how hard it is to locate a witness. Consider the same odd-charge graph problem on a complete graph with n vertices. Every row has weight n−1.

Without a depth cap, minimum coefficient cost equals the minimum worst-case number of coordinate queries. A parity can always be simulated by reading its coordinates, while any coordinate query is itself a parity. This observation holds for any answer relation under the present cost model.

For a connected graph let H(G) be the coordinate complexity. A one-vertex graph costs zero. Querying an edge removes it and adjusts both endpoint charges. If the remaining graph is connected, both resulting charge patterns have odd total and are equivalent by translation. If the edge is a bridge, either side can be made the odd side by the answer. The even side can be fixed to a satisfying assignment, forcing the search into the odd one. Conversely, we may ignore the even side. Thus H equals one plus the minimum over first edges of the maximum H of the resulting components. This is the classical edge-ranking recurrence [1,2].

Equivalently, for a connected graph of at least two vertices minimise over splits into two nonempty connected induced parts:

    number of crossing edges + maximum of the two internal H values.

For the upper bound query all crossing edges and locate the odd side. For the lower bound follow an optimal edge-deletion strategy until the first disconnection. All edges across that final split have been paid for. Restoring earlier internally deleted edges to each side can increase its H by at most their number, because they can be queried first. This proves the lower bound.

On complete graphs, splitting off j≤n/2 vertices costs j(n−j) before the larger side. Induction gives

    H(K_n) ≥ (n²−1)/3,

since 3j(n−j)+(n−j)²−n²=j(n−2j)≥0. For powers of two equal splits attain equality. This is a consequence of known edge-ranking theory, included to identify the failure mode. The ratio to the maximum row weight is then (n+1)/3. The cost of locating a violation can exceed the cost of verifying one by an arbitrarily large factor.

For the four-vertex complete graph the two exact solvers found the following frontier.

| Allowed parity questions | Minimum coefficient cost | Optimal first directions |
|---:|---:|---:|
| 2 | 7 | 3 |
| 3 | 6 | 18 |
| 4 | 6 | 33 |
| 5 | 5 | 6 |
| 6 | 5 | 6 |

At depth three, one above the depth minimum, the optimum costs six even though every single answer costs only three to certify. A further round can widen the range of optimal choices without lowering cost. The recurrence check in limits.py also verifies the numerical lower bound through n=256. It does not test all graphs of those sizes.

## 6. Interpretation and next experiment

The budget can select useful questions even when the number of remaining rounds imposes no first-step constraint. The strongest direct construction occurs when several unavoidable outputs consume the entire budget. More generally the affordable-row filter cuts off unproductive branches. The main weakness is its reliance on the price of individual certificates. The complete-graph example identifies a second expense, the cost of locating a valid certificate among alternatives.

**V37 proposal.** Develop lower bounds on the cost of locating a witness from how alternatives interact. Start from compact constraint systems whose columns can occur in more than two equations. Test whether the graph cut recurrence extends, and actively seek counterexamples where deleting a coordinate couples more than two residual obligations. Compare against established edge rankings, conventional elimination and exact small-state search. Charge the cost of discovering any decomposition. No claims of literature priority or universal reasoning gains.

### Related work

1. [Rankings of Graphs](https://epubs.siam.org/doi/abs/10.1137/S0895480195282550), on graph rankings and complete graphs.
2. [Finding the edge ranking number through vertex partitions](https://www.sciencedirect.com/science/article/pii/S0166218X12003927), partition recurrence.
3. [Edge ranking of weighted trees](https://www.sciencedirect.com/science/article/pii/S0166218X05003598), including multitrees.
4. [Optimal edge ranking of trees in linear time](https://hub.hku.hk/handle/10722/152303), background for specialised graph algorithms.
5. [Query Complexity of Search Problems](https://eccc.weizmann.ac.il/report/2023/039/), background on relations and search.

The search for related work was limited. The rank and witness arguments are internal mathematical derivations. The computational checks are reproducible internal validation, not independent review.
