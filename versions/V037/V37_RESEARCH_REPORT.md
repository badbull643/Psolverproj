# The Shape of a Problem · V37
## What can we safely forget when looking for an answer?

12 December 2026 · Internal mathematical and computational checkpoint

**Finding.** A parity argument can guarantee that one part of a problem contains an answer. Restricting the search to that part can still make the solution more expensive. Six hidden bits suffice to exhibit this failure. We derive an exact alternative for relations on an affine image. It constructs the next measurement by asking which input coordinates must be read before the set of possible outcomes shrinks.

The first rule that fails and its replacement are different kinds of decomposition. Splitting the **list of answers** can lose useful options. Splitting the **set of possible states** allows a different choice of answer on each branch. The construction below makes the distinction operational.

## 1. A six-bit counterexample

Find any false equation in this list. Letters denote bits and addition is XOR.

| Index | Required equality |
|---|---|
| 0 | c+d+e+f = 1 |
| 1 | a+b+d+e = 0 |
| 2 | b+c+f = 0 |
| 3 | b+e = 0 |
| 4 | d+e = 0 |
| 5 | c+d = 0 |
| 6 | a+b+c = 0 |

The seven left sides sum to zero and the right sides sum to one. There is an odd number of violations. The six coefficient columns are independent. Indeed setting all left sides to zero forces b=e=d=c, then a=f=0 from rows 6 and 2, and finally c=0 from row 0. Hence every odd pattern of violations is possible.

### Four readings suffice

1. Read d.
2. If d=1, read a and b. If a+b=1, read e and return 1 for e=1 or 4 for e=0. If a+b=0, read c and return 6 for c=1 or 5 for c=0.
3. If d=0, read f. If f=0, read c. Return 5 when c=1. Otherwise read e and return 4 for e=1 or 0 for e=0.
4. In the remaining case d=0 and f=1, read b. If b=0, read c and return 5 for c=1 or 2 for c=0. If b=1, read e and return 4 for e=1 or 3 for e=0.

The plan was checked on all 64 inputs. Four readings are necessary because either row 0 or row 1 can be the sole violation. A leaf certifying one of them must know all four of its bits. This is the V36 witness argument.

### Why discarding the even side needs five

Consider a generous version of the graph strategy. Choose **any** nontrivial partition of the equations, read all coordinates in the XOR of one part and retain their individual values. Exactly one part has an odd violation count. Commit to returning a false equation in that part. Allow completely unrestricted coordinate search from then on.

Any four-reading strategy has to start with coordinates shared by rows 0 and 1, since each can be the sole violation. This restricts the entire first batch to d and e. There is one partition up to complement for each nonzero XOR support, because the only dependency is the total sum. Only three cases remain.

* **Read d.** When d=0 the odd part is {0,2,3}. Its conditions become c+f+e=1, c+f+b=0 and b+e=0. Finding a violation inside it requires four more reads in the worst case.
* **Read e.** When e=1 the odd part is {1,5,6}. The conditions become a+b+d=1, c+d=0 and a+b+c=0. This is the same three-equation problem after renaming.
* **Read d and e.** The partition isolates row 4. When both are zero, row 0 can still be the sole violation (all bits zero). With two readings left the next must be c or f by that sole-0 case. If c comes first use c=0, which still permits sole-0, so f must be queried. Answer f=1. No violation is forced. If f comes first use f=1. Reading c can settle rows 0 and 5, but c=0 satisfies both. Reading b can settle row 3, but b=0 satisfies it. Reading a settles no new row.

For the three-equation claim, write the first two equations as u+v+p=1 and u+v+q=0, and the last as p+q=0. Each of the first two can be the sole violation within this list. With only three readings, the first must be u or v. After either value, each can still be sole, forcing the other common coordinate next. The last reading can reveal only one of p,q. The adversary makes its associated equation hold, and the other two still have an unobserved bit. Four are necessary.

Five suffice by reading d first, reading all four relevant remaining bits on the d=0 side and using the four-reading plan's d=1 branch on the other side. Thus the exact gap is **4 versus 5**. The role of the extra options is visible when d=0. Although {0,2,3} contains an odd number of violations, the cheaper plan sometimes returns 4 or 5.

## 2. An exact rule for a wider class of search problems

### Model and state

Let x range over all binary vectors. The observable mathematical state is

    y = b + Σ aᵢ xᵢ,

