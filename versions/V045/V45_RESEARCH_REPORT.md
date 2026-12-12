# V45 | What three values can conceal

Shape of a Problem · 12 December 2026

**One pause is insufficient at 5% slack, even when both intermediate summaries have just three values.** A revised construction costs 18 with two pauses and 19 with one or none. The gap persists at arbitrarily large cost. At 1% a larger member forces at least 18 pauses.

**A general guarantee goes in the other direction.** For every Boolean task with three continuation rows, one pause suffices at cost at most 5/3 of optimum. The proof gives a sharper test for individual problems. This leaves a real gap. We have neither proved a finite uniform pause cap for every fixed positive allowance nor refuted one at any fixed allowance. The lower bound increases as the allowance shrinks.

## 1. Model and relation to V44

Inputs are independent bits in two groups X and Y, with positive prices. Each exact deterministic tree pays its largest path sum. An exit counts when a run of X queries is followed by a Y query while at least two X rows remain. A row is the Boolean function of the unqueried Y inputs determined by fixing X. Equal rows are interchangeable. The block X is specified. We infer its partition by comparing rows. This is a scheduling question with no charge for computation inside the mathematical optimum. Actual search costs are reported below.

Write D for optimum, D₁ for optimum with at most one exit. Slack refers to the cost, with no wrong answers allowed. V44 proved one exit sufficed at 5% for its particular three-value family. Its other example allowed a growing alphabet. The present counterexample changes the family while retaining three values on each side.

## 2. General upper bound by two alternative strategies

Assume there are three distinct rows. Write the output as hᵢ(y), where i=g(x) is the row label. Let r be the cheapest worst-case cost of an X-only tree that eliminates at least one label on every path. It can leave different pairs on different paths. Its recurrence is zero if at most two labels remain, otherwise minimize query price plus the larger child value. We will show

    D₁ ≤ D + min(r, 2(D−r)) ≤ 5D/3.

### Binary acquisition lemma

