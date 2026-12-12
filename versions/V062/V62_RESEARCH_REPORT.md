# The Shape of a Problem · V62

## Can the engine construct a mathematical trick from the problem itself?

12 December 2026 · Frozen experiment, exploratory mathematics and independently checkable certificates

**Yes, within a finite language of proofs.** Given only anonymous sets, the engine constructed weights proving that certain arrangements cannot exist. On a wrapped nine-by-nine chessboard the follow-up engine derived a proof modulo nine. In the original board coordinates the weights form quadratic sequences. The search had neither the coordinates nor a menu of polynomials. The general mathematical argument explaining the pattern was developed in the subsequent analysis.

**The learning experiment failed to improve the choice of strategy.** We removed supplied solution labels. Trying proof strategies on 72 training inputs taught the selector to use ordinary minimum-column search everywhere. It tied the best fixed training policy by construction and left eight of 72 held-out problems unresolved. A simple prespecified policy did better. It started cheaply, then tried algebra if search had not finished after 64 states. It returned verified answers on all 72.

**The most useful generalisation.** In a family of intersecting line constraints, the arithmetic of the problem forces how complicated an additive proof must be. Three directions can force linear weights, four can force quadratics, and fourteen can force degree twelve. We derive the smallest modulus that works, including when every prime modulus fails. This is a result about the specified proof language. It does not lower-bound all ways of solving those problems.

[Full argument](DIRECTIONS_THEOREM.md) · [Interactive invariant lab](V62_Invariant_Lab.html) · [Plan](PLAN.md) · [Reproduction](README.md) · [Claim ledger](CLAIM_LEDGER.tsv)

### 1 · The change from V61

V61 received examples naming the correct answer. It found useful combinations, but the confirmed strategy averaged 16.790 readings versus 16.706 for a conventional entropy tree. Matched confirmation tied. The cost of collecting examples could take thousands of later cases to recover.

V62 receives an item count and a list of subsets of those items. The order of sets and the names of items are scrambled. The task is to choose sets covering each item exactly once, or prove that no such selection exists. The solver cannot see a board, group, family name, successful route, chosen weight vector or winning answer. The training program runs every available strategy, checks its output and measures its work. This supplies its own performance data. The machine gets a human-designed formalisation, legal operations, proof checker and small policy menu. It does not translate prose into mathematics.

One exact-cover instance can stand for different problems. A domino consumes two cells. Choosing an entry of a Latin square consumes a row, a column and a symbol. A candidate arithmetic progression consumes three integers. For ordinary queens we add one singleton option to each diagonal so that an unused diagonal can be covered without placing a queen. The later wrapped-board example requires all diagonals and uses no such singletons.

### 2 · How the engine invents intermediate objects

Let \(A_{ij}=1\) when set j contains item i. A true cover has a binary choice vector z with \(Az=\mathbf 1\). The input supplies no useful grouping of these equations.

1. **Restrict.** After choosing a set, delete its obligations and all intersecting choices. The remaining uncovered mask determines the continuation. Cache closed negative states.
2. **Split.** Choose a still-uncovered item. At least one of the sets containing it must be chosen. A proof of impossibility may consist of a checked refutation under each such choice. Ordinary minimum-column branching chooses an item with the fewest options.
3. **Combine and cancel.** Add, subtract and scale equations to eliminate unknown choices while recording how the combination was made. An array of coefficients on the original items is a new representation of the problem.
4. **Divide when justified.** After eliminating unit pivots modulo \(p^d\), the remaining left sides are multiples of p. If their right sides are also divisible, divide the residual equations by p and continue modulo \(p^{d-1}\). A failure to divide the right side produces a contradiction. This can extract more information than reducing once modulo a prime.
5. **Verify against the original sets.** For modulus m and weights h, the entire local test is \(h^T A=0\bmod m\) but \(h^T\mathbf 1\ne0\bmod m\). Every allowed choice contributes zero, while covering every item would contribute a nonzero total. No elimination history needs to be trusted.

