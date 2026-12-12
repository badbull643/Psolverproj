# V42 | When a calculation must be left unfinished

Shape of a Problem · 12 December 2026

**An optimal solution can be forced to pause and resume the same calculation arbitrarily many times.** This holds even with equal prices and independent bits. A second result explains why counting possible answers is insufficient. A partial calculation can leave all answers possible while changing which observation ought to come next.

These are internal results for exact deterministic query trees. They do not show that general mathematical creativity follows a query tree. The study separates when to interrupt a specified group of inputs from the harder question of which groups deserve conceptual status.

## 1. What an interruption means

A total Boolean task f has independent input coordinates with positive prices. Ask one coordinate at a time, pay its price, and minimize the maximum price along a path. A block B defines a candidate mathematical object. Its value is the row of answers obtained by varying the outside inputs while keeping the block assignment fixed. Two block assignments with the same row have the same effect on every continuation.

After any observations, recompute the rows on the remaining product. An interruption occurs when a run of one or more block queries is followed by an outside query while at least two rows remain. This counts a switch even if the outside answer makes returning unnecessary. An actual return means later reading another block coordinate. The lower-bound construction below forces actual returns. In V41's mask 2022, some paths return and some do not. With block bits 0 and 1 the cost drops from 4 to 3 at unit prices, or 10 to 8 at prices (1,2,3,4).

A block with one remaining row is irrelevant. V41 proved that a block with two rows can be offered at its exact acquisition price while retaining all outside options. Hence it never needs a forced pause if optimization begins in that state. A block that started with more rows may reach two while already active. The value of the outside option then matters.

## 2. A counterexample to counting possibilities

Index the input by a+2b+4c+8d. Truth mask 606 gives the following function, with block (a,c,d) and outside bit b.

| Condition | Output |
|---|---|
| c=1 | (NOT a) AND (NOT d) |
| c=0, b=0 | a |
| c=0, b=1 | NOT d |

The optimal worst cost is three unit reads. Read c first. In the zero branch pause to ask b, then return for precisely the one bit needed. In the other branch finish with a and d.

**Why must we pause?** Starting with a, b or d gives a zero branch with respectively three, three or five ones on the remaining eight assignments. A depth-two tree on three bits has an even number of ones because every accepting leaf contains an even number of assignments. These starts therefore cost at least four. Once c=0, asking a first leaves a branch depending on both b and d. Asking d first similarly leaves b and a. Only b can come next within budget.

Before asking c the row set over b contains all four binary pairs. After c=0 it still contains all four pairs, since a and NOT d are independent. The first read changed how the values can be obtained without excluding a single value on this branch. A rule allowing interruption only after the number of possible rows falls pays four. With positional prices it pays ten versus nine.

This example also cautions against interpreting the block as compression. Its initial four rows encode two answer bits. What matters at c=0 is that the next question selects which component to compute.

## 3. Arbitrarily many forced returns

**Claim.** For every k ≥ 1 there is a task with a block of k+1 bits such that every optimal tree has a path interrupting and returning to the block k times. This attains the universal bound of |B|−1. The unit-price version needs only (k+1)(2k+1) inputs.

Give x₀ through x₂ₖ price one. For 0 ≤ i < 2k add independent zᵢ of price 2k−i. Let F₂ₖ = x₂ₖ and define Fᵢ to equal zᵢ if xᵢ=1 and Fᵢ₊₁ otherwise. The block consists precisely of the even-indexed x variables. Asking the successive selectors until the first one, then reading its payload, achieves 2k+1.

For a matching lower bound, represent a Boolean function by its unique real multilinear polynomial. Each leaf indicator is a product of literals on its path. A monomial's total variable price cannot exceed the cost of the tree. Moreover, any first bit in a tree attaining maximum monomial weight must lie in every maximum-weight monomial. Otherwise the path producing such a term additionally paid for that bit.

In Fᵢ = Fᵢ₊₁ + xᵢ zᵢ − xᵢ Fᵢ₊₁, induction gives maximum weight 2k−i+1. The top terms are xᵢ zᵢ and xᵢ times each top term of the tail. They cannot cancel because the payload is fresh. Their common variable is exactly xᵢ. The first query is forced. Its zero branch has exactly the optimal remaining budget for the tail, so the argument repeats. The all-zero selector path must alternate inside and outside until x₂ₖ. This gives k actual returns. Each counted exit needs a distinct preceding block query and at least one unread relevant block bit. Thus no path needs more than |B|−1 exits.

Replace each zᵢ by parity on 2k−i fresh outside bits of unit cost. Its multilinear polynomial has a nonzero full product term, obtained by expanding (1−∏(1−2x))/2. The same top-term intersection argument applies, and the input count is 2k+1 plus the sum of 1 through 2k. This proves the unit-price assertion. The family is a designed lower bound, separate from the benchmark. It does not keep the number of row labels fixed.

The weighted five-bit case has costs 4 and 3 under caps zero and one. The nine-bit case costs 6, 6 and 5 under caps zero, one and two. Allowing the first interruption alone can have zero visible benefit even when allowing two is essential.

## 4. Deriving and checking a schedule