If one side has two possible effects on the answer, it can be made available as a single purchase at the exact price of distinguishing them, while retaining all choices on the other side. To prove the harder direction, simulate any raw tree. While spending less than the binary price on that side, answer each query to keep the residual binary complexity at least the original price minus expenditure. The minimax recurrence permits such a child. Both outcomes therefore remain possible. On the query that reaches the price, buy the binary result and fix a compatible completion. If the tree terminates earlier either result is compatible. Expanding an atomic purchase gives the converse. This also works for two nonempty disjoint sets of promised inputs if the other side is independent. Compare [Montanaro's composition theorem](https://cjtcs.cs.uchicago.edu/articles/2014/6/contents.html). The project uses a direct weighted simulation.

### Strategy Q — start inside the block

Spend at most r to lose one label. On that restricted input the residual optimum is at most D, by simulating an optimal tree with fixed bits supplied free. A binary X purchase now suffices, if needed. Subsequent Y work after the purchase cannot count as an unresolved exit. The initial switch to Y may count once. This proves D₁ ≤ D+r.

There is a stronger computable lower bound L. For each pair i,j, restrict X to the union of their preimages and compute the cheapest price for distinguishing them on this promise. Offer that binary test at its price alongside ordinary Y queries, solving exactly. Take the maximum of these three optima. Then L ≤ D. After the first label loss, the attainable X inputs are a subset of one such pair, so the residual can be solved for at most L. The singleton case follows by fixing that row in any pair containing it. Consequently Q ≤ r+L, where Q denotes the best cost under compulsory X-first label reduction.

### Strategy P — start outside the block

Take an optimal unrestricted tree and simulate it using real Y replies and hypothetical X replies. For X, choose a child preserving the residual label-loss cost at least r minus simulated X expenditure. Stop immediately before an X read that would bring that expenditure to r. Up to that point every label is still possible. On a path that terminates before this crossing, all three labels give the same answer and the Y work already done suffices. A crossing is possible for some input because the rows are distinct, proving r ≤ D.

On a crossing path, let the real Y expenditure so far be a. Choose one compatible X completion for each of two different labels, using the same hypothetical prefix. Simulate the rest of the optimal tree twice on the actual Y input, with those X values supplied for free. Each simulation includes the crossing X read, so each needs at most D−r−a additional Y price. Shared answers can be reused. The total Y price is at most 2(D−r)−a. These simulations are a way of choosing Y queries. They do not assume either hypothetical label is the true one.

Two row outputs are now fixed throughout the remaining Y subcube. Only the third is undetermined, so **Y has at most two distinct columns**. Its binary purchase allows an optimal residual plan with at most one X exit. This residual costs at most D. We may stop the Y prefix even earlier if the column count reaches two. The terminal paths with no crossing cost at most D overall. Hence P ≤ D+2(D−r). Combining the strategies gives the displayed bound, maximized at r=2D/3. If a row is globally constant only one simulation is needed, giving D₁ ≤ 3D/2.

A sufficient test for one exit at 5% is r ≤ 0.05D or r ≥ 0.975D. It is also enough to exhibit a feasible one-exit plan priced at most 1.05L. These are guarantees, not characterizations. Strategy P is an existence argument using an optimal tree. The experiment computes P directly by outside-only minimax until at most two columns remain.

## 3. A fixed three-value construction that defeats one pause at 5%

Let k ≥ 1. Use positions 0 through 2k+2. X holds even positions and Y holds odd positions. Every position i has a flag bᵢ and payload zᵢ. Through position 2k it also has a unit-price selector xᵢ. The final position of each parity is selected by default if that side has no earlier hit.

As in V43 a side has label U if all its flags are one, A if its first hit has flag zero and payload one, and 0 otherwise. Accept exactly (A,U) and (U,A). These labels are mutually exclusive, attainable and distinguished by an opposite label. The omitted selectors are constants, not queried bits.

Flag prices are 2 at position zero, 3 at positions 1 through 2k, and 2 at both defaults. Total even and odd flag prices are 3k+4 and 3k+2. Put T=5k+8. Let cᵢ be 1 for a real selector and zero for a default. Set

    price(zᵢ) = T − i − cᵢ − price(bᵢ) − total opposite flag price.

All are positive integers. At the last ordinary odd position the payload costs just one. That detail matters for the proof.

**Upper tree.** Scan globally to the first hit, including the first default. At a zero flag, test the payload and opposite U. At a one flag, finish checking own U and then test opposite A from the next position. Testing A starting at j costs at most T−j minus the other side's total flag price. A hit after h same-side misses loses 2h in payload-plus-local-test allowance and pays h for those misses. Thus a zero-flag branch fits T exactly in the worst case. A one-flag branch pays the t earlier misses, cₜ, all own flags and at most T−(t+1) minus those same flag prices. This also fits T.

**Lower certificate.** After t ordinary selectors return zero, each remaining position i has an accepting event. In the multilinear polynomial over the two-element field, take its full monomial containing the local selector if present, the flag, payload, earlier remaining selectors on that side and all opposite flags. Each payload is private, so the term survives. Its weight is T−t−ceil((i−t)/2). This follows from the price definition and the floor((i−t)/2) earlier same-side selectors. Every surviving monomial requires its weight on some path by the accepting-leaf expansion. An initial query absent from that monomial adds its price to this lower bound.

For t through 2k−1, the monomial at t meets the entire residual budget. Only its variables can be queried first. The term at t+2 excludes the current flag and payload at a deficit of one. The term at t+1 excludes all opposite flags except the next one at a deficit of one. The term at t+3 excludes that next flag at a deficit of two, and the flag costs three. Therefore xₜ is forced through t=2k−2. At t=2k−1 the unit payload also survives this screen, but both remaining choices are odd-side queries. We need only force the side. At every such switch the even side is unresolved, with all three labels available. Thus every optimum has at least k live exits on some path. This last claim is about exits, not a proof of a later return on every possible continuation.

**Consequences.** An integer cost gap of one forces at least k exits whenever ε(5k+8)<1. For k=2, D=18. A separate capped minimax found costs 19,19,18 for caps 0,1,2. For k=18, D=98, so even 1% requires at least 18 exits. The latter is a proof example rather than an enumerated table.

Multiply all prices by an integer M and replace every price-c coordinate with the parity of c disjoint unit inputs on its side. Expanding a weighted read consecutively preserves its cost and does not add exits. Conversely, simulate a unit tree by answering zero until the last distinct member, then buying the weighted bit and replying with it. Unfinished groups retain both parity possibilities. Every unresolved exit in the compressed sequence must span a corresponding unresolved side switch in the original sequence, since relevance cannot reappear after it is lost. Thus the cap-specific costs scale exactly. At k=2 and M=100 this yields 4,300 unit inputs, cost 1,800, and one-exit cost 1,900. The 5% budget is 1,890. The obstruction survives even when the allowance buys 90 whole reads.

The first proposed prices gave the two default flags price one. The polynomial test left an extra early flag available, so that argument failed. Raising both to two and adding one to T restored a unique prefix. The last version removed the extra budget and allowed the last odd-side tie. All three programs are preserved. These constructions were developed after the initial sweeps.

## 4. Why eight natural costs do not suffice

A separate search found two block functions with the same eight measured costs and the same outside calculation. Index the block by four little-endian bits, and the outside by three. Label tables in increasing index order are

    g₇ = 2 2 0 1 1 0 2 1 0 1 2 1 0 0 1 0
    g₆ = 2 2 0 2 0 1 0 1 0 0 2 1 1 0 2 0
    h  = 6 0 2 2 7 5 1 7

Return bit g(x) of the three-bit integer h(y), counting from bit zero. Every read costs one. For both blocks the first-label-loss price is 3, full identification costs 4, all three individual label indicators cost 4, and all three promised pair separations cost 3.

| Block | No exit | One exit | Unrestricted | Exit only after a strict row-count decrease within the run |
|---|---:|---:|---:|---:|
| g₇ | 7 | 7 | 7 | 7 |
| g₆ | 7 | 6 | 6 | 7 |

The cheaper task requires leaving the block while the same number of rows remains possible. Two implementations agreed, one using explicit compatible input sets. Returned trees were checked on all 128 assignments per task. Both have L=6 and P=Q=7. The information missing from the eight costs concerns what different partial computations leave available. The collision search reached a 65-second limit after logging this pair. Its additional search objective was unfinished. The retained witness can be verified without rerunning discovery.

## 5. Experiments and cost accounting

We reused all 82,136 priced combinations from V43. They consist of representative combinations under symmetries, plus seeded stress controls. They are neither a fresh holdout nor independent samples. We compared the unrestricted optimum from V43, the pair lower bound L, restricted strategies P and Q, and an adaptive variant S. S may take Y observations and then choose Q or stop when the remaining column count is at most two. It has at most one exit. The richer seven-bit counterexample was found separately.

| Cases | Count | L exact | Q exact | P exact | Better of P,Q exact | S exact |
|---|---:|---:|---:|---:|---:|---:|
| Unit sweep | 11,484 | 6,418 | 11,395 | 11,128 | 11,484 | 11,484 |
| Unequal sweep | 67,452 | 32,788 | 67,023 | 64,288 | 67,452 | 67,452 |
| Stress | 3,200 | 921 | 3,186 | 3,098 | 3,198 | 3,200 |

S reached the optimum throughout the inherited set, then missed g₆. A plan priced within 5% of L independently certifies that tolerance on 40,229 inherited cases. A remaining gap to L alone does not prove failure. These comparisons do not establish a runtime advantage.

CPython 3.12.16, x86-64, single observations. Profiles and pair tests took 4.20 seconds. P and S checks took 10.12 seconds, peak RSS 64,132 KiB. The separate witness audit took 0.38 seconds. The final 19-bit construction checked all 524,288 assignments, recovered three rows and three columns from the given split, and extracted allowed moves via a full polynomial transform. Together with the smaller case it took 0.10 seconds. The independent budget search at budget 18 with one exit rejected in 59 states, and at 19 accepted in 67. The two-exit case accepted at 18 in 60 states. The input generator orders variables naturally, which can help search. The large scaled and k=18 examples were not enumerated. Tables and residual search are exponential. Timings omit report preparation, replay and the prior V43 cost of generating the inputs and baseline records.

## 6. Where to go next

At fixed 5% the general cap must be at least two if one exists. At 1% it must be at least 18. The 5/3 guarantee answers a looser question. None of the finite successes settle the original quantifiers. A next step is to retain a menu of achievable residual pair prices for partial X strategies and test whether a coarsened menu can control the number of switches. Use g₆ and g₇ as a mandatory separation test. Keep the question of automatically discovering the block separate. The mixed public transfer is scheduled for V46.
