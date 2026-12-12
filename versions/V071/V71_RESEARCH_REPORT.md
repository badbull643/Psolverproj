# Shape of a Problem · V71
## When every pair looks possible

12 December 2026 · Theory, experiments and manual transfer

**The next question can be forced by a group of situations even when no pair disagrees.** The most useful refinement was to consider what questions the solver would still have to ask along a sequence of replies that need never describe a real situation. This gave a sharp lower bound on a family of examples, a way to reject some proposed questions, and a condition under which the lower bound constructs an optimal solution.

[Try the example](V71_Conflict_Lab.html) · [Proofs](V71_THEOREMS.md) · [Experiment plan](PLAN.md) · [Follow-up](SECOND.md) · [Reproduction](README.md) · [Transfer](TRANSFER_REVIEW.md)

### 1 · What changes when several answers are right?

V70 started from the researcher's divisibility example and asked what information an expression for the missing integer had to use. V71 asks the same question when many answers would be acceptable. Imagine three possible situations.

| Situation | Acceptable choices |
|---|---|
| 1 | A or B |
| 2 | B or C |
| 3 | A or C |

Every pair shares a choice. All three together share none. A solver looking for a pair that forces a distinction would find nothing. Yet it must ask at least one question. If a test singles out the first situation, choose A when it is present and C otherwise. This gives a complete solution in one question.

The engine begins with the required outcome. It tests whether any one answer works throughout the situations it still considers possible. On failure it deletes situations whose removal leaves the conflict intact. Each surviving group of incompatible requirements forces the solver to use at least one observation that varies inside that group. With a proposed question in hand, the solver can repeat the process separately on each possible reply.

The experiments use three ways of describing acceptable answers. A selection problem gives allowed options. An assignment problem gives possible edges between two sets of equal size and requires a perfect matching. A routing problem gives allowed directed edges and requires a path. In the latter two a common answer is found by solving the problem on the intersection of allowed edges. The engine receives no preferred matching or path.

### 2 · A sequence of replies that need never be true

Suppose there are m groups of three choices. A plan must select one option in each group. Exactly one option in one group is forbidden. Each question asks whether a particular option is the forbidden one.

If someone tells us the right question, one affirmative reply identifies the entire situation. Yet an unaided solver needs **m questions in the worst case**. Imagine answering no each time. Every untouched group still has three possible prohibitions, so no single choice for it is guaranteed safe. Each question can resolve at most one untouched group along this branch. Conversely asking about A in each group suffices. If A is forbidden choose B there. Otherwise choose A.

No real situation answers no to every possible question. A full imaginary reply pattern still yields a valid lower bound because every prefix that leaves a conflict unresolved is compatible with at least one real situation. This distinction accounts for the difference between verifying an answer after the right situation has been indicated and discovering it unaided.

The engine turns the argument into a rule. For each conflicting group, collect all the questions on which some member would disagree with the proposed sequence of replies. If t such groups have disjoint question lists, at least t questions are necessary along that branch. With exactly t left, reject any next question outside their union. Recompute inside the two children. The engine uses the most common answer in each column to propose the reference sequence. This is an inexpensive heuristic, with no guarantee of the sharpest bound.

**A condition for exact construction.** If every question has one reply that already leaves a common answer, orient that reply away from the reference sequence. Find the smallest collection of questions such that agreeing with the reference on all of them leaves a common answer. Ask those questions in any order. The first disagreement supplies a valid answer immediately. Otherwise the surviving block supplies one. The lower bound proves that no adaptive strategy can improve the worst-case number. The proof note extends this to cases where the exceptional replies still need up to h further questions.

### 3 · First experiment, fixed observations

The main set comprised 97 designed cases and 1,743 scenario rows. There were 33 selection, 32 assignment and 32 routing cases. The generator included easy common answers, unique answers, overlapping choices, duplicated observations, conditional rules, empty answer sets and indistinguishable situations. Each solver received the entire table. This measures the work of synthesising a strategy from explicit data. There was no outside teacher.

On 26 cases no strategy could work. Twelve had an impossible situation, twelve had explicitly conflicting indistinguishable rows and two further failures occurred in duplicated-observation cases. Sixteen cases needed no observations. On the 71 feasible cases every exact method agreed on the minimum. The fixed schemes used 224 observations in total. Allowing a later question to depend on the earlier replies reduced that sum to 176. This helped on 41 cases, including a routing example where the fixed minimum was seven and adaptive depth was four.

| Fixed method on all 97 | Proposed sets | Full checks of proposed sets | Median build and check, ms |
|---|---:|---:|---:|
| Direct enumeration | 18,198 | 18,198 | 88.25 |
| Compute every incompatible pair first | 18,198 | 250 | 82.53 |
| Learn from whole failed blocks | 18,198 | 3,272 | 152.31 |
| Shrink failures before learning | 18,198 | 1,002 | 50.80 |
| Conventional hitting-set branching with shrunk conflicts | 13,744 | 1,009 | **48.81** |

The pair method still checks surviving proposals against all situations, so missing a triple cannot produce an invalid answer. Preparing pair requirements was expensive. It made 5,015 distinct resource feasibility calls versus 2,067 for the method that shrank failures as they arose. The latter learned 852 two-row, 49 three-row and 30 four-row conflicts. Learning from a large failed block without shrinking it was slower than plain enumeration. The best time came from combining the smaller conflicts with ordinary branching on a requirement that still needed to be met.