For each residual table retain the unqueried relevant coordinates, an active-block flag and a remaining exit budget. The value is zero for constants. Minimize the query price plus the larger of the two child values over legal coordinates. A block read activates the flag. An outside read clears it and consumes one unit if active and the block is still relevant. If no block variable matters, clear the flag for free. Under the alternative policy store the row count at the start of a run and allow an unresolved exit only after a strict decrease. These recurrences are exact by induction on unread bits. Irrelevant variables can be removed because they have no effect on a continuation and cannot change the row count. A gratuitous exit cannot improve an upper cap or evade the strict decrease test.

The complete raw recurrence supplies a lower bound at each residual. Stop once a legal move attains it. When that cost equals the price of all remaining relevant coordinates, reading the block first and then the rest attains it for every policy. A second conventional solver uses V41's degree shortcut and incumbent pruning. Both raw costs agreed on every priced task. The solver tries each specified small block, without a supplied winning block. It uses the entire truth table and the inside/outside grammar. No claim of unrestricted invention follows.

### Frozen sweep with corrected reconstruction

| Task family | Priced block tests | No-pause penalty | Strict-decrease penalty |
|---|---:|---:|---:|
| Four bits, unit | 327,680 | 6,048 | 2,304 |
| Four bits, positional | 327,680 | 6,144 | 2,304 |
| 256 cellular rules, unit | 8,960 | 116 | 0 |
| 256 cellular rules, positional | 8,960 | 176 | 0 |
| 64 random controls, both | 4,480 | 0 | 0 |

The 677,760 tests are overlapping block choices, not independent trials. Four-bit tables are exhaustive up to complement, with six pairs and four triples each. For each pricing 1,632 four-bit functions and 16 cellular rules had some block with a penalty. All 12,484 positive comparisons admitted an optimal schedule with one interruption. For four bits that upper limit follows from block size or the single outside coordinate. In the seven-bit cases two were allowed. The zero random result is consistent with the full relevant cost already required on those controls. The seven-bit tables are inherited V41 data. No fresh holdout claim.

### Can a short calculation warn us to pause?

An exploratory check was performed only on the positive cases. Given the unconstrained target price, suppose we forbid interruptions. Reject a residual if its maximum polynomial weight exceeds the remaining budget. Otherwise test legal next queries. Reject a proposed query if at least one reply leads to rejection. Reject a state only when every legal move fails. This gives a sound limited-depth impossibility certificate by induction. A failure to reject is inconclusive.

Looking ahead two queries with this test certified all 12,192 four-bit penalties. Among 292 seven-bit penalties three queries certified 96 and left 196 unresolved. This is a retrospective check with a supplied target. It neither locates every interruption cheaply nor establishes a speed advantage. In the constructed family the top-weight intersection gives a direct rule without solving all residual schedules.

## 5. Reliability and costs

CPython 3.12.16 on x86-64, single-run elapsed seconds. Four-bit and seven-bit jobs ran concurrently in isolated output files. Corrected sweeps took 21.12 and 5.31 seconds. Four-bit raw exhaustive search took 13.29 seconds, optimized raw 1.33, and the additional constrained analysis about 5.40. Across the cellular rules the two raw methods took 2.48 and 0.16 seconds with about 0.37 additional for block analysis. The latter depends on the exhaustive raw cache. V41 optimized raw is the stronger comparator. Independent checking took 36.16 seconds, the retrospective certificate test 0.82 and the two constructed tests 0.05. Logged corrected sweep and independent checker peak RSS reached 15,188 KiB per process. Timings exclude report preparation, failed runs and separate replay. Truth tables and the unrestricted residual search are exponential. A basic read-once partial-assignment representation has up to 3^n states before flags and budgets.

The independent checker caught an original reconstruction bug. Rule 14's weighted no-pause record for block (0,4,5) reported 14 yet its saved tree cost 16. An irrelevant-block shortcut returned optimal cost with a read-all suffix. Removing it and resetting the active flag fixed reconstruction. Tree records changed in 94 seven-bit comparisons. No reported cost changed. A separate overlapping file write during retries was discarded and both sweeps regenerated in a clean directory. The independent checker uses compatible assignment sets, recomputes row labels, optimizes each policy anew and traces every saved positive-case plan. Original files are included for audit only. Checksums check integrity, not proofs.

## 6. Transfer and next question

The scheduled public transfer used IMO 2012 Day 1. FIRST.md preserves attempts before solution consultation and OLYMPIAD.md compares all three to official methods. The liar game provided the nearest connection. A suffix length records a candidate's unfinished exposure to elimination. Geometry and the inequality used ordinary techniques. No matched improvement claim.

[Work on depth-first AND–OR evaluation](https://www.aaaipress.org/Library/AAAI/2002/aaai02-109.php) provides a related comparison with completing a subtree before switching. V42 uses deterministic worst-case costs for an arbitrary coordinate block. [Montanaro's composition theorem](https://arxiv.org/abs/1302.4207) gives context for V41's binary case. The counting obstruction and forced-return construction are internal derivations. Priority has not been established.

**V43 question.** Can the number of forced interruptions grow when the object has only three distinct values? V41 gives zero required for two and at least one possible for three. V42 grows the number of values with the construction. A bound depending on values alone, or a fixed-three-value counterexample, would distinguish genuinely small intermediate objects from large tables of future answers.