with known column vectors aᵢ. A nonempty set R(y) specifies acceptable answers. This may be a single function value, a choice of any violated equation, a simultaneous tuple of such choices, or a different relation. One coordinate reading reveals xᵢ at nonnegative cost wᵢ. Minimise deterministic worst-case total cost, without a limit on rounds. We can cache a bit after reading it. A parity query charged the sum of the prices of all its coefficients can be simulated by separate readings, so the unrestricted-depth optimum is unchanged. Query depth, local arithmetic and storage are distinct costs.

Write J for the unread indices, U for the span of their columns and z for the current offset b plus contributions of the bits already read. Possible states form the affine set z+U. The current cost is zero if a single answer works everywhere on it. The computation retains J as well as the offset modulo U. Two unread lists may span the same U while having very different prices.

**Translation lemma.** With J fixed, z and z+v for v in U have the same optimal cost. Choose unread bits whose column sum is v. Flipping just those bits in the replies simulates the other offset and gives the same final y. This bijection preserves reading costs. It does not license ignoring the flips when executing a stored plan.

### Constructing the next measurement

Select a minimal nonempty set H of unread columns whose removal decreases rank. Such a set is a cocircuit of the represented matroid [1]. The remaining span U' has codimension one in U. A linear functional f on U vanishes on U' and is one on every removed column. Conversely the inclusion-minimal nonempty supports of functionals on the columns are exactly these sets. To see this, deleting a minimal set loses only one dimension since restoring any single removed column restores the full span. The annihilator of that hyperplane gives the functional. If a functional support contains a smaller rank-decreasing set, it contains a smaller functional support as well.

Read H. The reply parity determines which of two affine halves is possible. With h any column of H the exact recurrence is

    D(J,z) = min over H of
       [ sum of wᵢ on H + max{ D(J minus H,z), D(J minus H,z+h) } ].

The intersection test for a common answer is the base case. At every recursive call offsets are interpreted modulo the *new* span. We retain the entire relation in both branches. The functional gives a derived mathematical question about y. Its input support gives the price.

### Proof of optimality

**Upper bound.** Read the designated coordinates. All removed columns are equal modulo U', so the new offset belongs to one of the two indicated cosets. Use the translation lemma to run its continuation.

**Lower bound.** At a nonterminal state deleting one column either leaves the span unchanged or decreases its dimension by one. In the first case both answers lead to equivalent subproblems by translation. Choose an optimal continuation for a canonical reply after every such deletion. This fixes a sequence of coordinates through the first rank decrease independently of the observed replies, with suitable translations. A decrease must eventually occur, since the possible y set has not shrunk and has no common answer.

Call the prefix through that first decrease P and the resulting span U'. Take H to be all original unread columns outside U'. Then H lies in P. Removing H alone leaves exactly U', because all columns outside P remain and span U'. Restoring any member of H recovers U, so H is a cocircuit. The last coordinate in P lies in H and its two replies realise both halves. Move H to the front. We can still read the extra coordinates P minus H afterwards. They are in U', so this does not change which half was selected. The remaining two optimal continuation values are exactly those for the original prefix up to translation. Optimising the two continuations immediately after H can only reduce cost. Thus some cocircuit-first plan costs no more than the optimum. Together the inequalities prove equality.

The same proof works over any finite field when a coordinate query returns a field element. There are then as many child cosets as field elements, using the appropriate nonzero functional coefficients. Only binary instances were implemented. The argument assumes independent unrestricted hidden coordinates, fixed additive prices and worst-case cost. Under a promise, a distribution or a separate depth cap the equivalences need fresh proof.

### A second formulation

Equivalently one can search with linear questions about y and charge a path for the **union** of all raw coordinate supports used by those questions. Such a strategy can be implemented by reading each needed input once. The cocircuit construction gives the reverse inequality. At each node extend f from U to the full outcome space. Evaluating f(y) uses the fresh coordinates H together with some already cached values and a known offset. No raw bit outside the paid union is needed. This formulation distinguishes the cost of fetching information from the cost of combining it.

The optimum has a representation with at most rank(A) successive rank-reducing batches. This is an existence bound for optimal reading cost. A batch can contain many readings. It gives no improvement in a model charging for every repeated XOR operation.

## 3. Where the graph rule works

In an ordinary connected graph each column toggles two violation bits. A minimal rank-reducing removal disconnects the graph into two connected components. Every remaining edge belongs to just one. Exactly one component has odd charge. The even component can be fixed to a satisfying assignment independently of the odd one. This produces a lower bound from the odd component alone, and ignoring the even component attains it. This recovers V36's edge-ranking recurrence [2].