For a binary cover the condition is necessary, so continued consistency means only that this attempted proof failed. Search must then continue. An explicit positive certificate is a list of pairwise disjoint input sets with the right union. A negative certificate is a directed acyclic graph of branching steps, component divisibility failures or these modular weights. The verifier rebuilds legal sets from the original input. It checks every required child of a split and never accepts an empty remainder as a refutation. Only verified answers count.

This is one concrete implementation of recursive obligations. A weighted combination can settle a whole branch before constructing any candidate cover. Conversely, finding nothing after an expensive combination is a real cost.

### 3 · Frozen comparison

**Design.** The generator, engine and learner were locally hashed before fitting. The fitted tree and training trials were hashed before held scoring. The [implementation note](DESIGN.md) defines work counters. These are reproducibility records without external preregistration. The generator was known to the experiment designer.

Training comprised 24 perforated domino boards, 24 straight or mixed tromino boards and 24 random uniform set systems. There were 2,658 items, 5,598 choices and 16,080 incidences across those 72 systems. The learner receives the anonymous instances only. It executed nine strategies on each instance and used the eight non-naive strategies for fitting. The objective is the sum of logarithms of penalised search-plus-verification work, with an internal split penalty of 1.5. A decision tree of depth at most two could split on counts, set sizes, degrees and averages, retaining at least six training inputs per leaf. The fit examined 20,151 candidate splits. It chose no split.

The 72 held inputs comprised 12 per family, totalling 2,073 items, 6,284 sets and 18,917 incidences. No training family appears in this list. Some sizes and isomorphic structures repeat. We are measuring transfer among designed exact-cover encodings, not 72 independent new branches of mathematics.

| Held family | Covers | Refutations | Cases unresolved by learned policy |
|---|---:|---:|---:|
| Cyclic Latin transversals | 4 | 8 | 4 |
| Product-group transversals | 8 | 4 | 3 |
| Equal-sum triples | 8 | 4 | 0 |
| Three-term progression partitions | 5 | 7 | 1 |
| Ordinary nonattacking queens | 12 | 0 | 0 |
| Disjoint sets, easy control | 12 | 0 | 0 |
| **Total** | **49** | **23** | **8** |

**Primary result.** The learned to fixed geometric mean work ratio is exactly **1.000** because both select the same algorithm. There is no gain to amortise. Training added 23,931,136 measured search and checking units, including the naive arm, plus feature construction and tree fitting. Fifteen naive training runs hit the cap. Every other training arm completed its training cases. The delayed method beat ordinary minimum-column search on just one training input, so training gave little reason to prefer it. This is a concrete transfer failure.

**All methods.** Lower work is better. The cap is 12,000 newly expanded nonterminal states per run, with repeats of unresolved prefixes after a restart charged again. Completed negative states can be reused. An unresolved run receives the larger of observed work or ten million units. The common subset contains the 62 inputs completed by all methods. Milliseconds are totals for search and checking on one local run across all held inputs, including spent time on unresolved runs. The learned result reuses the ordinary policy run.

| Policy | Solved / 72 | Geometric mean, penalised | Common 62 mean | States in total | Search + check, ms |
|---|---:|---:|---:|---:|---:|
| First uncovered item | 62 | 3,846 | **1,082** | 133,594 | 285 |
| Minimum remaining choices, also fitted and fixed | 64 | 3,860 | 1,196 | 111,727 | 615 |
| Minimum plus component gcd | 64 | 4,779 | 1,529 | 111,727 | 1,105 |
| Root parity | 67 | 2,767 | 1,250 | 75,513 | 409 |
| Root modulo three | 65 | 12,704 | 5,887 | 89,395 | 513 |
| Root modulo eight with division | 71 | 8,638 | 5,972 | 25,140 | 244 |
| Both prime-power tests at root | 72 | 10,176 | 8,643 | 2,808 | 184 |
| **Wait 64 states, then try both** | **72** | **2,401** | 1,546 | 4,065 | **116** |
| Both at each nonforced state | 72 | 18,474 | 17,276 | **2,790** | 1,108 |

