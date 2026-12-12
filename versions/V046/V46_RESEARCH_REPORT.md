# V46 | What survives a pause?

Shape of a Problem · 12 December 2026

**V45's two blocks are interchangeable in every Boolean task that permits only one visit to the block. A single extra visit separates them.** The difference lies in which cost reductions a single first query can guarantee across both replies. We reduced the separating task from seven inputs to five, the minimum number of outside bits for these two fixed blocks. The resulting optimal costs are four and five.

A second result limits this insight. We can hide the distinction behind any fixed number of raw reads while preserving a 25% cost gap. A bounded number of visits and a bounded number of early reads are different restrictions. The uniform relative-slack question from V45 remains open.

## 1. A five-bit example that explains the difference

The independent block bits x₀,…,x₃ form the index x₀+2x₁+4x₂+8x₃. At each index use the following fixed tables inherited from V45.

    g₆ = 2 2 0 2 0 1 0 1 0 0 2 1 1 0 2 0
    g₇ = 2 2 0 1 1 0 2 1 0 1 2 1 0 0 1 0

Every bit costs one. Introduce a single outside bit y. The required answer is **one for label 0, y for label 1, and zero for label 2**. A strategy must be correct on every assignment. A visit is a consecutive run of block reads. Outside observations may occur before and after a visit. All costs below are worst path costs. One can prune irrelevant reads, so two visits allow one unresolved exit.

### A four-read plan for g₆

Start with x₃. Neither outcome eliminates a label.

* If x₃=0, read x₀. When x₀=0 the answer is x₁ OR x₂. When x₀=1 the answer is x₂ AND y. Both routes fit four reads including the first two.
* If x₃=1, pause and ask y. When y=0 we need to detect label 0. Read x₂. If it is zero return NOT x₁, otherwise return x₀. When y=1 we need to exclude label 2. Return NOT (x₁ AND NOT x₀).

Fixing y=0 already requires four reads in the worst case, as the label-0 indicator has four-bit decision complexity. For a direct check, its seven ones in g₆ give a nonzero alternating sum on the four-cube. Hence the plan is optimal.

For g₇, the signed sum of the five-bit answer over inputs, weighted by (−1) to the number of one-bits, is 2. A tree of depth at most four partitions the input into constant subcubes with at least one free bit, each contributing zero. Five reads are necessary and sufficient.

No outside bits means only a Boolean function of the label. Every nonconstant one is a label indicator or its complement, and costs four for either block. The one-bit example is therefore minimal in outside input count for this pair. The search tested all eight contexts with no outside bit and all 64 with one. Four of the 64 separated the two unrestricted costs. With two outside bits 292 of 4,096 did.

## 2. What the first observation buys

Each block has V45's price vector (3,4,4,4,4,3,3,3) for first label loss, full identification, three label indicators and three promised pair tests. Even a much finer description agrees at the root. For each block the only undominated vector of worst identification costs by label is (4,4,4). Yet after one query the available choices differ.

| First X query | g₆ remaining cost for replies 0 / 1 | g₇ remaining cost for replies 0 / 1 |
|---|---:|---:|
| x₀ | 4 / 4 | 4 / 3 |
| x₁ | 4 / 4 | 3 / 4 |
| x₂ | 4 / 4 | 4 / 4 |
| x₃ | **3 / 3** | 4 / 4 |

These are residual costs for the five-bit task with one more X visit allowed and y still free to be asked. Both blocks contain opportunities to save a read. Only g₆ puts two useful opportunities on opposite replies to the same first question. A worst-case solver has to choose that question before it knows the reply.

### The original seven-bit task

The outside index is y₀+2y₁+4y₂. Return bit g(x) of the corresponding entry in (6,0,2,2,7,5,1,7), numbered from bit zero. For g₆, reading x₃ first leaves cost five on either reply. Each other X start leaves a cost-six branch. A start at y₀ also attains six overall. For g₇ all first moves have a cost-six continuation.

Here is a six-read schedule for g₆. Read x₃ and y₀. If y₀=1, rows 0 and 2 coincide. Test label 1 and spend one outside read on the selected row. If y₀=0 and x₃=0, the three row prices are (1,2,1). Identification can attain (3,2,3), so at most four more reads suffice. If y₀=0 and x₃=1, ask y₂. For y₂=0 the only nonconstant row is label 2, and identification can attain (3,3,2). For y₂=1 only the distinction of label 0 is needed, priced at two, followed by at most one outside read. All routes fit six.