More generally, assume the possible violation vectors are all odd vectors. After a cocircuit split, one row group is odd and the other even. If every unread column acts entirely within one group, the two groups depend on separate coordinates. The even one can be satisfied independently. This is a sufficient condition for discarding it at that node. With a column affecting four rows, two on each side, its parity effect on the split vanishes even though it changes individual equations in both groups. The groups can then share work. Coupling alone does not prove a loss.

The same six-bit example yields an arbitrarily large additive loss. Replace each hidden bit by the XOR of t fresh copies. Until the final copy of a group is read, the effective bit is unrestricted. Equivalently the identical columns always occur together in a cocircuit. A grouped instance replaces them by one column costing the sum of the individual prices. This applies both to the unrestricted solver and to each continuation after a forced first split. The exact costs become 4t and 5t. This amplifies an absolute gap and leaves the ratio at 5/4. The code checks t=1,2,4,16 for the recursive strategies.
## 4. Experiments and audit

The initial plan was frozen before execution. The cases were generated from formal mathematical descriptions. The search never received an optimal partition or proof. The graph and single-contradiction structure was supplied to specialised comparisons. The control for small input enumeration saw the full table by design. These are internal computations, with dependent cases and no blinded evaluation.

| Primary group | Records | Rank solver states | Coordinate solver states | Rank search s | Coordinate search s |
|---|---:|---:|---:|---:|---:|
| V36 systems, including simultaneous requirements | 122 | 21,579 | 22,192 | 0.159 | 0.108 |
| Weighted even columns | 90 | 108,986 | 159,937 | 0.976 | 1.176 |
| Three-bin minimum-load relation | 30 | 58,846 | 60,387 | 0.688 | 0.550 |
| Four rows, exhaustive within caps | 92 | 2,337 | 3,809 | 0.009 | 0.019 |
| Five rows, exhaustive within caps | 14,848 | 1,317,452 | 2,666,835 | 6.856 | 17.104 |
| **Total** | **15,182** | **1,509,200** | **2,913,160** | **8.687** | **18.957** |

The exhaustive groups cover every subset of distinct nonzero even binary columns up to seven columns spanning the even space on four or five labelled rows. The offset has only bit zero set. All odd offsets have equivalent cost by translation. The weighted groups use 30 random full even-span systems for each of six, seven and eight rows with one more column than rows, prices from one to four, seed 3701. The transfer relation uses nine affine indicator bits grouped into three triples. Their ordinary integer sums are bin loads. Any index of a least loaded bin is acceptable. The 30 cases use six to eight input bits, seed 3702. This is a nonlinear relation on the linear image. Its common-answer test enumerates possible image points, potentially expensive even when there are few inputs.

**Controls.** The coordinate solver branches on each unread bit separately, memoising the offset modulo the remaining span. Both solvers use identical terminal tests and remaining-cost pruning, with alternating order and shared span caching. They agreed on all 15,182 optima. A separate state-mask recursion over raw assignments checked the 242 inherited, weighted and load records, taking 2.894 s. A direct edge-deletion recurrence agreed on all 741 applicable simple unweighted graph records. In the audited run each emitted rank plan was executed on every possible raw input, totalling 1,272,816 executions. All leaf answers and maximum path costs agreed. The audit also checked removed supports and one-dimensional rank drops directly. No primary timeout occurred.

**A failed policy matters.** On the first run, costs agreed but executing the policy for old_graph4_0 on input 3 returned row 3 when row 0 alone failed. An attempted reversal of index and group in the checker was wrong and was undone. The real defect was storing a plan for a canonical offset and then routing every later branch using only the new reply parity. Equivalence of continuation values did not make those branch labels identical.

For a node with representative z, the correct branch is f applied to the actual offset difference from z, plus the parity of the new group. Each node now records the mask of earlier bits contributing to f and the constant f(b+z). Replaying uses their XOR with the fresh parity. No optimum changed after the repair. The corrected trees have 75,142 internal nodes with 81,610 occurrences of references to earlier bits across their full descriptions. These references are free in the reading model and can cost arithmetic in a physical implementation. Initial code, output and diagnostic logs are preserved.

### Can a better first split rescue the shortcut?

