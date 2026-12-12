# Shape of a Problem · V68
## What should a mathematical idea leave unchanged?

12 December 2026 · Theory and experimental engine · Internal checkpoint

**The addendum changes the question.** We have been asking which distinctions an existing language cannot make. Once the solver is allowed to name something, it can also make distinctions that destroy the concept we want. In the A5 experiment, a constraint on what must stay together was sufficient to remove every misleading candidate. A smaller certificate can sometimes provide the same guarantee without computing all the classes. What the user means by “the same” still matters.

[Proofs](V68_THEOREMS.md) · [Interactive A5 experiment](V68_Explorer.html) · [Protocol](PLAN.md) · [Reproduction](README.md) · [Handover](CONTINUE_FROM_V68.md)

## 1 · Reconciling the two lines of work

The supplied [V63 addendum](Shape_of_a_Problem_V63_Addendum.zip) is an additional branch. Its proposed V64–65 work is historical. V68 preserves both the addendum and the completed V64–67 chain. The addendum's hashes checked and all seven CSVs reproduced byte for byte with NetworkX 3.4.2 and NumPy 2.3.5. Timing is machine dependent. The original script completed in 16.3 s in the first local replay.

| Evidence | What survives | Limit carried forward |
|---|---|---|
| E1 and E2 | Composing anonymous actions and counting returns reconstructed familiar concepts | Names let the solver split more than intended. The E1 sample symmetry is described in prose and is absent from the packaged script |
| E3 and E4 | Six graph pairs separated with triples, two controls remained tied | Expensive negative tests, planted vocabulary, small examples. Retain both-direction encoding and exact integers |
| E5 and E6 | Read dependencies, a symmetry and a fixed point can rule out moves | The symmetry search already decides graph isomorphism. The work proxy omits its search time. Rounded spectral results are experimental |
| V64–65 | An obstruction suggests which information to combine | Pair lifting has characteristic-dependent failures. Both registered engine losses stand |
| V66–67 | The required output controls how much information is needed. A periodic witness can specify a valid split | Algebraic structure or a proof target was supplied to the executable tests. No automatic transfer of speed or discovery |
| V68 | A composition failure supplies a cell to compare. Verified transformations supply pairs to preserve | The type of comparison, allowed constructions and preservation objective are designed |

The core V68 question was chosen from the addendum's A5 selection failure. A separate graph trial with cheap witnesses and individualisation–refinement remains open. No stopped exact-cover experiment was restarted.

## 2 · What actually happened in A5

A5 here is the group of the 60 even permutations of five points. Four earlier cells have sizes 1,15,20,24. The final cell joins two different classes of twelve. A correct refinement should separate them and leave the other classes intact.

The original named search stops at its first positive gain. Its report correctly puts the specific word YayX at enumeration position 408. Position is not a ranking by gain. We reconstructed and scored the full bank, including equivalent words. Each word counts y values that give the identity, using x for the tested object, a for the name, and capitals for inverses.

| Choice | First representative | Position | Pairs newly separated | Resulting sizes |
|---|---|---:|---:|---|
| First improvement | xa | 1 | 23 | 1,1,15,20,23 |
| Maximum gain | xyya | 109 | 238 | 1,1,5,5,5,10,15,18 |
| Earliest exact refinement | xyaY | 114 | 144 | 1,12,12,15,20 |
| Specific test in the addendum | YayX | 408 | 144 | 1,12,12,15,20 |

The failure therefore persists even if we pay to rank everything. The highest gain breaks several classes. There are 360 zero-gain tests, 232 misleading positive tests and 32 correct ones. Each correct word separates precisely 12×12 pairs. These are syntactic counts, not 32 independent discoveries.

## 3 · The construction the engine actually made

Before seeing the anchor or any words the generic code receives one anonymous binary table. It fixes one input in either position and treats the remaining slot as a function. It collects reversible functions, composes at most two, and seeks changes that preserve the operation. Neither a group label nor the conjugation formula is supplied to this code.