A shrunk conflict is minimal under deletion. A different deletion order can produce a smaller one. For general matching and routing, examples can require substantially larger conflicts. Section 2 of the proof note derives sharp worst-case limits of floor((n+1)²/4) situations for n by n perfect matching and floor(n²/4) for a directed path on n vertices. These are applications of established graph theory.

### 4 · Second experiment, constructing a tree of questions

All arms sought the same minimum worst-case depth. The primary conventional comparator was an exact dynamic program using cached subproblems, balanced test ordering and increasing depth budgets.

| Method | Distinct states with budget | Splits tried | Median ms |
|---|---:|---:|---:|
| Conventional dynamic programming | 17,296 | 27,513 | **57.68** |
| Pack pair conflicts | 13,540 | 17,945 | 84.35 |
| Use larger conflicts at the root only | 16,988 | 27,114 | 58.85 |
| Recurse using one actual scenario as reference | 15,577 | 23,081 | 89.83 |
| Recurse using column majorities | 13,455 | 18,118 | 95.00 |

**The recursive approach lost on the main set.** Although it explored fewer states, it repeatedly had to construct and shrink conflicts. It made 48,227 block requests against 18,751 for conventional search. It was slower in each of the three domains in aggregate. The table reports the median of three totals on one host. Repeated tasks are related and small differences should carry little weight.

On 20 separate cases designed around the three-prohibition construction, the result reversed. These used two through six groups, with equivalent selection, matching and routing formulations plus a selection variant with irrelevant observations. Every pair admitted a shared plan. Pair-based pruning therefore did nothing. Conventional search visited 349,492 states and took 1,122.09 ms. Applying the majority rule recursively visited 260 and took 17.42 ms. Using an actual situation as reference took 1,378.26 ms. This is a deliberately favourable family. Its three encodings verify transport of a mechanism, not three independent discoveries.

### 5 · Could a conventional shortcut explain the apparent win?

After seeing these results, we froze a separate comparison. When each question can isolate just one row and every row is isolatable, choose the answer that works in the most rows and ask about the exceptions. On the graph instances each row removed at most one edge. Charging each edge for the rows that forbid it turns the problem into ordinary minimum-cost matching or shortest path. The implementation checks these assumptions, falls back to the general construction in section 2 when possible, then to exact dynamic programming. Another baseline caches the greatest failed budget and explores the larger child first.

| Second run, median total ms | Main 97 | Isolated rows 20 | Two rows flagged 9 | Group index added 9 |
|---|---:|---:|---:|---:|
| Ordinary dynamic programming | **56.58** | 1,107.43 | 47.61 | 22.04 |
| Modified dynamic programming | 56.79 | 915.22 | 40.69 | 19.65 |
| Recursive conflict rule | 90.86 | 16.19 | **6.27** | **8.02** |
| General reduction with fallback | 61.68 | 153.12 | 33.67 | 19.75 |
| Specialist then both fallbacks | 58.11 | **9.21** | 32.85 | 19.91 |

The isolated-row specialist was fastest on the original stress cases. We also designed 18 additional cases after the primary run. In the first nine, each test singled out two situations in a group. In the second nine, extra tests revealed bits of the group index. The recursive approach was fastest on these particular variations. With five groups and the additional questions, the exact depth fell from five to four in each encoding. This illustrates why a bound must be rechecked as soon as a new operation becomes available.

The method has a clear limitation. On the 55 feasible, nonconstant main cases, the general reduction applied directly only three times. The other 52 fell back to ordinary search. These data do not justify making the recursive strategy the default, training a new scheduler, or reopening the stopped V65 comparison.

### 6 · Transfer and validation

All three IMO 2018 Day 1 problems were selected before statement retrieval. The initial model attempts were frozen before checking published solutions. The geometry argument used projections, the recurrence needed only its sign pattern, and the array argument bounded how many high entries could use the same scarce small entries. The third problem had the closest connection to simultaneous obligations. Its published solution gives stronger general restrictions. These are manual candidate proofs and have no independent grade. The solver did not read or solve the contest paper. See [initial arguments](ATTEMPTS.md) and [review](TRANSFER_REVIEW.md).

The main independent checker used explicit candidate objects and a separate optimal-depth recurrence. It checked all 1,070 primary solver records, 10,376 fixed requirements, 70,109 packing records including empty ones, and 43,705 individual conflicts within those records. For larger stress examples it checked the disjoint lower bound and returned solutions. The follow-up verified 675 records against earlier optima or a fresh recurrence. All checks are internal. See [reproduction and cost notes](README.md).

### 7 · Research decision

Keep the small conflict as a way to specify a missing input. Keep the test for when a reply settles an entire branch. Keep the conventional solvers as defaults for mixed cases. The next question is how much of this structure can be recognised without seeing the full table of possibilities. Proving that a particular question is useful can cost more than trying it. A promising next comparison measures what happens when examples themselves have to be discovered or purchased.

The original negative results, including V69 silent mistakes and V70 question-ranking losses, remain intact. Qwen is paused and the human experiment is separate. [Continue from V71](CONTINUE_FROM_V71.md)