The primary shortcut optimises over all cocircuit splits, commits to the odd row group and repeats on its projection. A projection in this setting again ranges over all odd vectors of the retained group. Both sides have to be considered for the worst case. The shortcut agreed on the 14,940 exhaustive four- and five-row records and the 60 applicable V36 single-list records. It lost one unit on 7 of 90 weighted cases.

After observing these gaps we tested a stronger method. It may use a first cut of **any rank loss**, sees all raw replies on that cut and uses the exact state-space optimum from then on, subject only to returning an answer on the odd side. Three of the seven weighted gaps persisted. The other four show why a loss for one recursive implementation cannot be attributed automatically to the first split.

The follow-up also sampled 400 unweighted bases of the even space for each of six, seven and eight rows, seed 3703. These are sampled bases, not necessarily distinct up to isomorphism.

| Rows | Tested | Recursive shortcut lost | Even best first commitment lost |
|---|---:|---:|---:|
| 6 | 400 | 17 | 0 |
| 7 | 400 | 13 | 9 |
| 8 | 400 | 30 | 15 |

The stronger test only needs to run on losses, since it can imitate any recursive shortcut's first choice and continuation. The six-bit example is base429, selected after the follow-up. No claim of minimality across all presentations.

### Where conventional methods win

The five-row exhaustive cases dominate the aggregate search-time result. The coordinate method was faster on inherited systems and load tasks. On the latter the raw table solver also won with 0.218 s. The recursive shortcut took 2.067 s across 15,090 applicable records and lost on seven. It can be a good heuristic when exactness is unnecessary.

We repeated each column 4 or 64 times in ten load tasks, with independent bits. At 64 copies there are up to 512 hidden bits. The first rank implementation took 2.52 s over ten cases including policy construction. Grouping equal columns first and solving by ordinary coordinate recursion took 0.17 s. We then applied grouping to both. The grouped rank solver including policy expansion took 0.163 s and the grouped coordinate cost calculation 0.149 s. Both matched the original optimum multiplied by 64. The compression comes from the repeated columns. It is available to either method. Replication does not simulate high intrinsic rank.

### Resource and reproducibility ledger

Case generation and serialisation took 0.168 s. The corrected primary run including input reading, search, references and serialisation took 33.59 s and 65,116 KiB peak RSS, with policy emission accounting for 0.299 s. The failed initial run separately took 34.03 s. The final audit took 2.70 s. The stronger split challenge took 14.08 s, peaking at 120,092 KiB. The replication check took 3.53 s before the grouped follow-up. Local single-run timings overlap across stages and should not be added to their own subtotals. Shared caches, machine load and enumeration order affect the numbers. Manual design and literature review are outside the timings.

Generating cuts in rank r currently enumerates 2^r−1 functionals, then filters by support inclusion. Even a single state can be expensive. The total number of subspaces or policies can also be exponential or worse in r. The largest primary hidden input has nine bits. The larger repeated cases have low effective rank. This is an exact model result, with no general advantage in solving time or unrestricted complexity claim.

## 5. What changed and what to try next

V36 showed that certifying one answer and locating an answer can have different costs. V37 gives an exact rule for locating one in an affine observation model. A useful question can be a group of individually uninformative coordinates whose joint measurement reduces the remaining outcome space. When several answers are possible, the solver may need to preserve options outside the part already known to contain a solution.

**V38 proposal.** Test whether an equally useful notion of first informative measurement survives nonlinear observations or restricted domains. Start with affine maps on promised sets and explicit small nonlinear features. Identify exactly where equal possible outcome sets cease to imply equal continuation costs. Compare with direct decision trees and established methods. Consider the next full preselected Olympiad day under the unchanged guide.

### Background

1. [Matroids, Matrices, and Partial Hyperstructures](https://repository.gatech.edu/bitstreams/e1dddfa8-5e0b-4c0a-bd95-d1be4b9c35e6/download), on cocircuits and minimal support. The matroid terminology and linear-algebra identities are established.
2. [Finding the edge ranking number through vertex partitions](https://www.sciencedirect.com/science/article/pii/S0166218X12003927), the graph partition method discussed in V36.
3. [Characterization of matrices with bounded Graver bases and depth parameters](https://pmc.ncbi.nlm.nih.gov/articles/PMC11480161/), related matroid deletion and contraction parameters. The relation-dependent recurrence here retains costs and affine offsets. No identification with a standard matroid depth invariant is assumed.

The literature review is limited. These are internal proofs and computational checks. No priority, peer review or independent human evaluation is claimed.
