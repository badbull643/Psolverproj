# V44 | How much is an interruption worth?

Shape of a Problem · 12 December 2026

**V43's repeated returns are fragile under relative cost slack.** On that family the minimum number of pauses grows without bound at the exact optimum. At 1% extra cost it eventually equals nine. At 5% it is at most one for every size. We can calculate the entire tradeoff.

**Another family behaves differently.** In a binary tree where the input directs a walk to an answer bit, every extra read saves at most one pause. Even with 5% slack the required number grows without bound. Here the intermediate alphabet grows. Whether some family with only three continuation values can force unbounded returns at fixed positive relative slack remains open.

All answers below are exact. Slack applies to worst-case acquisition cost. There is no allowance for wrong answers. These are internal derivations for deterministic decision trees, without a claim of research priority.

## 1. The V43 problem and the answer

There are 2N positions, N ≥ 2, numbered from zero. Even positions form the block. Odd positions form the outside. Each position i contains a selector xᵢ, a flag bᵢ and a payload zᵢ costing 1, 3 and 2N−i respectively. All assignments are possible.

On either side the value U means all its flags are one. A means its first selected position has flag zero and payload one. Otherwise the value is 0. Accept exactly (A,U) or (U,A). Both sides have exactly three continuation rows. A row records the output for every assignment on the other side. An exit counts when a run of even reads is followed by an odd read while at least two even rows remain. We minimize worst-case cost under a pathwise cap on those exits.

Write T=5N+4 for the unrestricted optimum. For integer slack s ≥ 0 and exit cap k ≥ 0, the exact feasibility condition is

**N ≤ (2k+3)s + k + 2.**

Equivalently the minimum extra cost for cap k and the minimum exits for slack s are

    S(N,k) = max(0, ceil((N−k−2)/(2k+3)))
    K(N,s) = max(0, ceil((N−3s−2)/(2s+1))).

They apply both to weighted queries and to V43's equal-price parity expansion. At zero slack this recovers N−2. At zero exits the premium is ceil((N−2)/3), approaching 1/15 of T. For fixed k the asymptotic relative premium is 1/(10k+15). Any fixed additive allowance still leaves a linearly growing exit requirement.

| N | T | Exact exits | At 1% | At 5% | Extra cost for zero exits |
|---:|---:|---:|---:|---:|---:|
| 4 | 24 | 2 | 2 | 0 | 1 |
| 19 | 99 | 17 | 17 | 1 | 6 |
| 20 | 104 | 18 | 5 | 1 | 6 |
| 39 | 199 | 37 | 12 | 1 | 13 |
| 100 | 504 | 98 | 8 | 1 | 33 |
| 159 | 799 | 157 | 10 | 1 | 53 |
| 201 | 1,009 | 199 | 9 | 1 | 67 |
| 1,000 | 5,004 | 998 | 9 | 1 | 333 |

For 1%, s=floor(N/20). Writing N=20a+r gives numerator 17a+r−2 over denominator 2a+1 in K. The maximum over all sizes is 17, attained at N=19. Nine is an upper bound from N=160 and the exact value from N=201. The initial conjecture that nine sufficed universally failed because a fractional read cannot be purchased. At 5% write N=4a+r. The ratio is (a+r−2)/(2a+1), at most one and positive for N ≥ 9. These figures come from the formulas, with a separate arithmetic check through 10,000.

## 2. Why the lower bound works

Follow a single transcript. All queried selectors return zero, all flags and payloads return one. Ignore repeats. Call a position available when neither its selector nor its flag has been read. Until one side has no available position the answer remains undecided. Both sides can still realize U and A, so every even-to-odd switch counts. Payment for speculative reads before a position becomes useful must be included.

Let e and o count queried even and odd selectors. Let a and b count queried even and odd flags. Put d=e−o. At every prefix where both sides are available we claim

    −d + 2a ≤ s,            d − 1 + 2b ≤ s.             (1)

For the first inequality take the earliest available even position 2j. Then j ≤ e+a. In the residual polynomial over the two-element field, consider the accepting event in which this position supplies A. Its full monomial contains the selector, flag, payload if unread, all earlier unread even selectors, and all unread odd flags. It survives because each same-side event contains its own flag in its full term and no other same-side event uses that flag. Opposite events use no even selector. This also covers payloads already fixed to one. At least j−e earlier selectors are unread.