The original menu deliberately supplies arithmetic modulo 8 and 3, with a separate bit-parallel parity arm. Root procedures yield to a forced or impossible first choice. The combined policy tests 8, then 3 if needed. The waiting policy restarts at the root after its initial allowance and retains closed subproblems. Sixty-four was set in advance. We did not optimise that threshold.

**Sensitivity.** The delayed policy's penalised geometric mean was 37.8% below the learned one. Counting spent work alone without charging for incompleteness gives 2,401 against 2,452. The naive method has a still lower 1,833 but leaves ten unanswered. On the common solved subset cheap search wins. Even when an answer exists, indiscriminate algebra wastes time. The ordinary queens family cost 10,638 units in geometric mean under the delayed strategy versus 2,328 for minimum-column search. In the disjoint control the fitted and delayed strategies each cost about 294 versus 138 for first-item search. The success count matters more than the small spent-work difference here.

**Why waiting helped.** Forty-eight inputs finished before the extra algebra. On the other 24, 17 received a root modular obstruction after waiting and seven eventually received covers. Among the 17 there were five modulo two, six modulo three, four modulo four and two modulo eight. The waiting run also retains earlier negative subproofs, so verification charges for those as well. The original combined root arm issued 19 modular refutations. Recurring at every eligible obligation saved just 18 expansions over both root tests while substantially increasing work.

**Costs and robustness.** Work units charge item–choice incidence passes, visited states, branch attempts, cached hits, minimum-column scans, component visits, bitset XORs, modular matrix initialisation, pivot inspections and entries updated, plus separate checking. A bitset operation costs a unit even if it spans several machine words. Held masks reach 70 items or 300 choices. Scalar modular operations count by processed entries, including provenance. Thus timing and work can rank approaches differently. The metric is neither an instruction count nor a general complexity measure. The full delayed run used 1,314,347 units including 123,734 for checking, and 26,129 compact JSON bytes of returned proof objects. Both root tests used 2,219,020 units including 17,325 for checking, and 3,938 bytes of proof objects.

One CPython 3.12.16 run took 0.11 seconds to generate data, 3.35 seconds for training including 0.86 for fitting, and 4.74 seconds to run the entire held scoring script. Time excludes most explanatory work, and common log handling is separate from search charges. Exact raw counters, cap outcomes and times are retained. These controls implement standard minimum-column Algorithm X search with bitsets and memoisation, not an optimised commercial solver. The algebraic methods are conventional elimination. We make no state-of-the-art speed claim.

### 4 · Removing the menu of moduli

The next studies are exploratory. The original comparison and failure stand.