For a first step f and a possible second step h, transport the table forward by f and backward by h. The two tables must agree. A single conflicting cell becomes a new observation. Group the two lists of transformations by that cell's value and reject all cross pairs that disagree. Repeat on surviving blocks and check every successful map. This is the elementary move sequence **restrict, reverse, compare, group, repeat**.

On the first A5 labelling there were 119 basic maps including identity and 14,161 ordered pairs. One conflicting cell discarded 13,924 candidate pairs. The other 237 pairs yielded 60 distinct preserving transformations. Taking the connected components of their arrows yielded the five desired classes. In the one-step ablation only identity was legal, leaving 60 singleton components.

The named screen just requires constancy inside every component. It rejected all 232 misleading splits, kept the 32 correct ones, and selected xyaY by the original gain score with enumeration-order tie breaking. The independent reference classes were used in the audit only.

**What this establishes.** The engine constructed the protected pairs from primitive table operations. It also chose the conflicting cells. We supplied the preservation objective, the single-hole grammar, depth, the two-sided matching method, and the idea of using components as constraints. On groups the grammar already implies conjugation by a short theorem. The full construction therefore solves the class problem before the word search begins. The named word is a description of the result. Treating the subsequent score as independent discovery or a shortcut would be circular.

The full descriptive search still used 8,640,000 word multiplication lookups and 1.12 s for the bank, setup, scoring and screening in the recorded implementation. E2's preliminary four cells were supplied by the earlier calculation. No neural model selected a move.

## 4 · Can a smaller witness suffice?

The following studies are post hoc and use exposed data. For the original name, test constancy under just one inner symmetry at a time. The same 624 words are used for each of the 60 possible symmetries. All 60 screens together used 1,601,320 comparisons on the shared bank.

| Number of symmetries | Wrong positive tests left per screen | Winner by gain | Meaning |
|---:|---:|---|---|
| 50 | 0 | Correct | Enough to guarantee class preservation |
| 5 | 16 | Correct | The winner happens to be right in this bank |
| 5 | 232 | Wrong | No protection beyond the existing constraints |

Blindly taking the first nonidentity preserving map from a fresh search succeeded on one labelling and failed on the other. The entire distinction is obscured by reporting just 55 correct winners out of 60. A reliable system must know when it can trust a partial check.

### Exact guarantee

For a family of tests unchanged when the argument and name are relabelled together, transformations fixing the name already preserve every test. Add explicit checks that the argument alone can move under selected transformations. Together they guarantee preservation of every true class for every such test family **exactly when they generate the intended transformation group**. If the generated subgroup is too small, the proof constructs a passing test that still damages a class.

The minimum number of extra full transformation checks is the group's relative rank over the stabilizer of the name. This is a theorem about the information in those checks, with a specified group action and the same domain for object and name. A finite bank may happen to need fewer. Discovering or checking the generators is additional work. See [Theorem 1](V68_THEOREMS.md).

A directly checkable sufficient condition for group tables avoids enumerating the full partition. Follow the orbit of the anchor under one verified symmetry, then close the resulting elements under table multiplication. If this reaches the whole group, invariance under that symmetry suffices for these word counts. On both labellings and all 24 five-cycle anchors, the search found a certificate in every case. The initial partial script counted the 12 anchors in just one class. The subsequent guarantee script enumerated all 24, including the other class. For each name 50 of 60 choices met the sufficient condition.

Across the 48 searches, the generic construction used 10,144 attempted compositions, 179,706 preservation cells, and 10,800 closure reads. Its build and verification times were 56.97 and 17.31 ms. With a group-specific construction the corresponding times were 0.75 and 18.96 ms. Verification included checking every multiplication cell and rebuilding closure. These are certificate costs. They exclude evaluating the word bank and assume the mathematical group promise for the sufficiency theorem. A direct group method can also compute the class of a single name in one pass over the elements.

### Where it breaks