Each accepting path contributes a product of literals, so some continuation pays at least the weight of this monomial. Adding the prefix costs, previously paid payloads cover any missing payload price. We obtain at least

    e+o+3a+3b + 1+3+(2N−2j)+(j−e)+3(N−b)
    = T + o+3a−j ≥ T − d + 2a.

The odd calculation loses one from its payload price, giving the other inequality. At the root this argument also proves cost at least T.

By (1), −s ≤ d ≤ s+1. Thus each even run can advance e by at most 2s+1 while availability lasts. The initial odd run advances o by at most s. Each later odd run advances it by at most 2s+1 and costs an exit. The argument includes runs with flags and payloads.

Examine the instant before the first side loses availability. If the next read starts an odd run, count that switch too. If even is about to finish, o ≤ s+k(2s+1), and

    N−1 ≤ e+a ≤ o+d+floor((s+d)/2) ≤ o+2s+1.

If odd is about to finish, at most k even runs have preceded that odd read, so e ≤ k(2s+1). Likewise o+b ≤ e+2s and N−1 ≤ o+b. Both cases give the claimed necessary condition. This proof allows arbitrary ordering of individual inputs, including early guesses at flags or payloads.

## 3. A schedule attaining the bound

It suffices to construct a plan for the least slack required by a cap. Set s=S(N,k) and q=K(N,s) ≤ k. Along selector misses, scan each side's selectors in its own increasing order. Start by taking s odd selectors, then take even selectors until d=s+1 or the even list ends. Repeat the following pair of runs q times, first odd until d=−s, then even until d=s+1 or the list ends. Equivalently, there are q+1 odd-even pairs of runs, the initial odd run possibly empty.

On the all-miss path the final o is s+q(2s+1), which is below N by minimality of q when q>0, and by the choice of s when q=0. No earlier even run exhausts its list since its end is no later than the next odd target. The last even run leaves at most s+1 even positions unscanned by the feasibility inequality.

**A selector hits.** Read its flag. If zero, test its payload and the opposite U. If one, complete its own U test, then check the opposite A starting from that side's next unscanned selector. A scan for A beginning at index i costs at most 4+2N−i because each subsequent miss costs one and reduces the next payload price by two. With e,o measured just before the hit, the two flag branches cost at most T−d and T+d for an even hit. For an odd hit they cost at most T+d−1 and T+1−d. The corresponding pre-read ranges are [−s,s] for even and [1−s,s+1] for odd. Hence the budget holds. An even hit resolves its side before leaving. An odd hit may return to even but never needs another exit.

**Finish the last even run.** If all planned selector reads missed, stay on the even side. Read the remaining unscanned positions' flags in order until a zero or exhaustion. If all are one, complete even U using previously skipped flags and test odd A if necessary. Cost is at most T+d−1.

If the first zero follows j one-flags, check the j preceding unscanned selectors. Any hit there precludes even A. Otherwise test the zero-flag position's selector. A hit requires its payload. A miss starts a direct A scan at the next position. Once even A is settled, test odd U only if needed. Here d=s+1 and j≤s. A hit at that zero-flag position costs at most T−d+2j including odd U. If a later position exists, then j≤s−1 and a miss costs at most T−d+2j+2 by the A-scan bound. With no later position a miss ends immediately. All cases fit T+s, with no further unresolved exit. This proves sufficiency.

**Equal prices.** Replace each price-c input by the parity of c independent unit inputs on the same side. Consecutive expansion preserves the upper bound. Conversely simulate a unit tree, answering zero until the last member of a group and purchasing its weighted bit then. Each unfinished parity is still free. At every live exit in the weighted simulation the corresponding subsequence of unit queries must have crossed sides while the block was still relevant. Once a block becomes irrelevant it stays irrelevant under restriction. Disjoint successive crossings give distinct exits. Thus compression cannot increase the exit count or cost. The full curve transfers.

## 4. A different family where relative slack still forces many returns

This follow-up tests whether the V43 conclusion extends to arbitrary Boolean tasks. Use a complete binary tree with D=2m+1 levels including the leaves. Each internal node has its own independent unit bit choosing a child. Each leaf has an independent answer bit. Output the addressed leaf's bit. The block owns levels 0,2,…,2m. Ordinary traversal uses D reads and m exits.

**Claim.** At cost at most D+s every tree needs at least m−s live exits on some path. For 0 ≤ s ≤ floor(m/2) this is exact. In particular, for m=100 the optimum is 201 and a 5% allowance buys ten extra reads, reducing 100 exits to 90. This is a formula example. The tree has exponentially many inputs in its height.