Independently, for g₇ the full signed sum is 2, forcing seven. For g₆ restricting x₀=0 gives signed sum −1 on six bits, forcing six. The seven-bit difference is now explained by an explicit compatible choice and matching lower bounds.

## 3. The information needed for a last visit

For a residual X task, retain its possible labels, the cost of each label indicator and the set of achievable identification price vectors after removing dominated vectors. A price vector gives the largest amount paid on any path ending at each label in one tree. A missing label receives the sentinel −1. For a query of price c, choose one vector from each child, take the coordinatewise maximum and add c to each present coordinate. Union over queries and discard vectors no better in any coordinate. A known label has price zero. Induction proves this computes the entire undominated set. Unnecessary reads can be suppressed.

At entry to the last X visit, merge labels whose outside rows agree on the currently possible Y assignments. Before leaving X, a correct tree must distinguish the resulting row classes. Otherwise two inputs at the same X leaf would need different answers for an identical remaining Y input.

* With one class, pay only for solving the common outside row.
* With two classes, pay the price of the corresponding binary distinction plus the larger remaining outside cost. A pruned optimal binary tree has a deepest sibling pair with opposite outputs at the same price. The same lower bound holds for any pruned tree.
* With three classes, let cᵢ be the optimal cost to finish outside on row i. The minimum cost is the minimum over retained vectors a of maxᵢ(aᵢ+cᵢ). Independence lets the adversary realize the worst outside assignment for each X leaf.

Before X entry one may also ask Y questions, applying the same rule recursively to both replies. Thus equal descriptions give equal costs in every one-visit Boolean context, for arbitrary positive outside prices. The claim concerns costs and does not imply identical executable trees.

**Why joint attainability matters.** On the branch g₆ with x₃=1, the vectors are (2,3,3) and (3,3,2). Their coordinatewise minima (2,3,2) are unattainable. Outside rows y, constant zero and NOT y have prices (1,0,1). At compulsory X entry the fictitious vector predicts three while either actual vector costs four. This is an error of combining guarantees from incompatible strategies.

## 4. Repeated visits and rounding

For an earlier X visit, a possible action is any X-only decision tree that stops at residual tasks, including immediate stopping. Summarize a stopping tree by a map from the residual descriptions for one fewer visit to maximum price spent reaching each. Combine children as before. Missing entries mean unreachable. Discard a map when another has a subset of its reached descriptions and no higher cost at those descriptions. Cost against a continuation is the minimum across maps of the maximum of price plus continuation cost. The continuation may itself start with Y queries. Induction on visits and remaining outside coordinates gives exactness. Two consecutive X visits with no intervening Y query can be combined.

The two explicit second-visit descriptions contain 149 and 132 retained maps. These counts depend on the chosen representation and pruning. They are not mathematical minima. The combined catalogue has 19 distinct last-visit descriptions. The compiled evaluator and a direct recurrence agreeing on 8,192 two-outside-bit jobs are separate implementations of the same decomposition principle.

### A finite approximation for a fixed visit limit

Round the total X price of each visit up to a multiple of Δ, keeping outside costs exact. For at most v visits the selected rounded-optimal plan has true cost at most the exact v-visit optimum plus vΔ. With integer prices and integer grid size the error is at most v(Δ−1). Each path incurs this error at most once per visit. Comparing the rounded optimum with the rounded version of an exact plan gives the claim. Rounding separately at every raw query would not give this guarantee.

For a fixed budget B one can discard over-budget actions and retain only a finite grid of per-visit prices. Start with the finitely many possible sets of labels at zero visits. At the next level each entry is absent or one of at most 1+floor(B/Δ) grid values. There are finitely many maps, hence finitely many sets of maps at every fixed depth. Build each complete visit before rounding it. With an approximation budget allow headroom for rounding, for example B plus vΔ for original costs up to B. This is a finite description theorem independent of raw input count. The sets can grow extremely quickly, and no efficient general compiler follows. The experiment used the exact last-visit menu, rounding its costs at use time. It did not measure a reduction in stored map count.

## 5. Why fixed raw lookahead can fail

Replace each of the five bits in the small example by the parity of m fresh independent unit bits. The two exact optima are 4m and 5m. Expand each query for the upper bounds. Conversely simulate a raw tree by replying zero before each parity group's final distinct read and buying the underlying bit on that last read. Unfinished groups remain freely completable. Each bought bit accounts for m raw reads, proving the lower bounds.