The orbit condition is sufficient and can be weaker than the exact group test. It certified none of the Q8 pairs although 40 of 64 pairs met the exact criterion. The nine other small groups in scope.json are exploratory comparisons using all elements as names and all conjugating elements. On the original group suite zero or one optimally selected extra generator always sufficed. We therefore constructed a counterfamily. In a group of order 2×3^r built from vectors and a sign flip, a reflection name needs exactly r extra checks. Breadth-first search confirmed the minima 1,2,3 for orders 6,18,54. The general statement follows by linear span, not from these examples.

The two-step grammar has its own limit. It is complete for single-hole legal contexts of any length on finite monoids. In the 56-table grid, two small affine tables had extra valid maps at greater depth but no additional class merges. A later exhaustive search over the 19,683 binary operations on three labelled objects found 12 where a third step actually changes the partition. The proof note gives a concrete table.

## 5 · Frozen costs and strong comparisons

The plan fixed 56 designed tables and two independent renumberings apiece, including A5 and S5 as exposed examples. This gives 112 runs per generic method, not 112 independent tests. The largest table had 120 elements. A separate verifier checks each map's construction and every table equality and rebuilds the partition. An offline enumeration confirms completeness. All methods returned the same legal maps under both labellings on every applicable table.

The first four rows below use the 108 runs excluding exposed A5 and S5. Times include construction and independent output checking. Raw table cells count accesses during matching, separately from building basic maps, comparing cached values and verification.

| Method | Table reads | Build ms | Verify ms | Total ms |
|---|---:|---:|---:|---:|
| Direct with duplicate cache | 307,226 | 41.70 | 11.31 | 53.01 |
| Direct with early exit | 2,496,320 | 102.98 | 10.30 | 113.28 |
| Full two-sided matching | 314,596 | 26.14 | 10.60 | **36.74** |
| Split on failed cells | **238,218** | 47.11 | 10.88 | 58.00 |

The guided method saved 24.3% of the full matcher’s table probes on this subset and took about 58% longer. On the 72 small isotope runs it used 4,624 probes versus 64,696 for full matching, yet direct early exit won on time. In the full grid, full matching took 517.16 ms and guided matching 1,145.34 ms, dominated by the two exposed groups. On the 28 monoid runs, the specialist with an associative identity promise took 193.83 ms, full matching 495.08 ms, and guided matching 1,112.21 ms. Checking the monoid promise from scratch separately took 244.70 ms. No times include a free isomorphism oracle.

Across all runs the guided matcher read 7,942,222 table entries, made 4,003,782 cached comparisons, allocated 8,054,596 signature bytes in aggregate and processed 741 splitting cells. Every generic arm collected 96,436 basic map entries, emitted 44,520 entries, and checked 4,026,320 output cells. All table labels fit seven bits, the cache uses a one-byte sentinel, and no growing integer coefficients are present. Aggregate entries are not peak process memory. CSV counters and measured times cover different costs, so no single fabricated unit combines them. Shared input generation took 15.29 ms, exhaustive reference enumeration 1.37 s and optional longer closure 0.86 s. File logging and manual design are excluded. Single-host timings include Python overhead and vary by implementation.

**Decision.** Keep the certificate as a capability result. No speed advantage is established. V65's stop remains in force. V68 is one separate frozen diagnostic with a different task.

## 6 · The gap that remains

One named input supports at least two valid requests. “Is this the exact object?” makes singleton isolation useful. “Does this belong to the same class?” can make that test destructive. More computation on the same table cannot choose which question the researcher meant.

For V69 expose a few examples of allowed and forbidden changes, withhold the preservation criterion, and ask the engine for the next *question* that distinguishes the surviving interpretations. If several objectives fit, return a concrete disagreement instead of silently selecting one. Compare with a conventional version-space learner and simple direct closure under the same examples. Keep proof of preservation, cost of eliciting examples and price of finding the useful expression separate. No Qwen or human experiment is needed for that first controlled test.