**Proof of necessity.** Prune queries that are irrelevant at their node by fixing a reply. Removing them cannot add live exits. In the pruned tree every switch away from the block followed by another block query is live. Give the following online replies. At an internal node choose an untouched child subtree if exactly one child subtree has been touched. Otherwise choose either child. On leaf queries make siblings opposite if both are read. Complete unseen bits arbitrarily after termination and consider the actual root-to-leaf path. Its addressed leaf must have been read since changing it alone changes the answer.

Call a path node good when queried before any of its descendants. The leaf is good. Each queried non-good node has an off-path sibling subtree of the chosen child containing at least one paid query. Indeed a descendant was already queried, and the chosen child was untouched if exactly one child subtree had been touched. Each unqueried path node has an off-path child subtree whose value must have been fixed by the transcript, since switching the unread node is possible with the same transcript. If the children are leaves this is impossible by the opposite sibling replies and independence of unread leaves. Otherwise fixing that subtree needs at least two queries, because no one bit determines an internal subtree's result. All charged off-path subtrees are disjoint.

With u unread path nodes and v queried non-good nodes, the cost is at least D−u+2u+v=D+u+v. Thus D is optimal and at most s nodes are non-good. Good nodes occur in increasing depth order in the transcript. Deleting one node from the alternating level sequence can destroy at most one gap of odd-level queries between successive even runs. At least m−s such gaps survive in the good subsequence. Each requires a live exit, proving the bound.

**Achievability in the stated range.** On the first s disjoint four-edge sections of the addressed path, visit the level 4j node, then read both children of the next odd node before reading that odd node. Its reply selects the already known child bit. Read the next odd node, then continue at level 4j+4. Across that section the side order changes from even, odd, even, odd, even to even, even, even, odd, odd, even. Each section costs one extra read and saves one exit. Adjacent sections share the endpoint only once. Finish by ordinary traversal.

The block alphabet grows here. Fix all even selectors to choose left. Varying the 2^m leaf bits reachable by odd choices gives at least 2^(2^m) different continuation rows. Thus the contrast does not resolve the fixed-three-value question. This is a scheduling result with a prescribed partition, not a lower bound for unrestricted computation.

## 5. Evidence, conventional methods and costs

The initial V43 formula was recorded before running the tests. The branching-tree comparison was a follow-up. CPython 3.12 and NumPy, single-run wall times on the current host.

* Full input arrays for N=2,3,4 were checked under every cap from zero to N−2, including whether each switch was live. Six runs took 1.67 seconds together and peak RSS was 311,160 KiB. The N=4 curve is 25,25,24. Cap one ties zero.
* The inherited exhaustive minimax completed N=2. The N=3 attempt was stopped after several minutes, with no result used. A separate generic budget search using the polynomial degree lower bound, ascending input index and memoization recovered all six optima through N=4. For N=4, cap one, budget 24 it rejected after 75 states, and at 25 it accepted after 70. Peak RSS was 419,584 KiB. Generation and search across the budget trials took 12.22 seconds. Input indexing follows the generator, which can favor this order. It requires the exponential table.
* A symbolic checker computed feasible side labels on each program path, independently of the generator. It checked 383,860 leaves over 138 distinct schedule points through N=30. A separate state search tested the lower-bound relaxation through N=15, with a reduced check through 30. Total time 22.23 seconds, peak RSS 30,948 KiB. These tests check the formulas and programs within finite ranges. The proof supplies generality.
* The branching comparison checked 632,808 program transcripts over 19 settings through m=7, taking 2.80 seconds with the small conventional check. At m=1 raw minimax gave four reads with no exits and three with one. Larger matching lower bounds here are proved analytically. No claim of a computational speed advantage.

The generic budget search uses the same standard multilinear lower bound as earlier volumes. The two adversaries and the matching schedules are internal arguments. Related [graph path search](https://www.researchgate.net/publication/233399115_Search_for_the_end_of_a_path_in_the_d-dimensional_grid_and_in_other_graphs) uses different access and targets. [Parallel round tradeoffs](https://www.theoryofcomputing.org/articles/v006a006/) also differ from the present side-switch constraint. This limited comparison does not establish originality.

**V45 question.** For any task with exactly three continuation rows on a specified block, does every fixed positive relative allowance admit a cap on exits independent of input size? V44 proves such a bound for one family and shows why dropping the alphabet condition changes the problem. A possible route is to compare costs of the three binary distinctions available to an outside continuation, rather than tracking only the set of remaining labels.