**Question.** Can the engine derive the modulus as well as the weights? Perform integer row and column operations, tracking the row transformation U, until \(UAV=D\) is diagonal. Row and column swaps and integer shears are invertible over the integers. Smith divisibility ordering is unnecessary. For \(b=U\mathbf 1\), each diagonal equation is \(d_i z'_i=b_i\). Missing diagonal entries count as zero. Modulo m it is solvable exactly when \(\gcd(d_i,m)\) divides \(b_i\).

If any integer equation fails, inspect m in increasing order starting at two. At the first failure, the offending gcd must equal m. Otherwise the smaller gcd would have failed already. The corresponding row of U taken modulo m is a proof on the initial incidence data, since V is invertible. Conversely any consistent modular system rules out a modular certificate at that m. The least failing modulus is a prime power by the Chinese remainder theorem. The implementation stops integer growth after an update exceeding 4,096 bits and bounds the modulus scan at 4,096. Exceeding either limit gives no conclusion.

This is a classical integer linear algebra construction. Unlike the frozen menu it requires no selected primes for a completed integer calculation. An integer-consistent system has a signed cover, which need not be a genuine cover. The later bounded fallback explicitly tries all prime powers through 32 in increasing order until success.

**Reusing the 72 inputs.** An exploratory delayed integer method with a fresh search on inconclusive algebra solved all 72. It reached 48 early decisions, 17 modular obstructions and seven consistent systems requiring fallback. Its geometric mean was 2,679 units and its timed total about 186 ms. The original delayed menu was cheaper. This reuses the benchmark and changes the restart details. The arithmetic work count also treats large integer updates as individual entries.

| Additional anonymous input | Original 8 then 3 finds | Integer method | After bounded recovery |
|---|---|---|---|
| Cyclic orders 8, 12 | 8, 4 | 8, 4 | Same |
| Cyclic orders 16, 32 | Neither | 16, 32 | Same |
| Wrapped queens orders 5, 7, 11 | None | Signed-consistent | No obstruction needed |
| Wrapped queens orders 9, 15 | Only 3 at 15 | 9, 3 | Same |
| Wrapped queens orders 21, 27 | Only 3 at 21 | Growth cap on both | 3, 27 |
| Central vertex with three triangle branches | None | Signed-consistent | Search refutes |

Here the wrapped board has one required item for each row, column and diagonal in each of two directions. On sizes 5, 7 and 11 the choice \(y=2x\) works by direct verification of all four directions. No signed-consistency result by itself proves feasibility.

The integer method reached 4,494 and 4,404 bits on the two capped wrapped boards. The post hoc recovery cost 688,761 and 17,509,782 additional matrix units. Including the failed attempts gives 2,129,511 and 21,989,172 matrix work units, before separate checking and conversion overhead. Bounded search tried 15 prime powers through 27 on the larger board. Large intermediate coefficients are a substantial limitation even when the final certificate is small.

**A decisive boundary.** Join one central vertex to one marked vertex of each of three disjoint triangles. Ask for a perfect matching. Every triangle needs its bridge, yet the centre can take only one. Signed bridge weights \(1,1,-1\) work. Inside a triangle whose bridge has weight t, put \((1-t)/2\) on the two edges touching its marked vertex and \((1+t)/2\) on the remaining edge. Each vertex then has incident total one over the integers. This rules out every additive modular contradiction, even with unbounded modulus. Branching still refutes the instance. In this case integrality alone is insufficient because signs matter.

### 5 · Why quadratics appeared

For a wrapped nine-by-nine board let a square \((x,y)\) use lines \(x,y,x+y,x-y\), all modulo nine. The stored anonymous integer proof gives the following weights after restoring the original line names.

| Line | Weights at positions 0 through 8 | Constant second difference mod 9 |
|---|---|---:|
| x | 7, 7, 0, 4, 1, 0, 1, 4, 0 | 2 |
| y | 7, 7, 0, 4, 1, 0, 1, 4, 0 | 2 |
| x+y | 4, 0, 4, 7, 0, 1, 1, 0, 7 | 8 |
| x−y | 0, 4, 7, 0, 1, 1, 0, 7, 4 | 8 |

Every square consumes lines with total weight divisible by nine. Covering all lines exactly once would give residue six. This proves impossibility. The solver obtained a weight table. Recognising its polynomial form used the restored coordinates after search. The [lab](V62_Invariant_Lab.html) displays each contribution and computes the totals.

**General result.** Let p be the smallest prime divisor of n. On a cyclic board require each x once and each value of \(y+a x\) once for a family of slopes a whose pairwise differences are units modulo n. Fewer than p slopes allow a straight-line solution. With p slopes, the least additive obstruction modulus is the full power of p dividing n. Every direction of every such certificate has exact cyclic finite-difference degree p−1. This covers arbitrary residue tables, without assuming polynomial weights. The proof is in [DIRECTIONS_THEOREM.md](DIRECTIONS_THEOREM.md).

The key move is to translate the problem in a way that holds one projection fixed. Subtracting the translated identity cancels that whole direction. Repeat until a single weight function remains. This forces a vanishing higher difference of that function. Periodicity and the nonzero grand total force the degree to reach the bound. Interpolation then constructs a matching proof. This is an instance of the elementary grammar leading from a symmetry operation to a necessary representation.

| n | Number of directions | Minimum modulus | Required degree | Extraction |
|---:|---:|---:|---:|---|
| 5 | 6 | 5 | 4 | Integer |
| 7 | 8 | 7 | 6 | Integer |
| 11 | 12 | 11 | 10 | Growth cap, bounded recovery |
| 13 | 14 | 13 | 12 | Growth cap, bounded recovery |
| 25 | 6 | 25 | 4 | Growth cap, bounded recovery |
| 35 | 6 | 5 | 4 | Growth cap, bounded recovery |

The six designed follow-up instances were scrambled before elimination. The engine received incidence data, without the slope list or a power function. Coordinate restoration was used only to interpret the returned weights. Four integer runs hit the growth cap. With fallback, all six produced the predicted modulus and degree. They took 11.65 seconds in a script also checking one explicit construction and a reduced cover at every size from 2 through 80. The 35-board took 55,835,755 matrix units including its failed attempt. The output gives no evidence that generic elimination is competitive with using the known symbolic formula when the coordinates are available.

### 6 · Audit, context and next test

The verifier re-read the returned proof objects for all 648 held strategy runs. There were 441 positive, 168 negative and 39 capped outcomes across those runs. On 736 small set systems we checked all nine decisions against explicit enumeration of subfamilies, and checked 3,680 prime-power procedures against direct enumeration of weight vectors. We compared the least integer-derived modulus through eight with exhaustive search. The audit also enumerated all normalised weights at six small board/modulus pairs, verified the signed triangle example and rechecked follow-up certificates. All passed. The replay regenerated 25 deterministic files byte for byte. Local hashes establish integrity and replayability, not independent mathematical review.

**Related mathematics.** [Knuth's Dancing Links](https://ai.dmi.unibas.ch/research/reading_group/knuth-arxiv2000.pdf) motivates the exact-cover comparison. [Integer matrix normal forms](https://docs.gap-system.org/doc/ref/chap25_mj.html) and [Euclidean algorithms for normal forms](https://fredrikj.net/fdoc/html/algorithms/linear-algebra/hermite-smith.html) supply the algebraic context. [Latin transversals in groups](https://www.sciencedirect.com/science/article/pii/S0001870822002390) and [toroidal queens](https://arxiv.org/abs/2109.08083) are classical problems. We do not claim their impossibility phenomena as new. Our exact degree and modulus argument is an internal synthesis, with no claim of literature priority. The certificate checker is code in the same project, separate from the solver. There is no external adjudication.

**What carries forward.** The most convincing discovery is the generated invariant. The learner itself added no advantage. V61's cost and confirmation failures, V60's explicit-model and verification limits, and V59's fixed-pair, weighting, rejection and outside-catalogue negatives stand. Preserve the arithmetic regression and V58 counting, V57 omissions, V56 random tie, V55 timing, V54 saturation and V53 calibration results in the continuation. No new Qwen, human or olympiad trial was conducted.

**V63.** Conduct the scheduled mixed olympiad transfer. Freeze attempts before any solution comparison. Ask which intermediate constructions were actually generated, which required human mathematical modelling and which simpler conventional methods suffice. Separately, the next engine question is whether features observed during a failed search can decide when to change representation. A fair trial should compare an online policy with the frozen 64-state delay, ordinary pruning and standard algebra on genuinely new families, including signed-consistent impossibilities. The central-vertex example suggests conditioning or multiplying obligations when every additive certificate is impossible.
