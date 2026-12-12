# V43 | Three values can force arbitrarily many returns

Shape of a Problem · 12 December 2026

**The answer to V42's question is yes.** For every integer k ≥ 0 there is a Boolean task on independent, equally priced bits whose designated block has exactly three distinct continuation rows. Every optimal deterministic tree must interrupt that block and return to it at least k times on some input. An optimal tree exists with at most k interruptions on every input.

The construction uses only three values on the other side as well. The final output is one bit. During the forced weighted prefix, all three values on each side remain possible. An observation can be indispensable because it changes the price of future work even when it rules out no value on the branch in question.

This is an internal proof in a particular cost model. No priority claim, peer review or general improvement in mathematical problem solving is implied.

## 1. What is being minimized?

In an exact deterministic decision tree, asking a bit costs its positive price. Inputs range over the whole Boolean cube. Let D be minimum worst-path cost. Fix a block B. Two settings of B are equivalent when they give the same answer for every setting of the outside bits. Their equivalence class is the minimal sufficient summary. The rows are recomputed after each observation.

Count an interruption when an outside query follows a run of block queries while two or more block rows remain. Minimize the maximum such count over trees of cost D. The witness below forces actual returns. The theorem concerns a specified partition, not every possible regrouping of an input. The two worst-case maxima need not occur on the same path.