After any j<m X reads, every X parity group is unfinished. Its remaining price is the number of unread members, with a known offset. For either block each indicator still costs the full 4m−j. Indeed a cheaper strategy would simulate a tree on the four original bits of cost strictly below the sum of their positive residual weights. Every path would miss at least one original bit, contradicting the four-query lower bound. Likewise every identification tree must have a full-price path for each label. Otherwise the last-read simulation would identify the original labels with some label always reached in fewer than four reads, contradicting the root menu. The only undominated vector is therefore (4m−j,4m−j,4m−j).

Consequently the complete tree of last-visit descriptions through any fixed number of early X reads can be identical for the two problems despite a cost ratio of 5/4. This concerns that representation. A solver given the full tables can detect other distinctions, including the signed sums.

There is also a scheduling obstruction. If a two-visit strategy must end its first X visit before m reads on every path, simulate that visit with zero replies, remembering the queried bits. Any eventual parity assignment is still possible. Postpone those actual reads to the beginning of the last X visit. The remaining raw replies can be adjusted by the accumulated parity offsets within each group to simulate the zero prefix. If there is no return, the outcome is already independent of X. This yields a one-visit plan of no greater worst cost. Both lifted tasks therefore cost 5m under that restriction. For g₆, m early reads suffice by acquiring the x₃ parity. The required early *length* grows while the number of visits stays at two.

## 6. Experiments and limits

The main data are the inherited V43 combinations previously analyzed in V45, not a fresh sample. Each trial compares the same input table and prices. The unrestricted reference was computed in the earlier sweeps. The new last-visit evaluator matched all 82,136 recorded no-exit optima. A first X visit of at most one bit can be preceded by Y queries.

| Family | Trials | One visit optimal | One early bit then final visit optimal | Two visits optimal | Rounded plan still optimal |
|---|---:|---:|---:|---:|---:|
| Unit sweep | 11,484 | 11,430 | 11,461 | 11,484 | 11,484 |
| Weighted sweep | 67,452 | 66,976 | 67,270 | 67,452 | 65,081 |
| Stress | 3,200 | 3,191 | 3,192 | 3,200 | 3,163 |

The grid was max(1,floor(total input price/4)). In the unit sweep this is one, giving no rounding. Across the three families 2,408 chosen plans cost more than the exact two-visit optimum. The largest increase was five on stress record 1892, from 26 to 31 with grid seven. Its rounded objective was 32. All tested error bounds held. These successes cannot establish universal two-visit sufficiency. V45 already gives a larger constructed task with a strict penalty for that cap.

CPython 3.12, unit priced probes unless stated. The main sweep took 39.30 seconds with peak RSS 91,120 KiB. Shared caches were cleared every 250 tasks, and step timings are incremental. Building the two explicit menus and testing both named contexts took 0.06 seconds. Across 8,192 tasks, explicit compilation followed by lookup took about 2.27 seconds for evaluation, on-demand evaluation took 1.63 and conventional raw minimax took 3.60. Caches were cleared every 256 cases with block descriptions retained. The direct evaluator was faster than the compiled one. These are small implementation comparisons. The outside search took 5.19 seconds. The two parity scales m=1,2 took 1.28 seconds and peak RSS 52,644 KiB. The m=2 costs were eight versus ten and both one-visit costs were ten. All single-bit residual descriptions were checked. General m is established by argument. Replay and report preparation are separate.

The methods use conventional minimax and multiobjective pruning. Related work includes [optimal decision-tree dynamic programming](https://arxiv.org/abs/2305.19706) and [deterministic composition](https://cjtcs.cs.uchicago.edu/articles/2014/6/contents.html). The statements here are internal derivations with no priority claim. The partition, permitted visit grammar and existing witnesses were supplied. The smaller outside experiment was found by enumeration.

## 7. Transfer and next question

IMO 2011 Day 1 was selected before retrieval. FIRST.md contains frozen proof attempts and OLYMPIAD.md compares them with the official shortlist. All three appear complete internally. The windmill problem was familiar. No controlled comparison or independent grading was conducted.

**V47.** Can the cost of additional visits be bounded by how much the attainable continuation prices change? Compare the best v-visit strategy against unrestricted search rather than only checking rounding loss within v. Begin by looking for equal two-visit descriptions that differ at three, keeping the V45 and V46 counterexamples. The fixed-alphabet relative-slack problem remains open.