V41 established that if there are two rows, an optimal tree can acquire the binary row identifier in one uninterrupted purchase at its own optimal price, while keeping the option of asking outside questions first. The conclusion also follows in the unit model from [Montanaro, Theorem 2](https://arxiv.org/pdf/1302.4207#page=4), which uses binary intermediate outputs. One row needs no work. Thus three is the smallest alphabet for the phenomenon here.

## 2. How the construction works

Take N=k+2. Make 2N positions indexed from 0 to 2N−1. The even positions form B. The odd positions form the other side. At each position i put three independent bits.

| Bit | Meaning | Price |
|---|---|---:|
| xᵢ | Selector | 1 |
| bᵢ | Flag | 3 |
| zᵢ | Payload | 2N−i |

Each side has the same rule, applied in increasing order within that side.

* **U** means all flags are one.
* **A** means there is a first position with selector one, and that position has flag zero and payload one.
* **0** covers everything else.

The answer is one precisely for (A,U) or (U,A). U and A are mutually exclusive. All three values are attainable on each side and their rows are distinct, as the other side can supply either U or A. In particular the apparent three-value summary cannot be reduced to a binary one. This is true at every forced prefix below, since each side still has an available selector and all flags and payloads are free.

**Design idea.** The first selector that fires identifies the only position on its side that can supply A. A zero flag there makes its side's U impossible. A one flag there makes its side's A impossible. Each response therefore removes a different route to acceptance. The price sequence balances the two routes. Future positions also supply witnesses that make advance reading of the shared flags too expensive. V42 used a growing set of different continuations. Here a single fixed three-by-three answer table suffices for every N.

## 3. Cost upper bound

Write T=5N+4. Query selectors globally from the start until the first one, at position t. If none fires, answer zero. On a hit, ask bₜ.

* If bₜ=0, the only possible accepting route needs zₜ and all N opposite flags. Including the t missed selectors, the cost is at most t+1+3+(2N−t)+3N=T.
* If bₜ=1, check the N−1 remaining flags on its own side. Then test the opposite side for A starting at t+1. Testing A from index s costs at most 1+3+(2N−s). Indeed a hit after j same-side misses reduces the payload price by 2j while the misses cost j. If there is no hit, the scan also fits that bound. The whole path costs at most t+1+3N+4+(2N−t−1)=T. An empty suffix costs zero.

These bounds also apply when the first t zero selectors have already been observed, with remaining budget T−t.

## 4. A lower bound that forces the order

Work with the unique multilinear polynomial over the two-element field. Every accepting leaf is a product of literals in its path variables. The sum of these indicators equals the answer. Consequently any surviving monomial M requires a path paying at least its weight w(M), the sum of its variable prices. More strongly, if a proposed first bit j is absent from M, a path producing M also pays for j. The resulting lower bound is w(M)+wⱼ. This is a necessary condition, not a sufficient test for an optimal first query.

Suppose the first t selectors are zero. For each remaining position i the polynomial contains the term

    xᵢ (1+bᵢ) zᵢ · ∏(1+xⱼ) · ∏ bₗ

where j ranges over earlier remaining positions of the same parity as i, and l over all positions of opposite parity. These event indicators are disjoint. Different terms contain different payloads, so their monomials cannot cancel across positions. In each term take the monomial Mᵢ containing every displayed variable. Its weight is

    w(Mᵢ) = 1 + 3 + (2N−i) + floor((i−t)/2) + 3N
           = T − t − ceil((i−t)/2).

In particular Mₜ meets the remaining budget exactly. At t=0 this proves D=T. Let R=T−t. For t ≤ 2N−4, the following witnesses exclude every first move except xₜ.

| Proposed read | Missing from | Weight of witness | Why the budget fails |
|---|---|---:|---|
| Any variable outside Mₜ | Mₜ | R | Positive extra price |
| bₜ or zₜ | Mₜ₊₂ | R−1 | Each costs more than 1 |
| Opposite flag other than bₜ₊₁ | Mₜ₊₁ | R−1 | Extra price 3 |
| bₜ₊₁ | Mₜ₊₃ | R−2 | Extra price 3 |

The witnesses exist throughout that range. In particular zₜ costs at least four there. After the forced selector returns zero the same argument applies to the next residual. Hence on the zero-selector path every optimal tree begins with

    x[0], x[1], …, x[2N−4].

The sequence starts and ends on the even side, with 2N−3 queries and N−2 intervening odd queries. Each odd query interrupts an unresolved even calculation and is followed by a return. Even the zero answers that preserve all three possibilities are forced.

## 5. Matching the interruption bound

Follow the upper-bound algorithm only through position 2N−4. If any selector fires there, finish the hit side's remaining obligations before working on the other side. An even hit determines the even label before leaving it. An odd hit finishes on the even side or stops. No extra unresolved exit is required.

On the all-zero prefix there are three selectors left, odd, even, odd. Let p=2N−2 be the last even position. The remaining budget is 3N+7. Stay on the even side and read bₚ.

* If it is zero, determine even A with xₚ and zₚ, then test odd U if needed. This costs at most 3+1+2+3N=3N+6.
* If it is one, determine even U by the other flags, then test odd A starting at p−1. This costs at most 3N+1+3+3=3N+7.

The even side is resolved before leaving it. Thus N−2 is exactly the smallest maximum interruption count at optimal cost. The stopping point matters. Simply continuing to alternate to the very end would not prove sharpness.

## 6. Equal-price inputs

Replace every bit of price c with a fresh disjoint group of c unit bits, interpreting their parity as its value. Assign the entire group to the same side. This creates 2N²+9N unit inputs. Every original side assignment is still attainable, and the rows remain exactly three. Expanding each weighted query consecutively gives the upper bound with the same interruption limit.

Conversely, simulate a unit tree on the weighted inputs. Give zero on every group read before its last distinct member. On the last member buy the weighted bit and return its value. Cache replies. Any unfinished group can realize either parity. The simulated tree is correct and its cost on each path is no larger than the corresponding unit cost. So a unit optimum induces a weighted optimum. The forced alternating selectors, which are singleton groups, appear as a subsequence on the simulated zero path.

For clarity about interruptions, consider the original unit tree just before each forced odd selector. All the partially read groups with no purchase still admit either parity. The residual weighted task has distinct even rows, hence so does this unit residual. Distinct rows cannot reappear after dropping to one by restriction. The last even-to-odd switch since the preceding forced even selector must therefore have been an unresolved exit. The next forced even selector is a return. The intervals are disjoint, so there are at least N−2 such exits. This addresses possible interleaving *inside* the parity groups.

## 7. A concrete instance

With N=4 the weighted instance has 24 input bits and optimum 24. The first five forced queries on the zero path are selector positions 0 through 4. The even-side calculation must be left twice and returned to twice. Each side still admits 0, U and A after these five replies. The equal-price expansion uses 68 bits and has the same optimum and minimum interruption count. The expansion is established by proof. We did not enumerate its 2⁶⁸ inputs.

| N | Weighted bits | Unit expansion bits | Optimal cost | Minimum worst-case pauses |
|---:|---:|---:|---:|---:|
| 2 | 12 | 26 | 14 | 0 |
| 3 | 18 | 45 | 19 | 1 |
| 4 | 24 | 68 | 24 | 2 |
| 5 | 30 | 95 | 29 | 3 |

## 8. Experiments, controls and limits

The initial finite sweep tried to refute a one-pause bound. Enumerate partitions of the eight block assignments into three classes, then assign three distinct four-entry Boolean rows to them. Normalize class names and use input flips, output complementation, and within-side permutations only for equal prices. The separate canonicalizations cover every instance because the row list ranges over ordered triples after relabeling. Counts are representative combinations and can contain equivalent instances. The unequal run fixes prices (1,2,3,4,5) with the block first.

| Search | Cases | Needed a pause | Needed two |
|---|---:|---:|---:|
| 3+2 bits, unit | 11,484 | 54 | 0 |
| 3+2 bits, fixed unequal prices | 67,452 | 476 | 0 |
| Seeded six- and seven-bit stress | 3,200 | 9 | 0 |

Stress used seed 430011 and a mix of random maps, first-hit lists and recursively extended tables. All 82,136 cases agreed between exhaustive raw minimax and V41's pruned raw solver. V42's constrained solver tested the interruption cap and strict row decrease. None of the 539 positive records required an exit without a strict decrease. The separate compatible-assignment checker reoptimized and traced all positive records. These searches missed the mechanism in the proof. They are useful negative results.

The later designed family was documented separately before evaluation. For N=1 through 4 a table generator and a distinct query program agreed on all inputs. The checker recovered three distinct rows in each direction by direct equality given the partition. A full Boolean polynomial transform using the table, prices and candidate budget derived the forced first moves without receiving an order. It did not search for the block or invent the construction. At N=4 all 16,777,216 assignments passed. The 129-leaf initial program was a cost upper bound. The separate refined program checked both cost and live exits at N=2,3,4. Conventional minimax on N=1,2 matched costs 9 and 14. Larger members used the lower-bound certificate and the explicit upper tree. No comparison against a state-of-the-art implementation is claimed.

### Computational accounting

CPython 3.12.16, NumPy 2.3.5, x86-64. Single recorded runs. The two small sweeps together took 60.26 seconds, stress 14.24 and independent checking 3.70. Across the three searches the raw exhaustive calls used about 64.55 seconds, optimized raw 4.79 and additional constrained analysis 2.76 using the raw cache. Those figures exclude the remaining generation, serialization and loop overhead already counted in sweep times. Optimized raw remains the faster conventional method for computing the unconstrained optimum.

At N=4 generation took 0.080 seconds, row comparison 0.142, first program verification 0.475 and polynomial search 0.444. The refined verification across N=2–4 including regeneration took 0.80 seconds and peaked at 311,404 KiB RSS. The explicit table and coefficient transform scale exponentially. The coefficient arrays use bits modulo two and the tested weights fit unsigned bytes. The proof uses unrestricted integer weights. Replay and writing are separate. Files include timings, retained negative results, monomial witnesses and exact programs. These are internal checks, not independent peer review.

## 9. Interpretation and next question

Three possible values bound the information in a completed answer. They do not bound the number of times an optimal solver must return to the process of obtaining it. Here every forced zero reply preserves those three values yet reduces the remaining optimal cost by exactly one. This is a concrete reason to represent an unfinished calculation by its future costs as well as its possible outputs.

**V44 should ask how much these interruptions are worth.** A unique optimal order can be fragile. Determine the cost with zero, one and intermediate pause budgets, and ask whether permitting a small relative cost increase still forces many returns. Compare explicit conventional schedules with lower bounds. Keep separate the problem of automatically discovering a useful partition from the problem of solving once it is given.
