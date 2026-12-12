# V54 · When separate possibilities need a common witness

The Shape of a Problem · 12 December 2026 · Internal proofs, synthetic transfer and an offline explorer

**The engine constructed tests outside the entire expressive power of its training language. The evidence points to the recursive obligation, with little benefit from learned probabilities here.** Training saw only sequences. On 256 fresh systems there were 70 pairs for which no sequence of any length could work, although combining tests could. With 32 set operations per system, all 70 were resolved with learned starting ideas and all 70 without them. Removing the learned start reduced total operations to saturation and improved the size of first proofs. Learned starts reduced planning time.

The key mathematical move was to ask whether **one and the same intermediate object** can meet several requirements. These results concern a deliberately selected grammar. The engine did not invent conjunction, choose its own observation model or derive the solver from prose.

## 1. The example to try first

In the held-out linear example 10, two actions A and B can each lead to several states. A word such as AB asks whether some route takes A then B. The training vocabulary allows only questions of this kind. Compare states 0 and 6.

| Starting point | Possible destinations after A | What can be done there? |
|---|---|---|
| 0 | 0 or 5 | At 0 both actions are possible. At 5 neither is possible. |
| 6 | 1 or 4 | At 1 only B is possible. At 4 only A is possible. |

Both starting points allow AA and AB. In fact **every word has the same answer at 0 and 6**. Starting at all eight states and repeatedly taking A or B preimages generates just three sets. These are the full set, {0,2,4,6} and {0,1,6,7}. Each contains both points. Closure proves the assertion for words of arbitrary length, including unseen ones.

The unseeded solver constructed the following shortest test in four set operations. T denotes the full set. A(P) means the set of points with an A-successor in P.

\[
A\big(A(T)\cap B(T)\big).
\]

Only 0 and 4 satisfy it. The engine needed no name for a joint witness. For the move from 0 to 0 it had to rule out both alternatives from 6. One existing test ruled out state 1 and another ruled out state 4. Their intersection retained state 0. A single preimage then answered the original question. The learned version first found the longer A(ABT & BT). Independent search certified minimum cost four and minimum intersection depth one.

This is a precise version of an elementary mathematical trick. In general, “some object does P” and “some object does Q” can be true of different objects. The joint condition “some object does both” carries additional information.

## 2. What was actually withheld

V53 learned schedules for diagonal tests of relations, asking whether a path returned to its start. V54 deliberately changes the end condition to existence of a continuation anywhere. It uses only forward actions and intersections. This permits an exact test for leakage from the sequence language. Scores are not comparable across versions.

Given a finite state set X and two named relations, write Dₐ(P) for the set of x with at least one a-successor in P. A word applies these operators to T = X. Full formulas may also intersect two previously constructed sets. Repetition and reuse are allowed. We scored every pair of distinct states. The training routine received no conjunctions, preferred proof trees, target patterns or labels for the harder language. It estimated empirical directed separations gained per new word computation, counting any required suffix. We supplied the two operations, the type classifier, the coverage criterion and the recursive search rule.

**Strict test.** Compute the smallest family W containing T and closed under both preimages. It contains exactly the truth sets of all words, by induction on construction and word length. It has at most 2^|X| members. Keep a pair as hard if the states agree on every set in W but some full formula distinguishes them. Even a Boolean combination of arbitrarily many word answers at the starting point cannot distinguish such a pair. The test excludes renamed words, longer words and all equivalent expressions on that input. A hard case needs an extra construction inside the computation.

We computed full distinguishability independently by greatest simulation. The solver never sees W, ground-truth pairs or the simulation oracle. In the separate post-hoc reuse experiment, previously generated branching formulas from development systems are deliberately available. Its scores do not enter the strict training comparison.

## 3. How a missing observation dictates the next construction

Let x ≼ y mean every test in the current library true at x is true at y. This is directional. If x can move by action a to u, look for some a-successor v of y with u ≼ v. If none exists, every rival v fails some old test Pᵥ true at u. Hence

\[
D_a\left(\bigcap_v P_v\right)
\]

holds at x and fails at y. The empty intersection is T. A single test may rule out several rivals. The implementation greedily chooses a test excluding the most remaining rivals, intersects the choices and reuses all intermediate results. A one-test cover requires no intersection. The number of terms and the arguments to combine come from the failed comparison.

**Why this is complete here.** A simulation relates x to y only if each labelled move of x can be matched by a move of y to related successors. Induction over T, preimage and intersection shows every simulation preserves all positive formulas in this direction. Every new test breaks a previously surviving direction, so there can be at most |X|(|X|−1) productive refinements. When no violation remains the current preorder itself is a simulation. It therefore coincides with implication under the entire grammar. Mutual simulation gives agreement. This is a constructive use of established simulation logic.

**A test for whether words need extending.** Form the directional preorder using all words. If it passes the simulation check then every positive implication is already determined by words. If it fails, a single preimage of an intersection of finitely many word tests breaks a surviving direction. This equivalence concerns implications. Two points already distinguished in the reverse direction need not yield a new unordered split. For example, the 64 layered test systems yielded seven systems with directional failures and no newly separated unordered pairs.

In the exploratory audit 50 of 256 systems had directional failures, with 405 ordered comparisons ultimately broken. Of these, 211 failed the immediate matching test on word information. The remaining failures require propagation in this comparison procedure. The original hard pairs occurred in 24 systems. This gives a way to diagnose whether to seek a more complex construction. Exhausting W can itself be expensive.

## 4. A sharp distinction between shallow and deep invention

Every hard pair in the main experiment admitted a test with just **one level of binary intersection**. Seeing a deep expression in a search trace would have been weak evidence for needing one. We therefore investigated this issue mathematically.

**Proposition.** For each k ≥ 0 there exists a two-action system of 2 + 5k states with two designated points whose minimum distinguishing expression has binary intersection height k and minimum expanded cost 1 + 4k. Height increases at an intersection by one over the larger child height and is unchanged by preimages. Cost counts every preimage and binary intersection in the expanded tree. T costs zero. Both minima are attained by the same formula.

**Construction and proof.** Begin with a state p having one edge to a dead state q. A single action test works and everything true at q is true at p. Keep that original dead state as z throughout. Assume p,q are the current distinguished points, with every positive test true at q also true at p. Take different action names c and d. Introduce three fresh states.

| State | c-successor | d-successor |
|---|---|---|
| u | p | z |
| v | q | z |
| w | p | none |

Add a fresh point x with only an a-edge to u and a fresh y with only a-edges to v and w. Here a may be either action. Both v and w are simulated by u in the implication sense. Thus all tests true at y are true at x. No old state's outgoing edges change.

If P distinguishes p from q, the next witness is a(c(P) & d(T)). It adds four operations and one level. Conversely, strip any outer intersections distinguishing x from y by retaining a child that already distinguishes. A successful remaining formula must start with a and its argument must be true at u and false at both v and w. Flatten just the top intersection of that argument. Some factor must reject v. Such a factor must start with c and its child must distinguish p from q. Some factor must reject w. It must start with d. These are different factors, so at least one binary intersection lies above the recursive c factor. Including the root a, these requirements add at least four operations and one level of intersection. Induction proves both bounds. The proof depends on this precise positive language and tree cost. It does not give a general bound on compressed programs.

On 48 deliberately constructed, relabelled challenges at depths 1 through 6, the unseeded solver found a minimum-cost witness on all 48 by 128 operations, 41 by 32. At depth six it found 25-operation formulas. These tests check the mechanism against a designed difficulty scale. They are not evidence that depth six arises frequently in natural problems.

## 5. Locked experiments and costs

The protocol and implementation hashes are included. Training used 48 sparse and 48 denser systems, seed 540001. Each learned library contained eight word computations using words up to length four. The type classifier splits by mean outdegree per action of 1.25. It is hand-coded. Development-system full-grammar checks were separate from training. Fresh testing used seed 540002 with 64 systems per family. There were no identical test tables or exact matches to development. No isomorphism filtering was applied.

| Family | All pairs | Separated by words | Full grammar | Hard | Systems with hard pairs |
|---|---:|---:|---:|---:|---:|
| Sparse, 10 points | 2,880 | 2,782 | 2,789 | 7 | 3 |
| Dense, 10 points | 2,880 | 2,080 | 2,133 | 53 | 17 |
| Random ordered acyclic, 10 points | 2,880 | 2,773 | 2,773 | 0 | 0 |
| Linear equations, 8 points | 1,792 | 1,380 | 1,390 | 10 | 4 |
| Total | 10,432 | 9,015 | 9,085 | 70 | 24 |

The sparse and dense directed relations use independent edge probabilities .093 and .165. Acyclic edges follow a random order with probability .32. Each linear action is three homogeneous equations on a three-bit input and successor, including degenerate draws. There were 4,219 raw ties after the two one-letter observations. All systems, including 12 with no positive distinction, are retained. Pairs are correlated within systems. No statistical independence claim is made.

**Hard pairs found** out of 70. Each state-set preimage or intersection on a new tuple of semantic arguments counts once, including intermediates and seed preparation. Truth-equivalent subexpressions can share the same computed set. Repeated calls served from cache are free in this unit. Budgets are per system, read off the saved computation order.

| Method | 16 operations | 32 primary | 64 | End |
|---|---:|---:|---:|---:|
| Recursive obligations, no seeds | **67** | **70** | 70 | 70 |
| Short words first | 65 | 70 | 70 | 70 |
| Pooled learned words | 66 | 70 | 70 | 70 |
| Type-based learned words | 65 | 70 | 70 | 70 |
| Random initial words, mean of 16 | 64.94 | 70 | 70 | 70 |
| Direct simulation characteristic formulas | 38 | 53 | 66 | 70 |
| Semantic enumeration to tree cost 7 | 17 | 48 | 55 | 57 |

The primary endpoint saturated. There is no evidence here of a probability advantage. Neither does this result prove learning never helps. The fresh families contribute only ten hard pairs, all linear. The typed procedure used at least one cached word of length two or greater in all 70 first proofs, which by itself says nothing about benefit. The random control uses seed 540003.

**Did the first proofs use the fewest operations?** A later priority-queue search settled semantic sets in order of minimum tree cost. For every settled set it offers both preimages and every intersection with earlier sets, ignoring intersections returning an input. All proper subtrees have smaller cost. A second search uses intersection height first, with cost to break queue ties. Height is monotone in each child, which suffices for the primary height optimum. We make no secondary global cost claim for that search. Scalar replay checked all witnesses. The seven-operation enumeration independently agreed through its cap.

| Minimum tree cost | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pairs | 12 | 17 | 16 | 12 | 7 | 5 | 1 |

The short-word solver reached a shortest first proof on 57 pairs, unseeded on 53, pooled on 35, typed on 32 and characteristic formulas on 21. The capped enumeration found only 57 pairs, all at minimum size. Minimising expanded proof size differs from minimising a shared computation across pairs.

### Accounting for conventional competition

| Method across 256 systems | Counted operations to stopping point | Measured ms |
|---|---:|---:|
| Unseeded recursive | 2,167 | 81.2 |
| Short seeded | 2,707 | 42.7 |
| Pooled seeded | 2,788 | 40.2 |
| Typed seeded | 2,770 | 41.0 |
| Characteristic formulas | 9,838 | 35.0 |
| Semantic enumeration, cap 7 | 20,535 | 23.3 |
| Word truth-set closure | different unit | 26.4 |
| Greatest simulation, decision only | different unit | 84.1 |
| Outgoing neighbour colour refinement | different language | 12.2 |

The unseeded solver examined 87,490 candidate successor obligations, versus 32,638 with the typed seeds. Short words also reduced this work to 34,382. Fewer set operations did not translate to less wall time. The outgoing neighbour counts distinguished 9,869 pairs, including all 9,085 positive distinctions. Counting uses information outside the positive language. If a distinction alone suffices, it is an important cheaper alternative here.

Training took 22.5 ms. The full test script took 1.84 s including data production, saturation controls, all 16 random orders, reporting data and 592 ms of scalar checks. All scheduled solvers run to their stopping point. Budget rows are prefixes and have no separate wall-time claims. Per-method times exclude data generation, seed lookup, classification and downstream audits. The later two-objective search and witness checks took 53.6 ms on just the affected systems. Single Python 3.12.16 measurements with cache and order effects. Complete semantic closure can have exponentially many sets. The simulation decision problem does not require enumeration of that closure.

## 6. Can successful tricks become operations?

In a separate experiment we mined first witnesses from the 96 development systems, using the unseeded solver. We cut out one subtree at a time, leaving a slot X. We retained contexts containing an intersection and two through six operations, ranked by number of distinct systems, then size and spelling. Only the 12 most frequent survived. Two examples were AT & X and AT & B(X). The leading contexts appeared in only five development systems apiece. Thus the library was small and weakly supported.

Applying rules only to T, then permitting ordinary word extensions, tests fixed reuse. Applying the rules to each newly discovered set makes them higher-level operations. Both must pay for actual preimages and intersections. We used fresh seed 540004 for 64 dense systems and separate seeds 540005 and 540006 for the depth construction and a shuffled rule order. Among the fresh dense systems, 17 supplied 141 hard pairs. One supplied 21. These comparisons were designed after seeing the primary study.

| Method | Fresh at 32 | Fresh at 128 | Designed depth pairs at 128, out of 48 |
|---|---:|---:|---:|
| Fixed application to T | 85 | 85 | 6 |
| Recursive application | 69 | 125 | 16 |
| Recursive with shuffled rules | 68 | 126 | 16 |
| Direct unseeded obligations | 141 | 141 | 48 |
| Semantic enumeration to cost 7 | 86 | 110 | 8 |

By 128, recursive application recovered 41 pairs lost by the fixed approach and lost one it had found. The first loss at 32 matters. Reusable operations spend effort on irrelevant arguments. The shuffled order equalled or beat the learned order. Recursive rule use reached every level-two target and no level-three target within the cap. The direct approach remained strongest on coverage. Across these two supplementary sets combined the recorded search times were 11.0 ms fixed, 45.9 ms recursive, 45.4 ms shuffled, 125.4 ms direct and 11.4 ms capped enumeration. Search timing excludes mining, oracle labelling and verification. No net speed advantage is established.

## 7. Compact descriptions and a way to rule out useless combinations

**Elementary criterion.** For arbitrary subsets P,Q, an existential preimage preserves every binary intersection exactly when each point has at most one successor. If two different successors exist, use their disjoint singleton sets. The converse follows by uniqueness. Consequently on partial functions every positive test reduces to an intersection of words and no new point distinction can arise.

**Linear refinement.** In the compact family a relation L is a linear subspace of X × Y over the binary field. All constructed predicates are subspaces, since projection and intersection preserve linearity. On this smaller universe of predicates, preimage commutes with all binary intersections exactly when L is the graph of a partial linear map or a product of two subspaces.

For each input, the successor set is empty or a coset of K, the successors of zero. A singleton preserves intersections. A fibre containing zero meets every subspace, including their intersection. Conversely, a fibre with different nonzero u,v and no zero meets their individual spans but misses their intersection {0}. Hence if K is nontrivial every nonempty fibre must contain zero and is K itself, giving a product. If K is trivial the relation is a partial linear graph. This proves both directions. The condition is sufficient for collapsing the entire grammar to word intersections when each action has the property. Failure need not give extra observable distinctions, because the particular required spans may be unavailable.

All 16 subspaces of the binary three-space were checked pairwise for each of 128 relations. Exactly 51 relations passed. Both passed in nine systems, none with a directional gap. Only six of all 64 linear systems actually had a directional gap. Structural permission to branch and a useful branch are different facts.

**Elimination.** Store each predicate as homogeneous equations. Intersection stacks rows. For preimage, combine the relation equations with the predicate on the successor, pivot successor columns first and keep constraints on the input. Free inputs satisfying those constraints admit back-substitution, so the projection is exact. All 3,885 recorded deterministic search steps for the linear systems agreed with this evaluator.

A scale check repeated example 10 independently in blocks and used direct equation elimination with cost-ordered semantic search from T. It received the two compact relations and designated inputs 0 and 6, with all higher blocks zero. At 3, 30 and 90 bits, the solver recovered the same four-operation test in eight candidate evaluations. At 90 bits the result had rank 60 and search took 3.57 ms. The example has 2^90 possible inputs. Its repeated-block construction makes it easy by design. A single-block argument would also suffice. Only the compact verification and scale search avoid table expansion. The main pilot uses explicit small tables.

## 8. What the result warrants

The transferable principle is to look for a mismatch between separate existence and joint existence. It explains when a construction needs to keep alternatives together and why an outer action can make a previously useless intersection useful. The supplied solver explicitly implements that principle. The evidence does not show that the engine can invent arbitrary operations without a grammar or that learned rankings improve human or Qwen reasoning.

For V55, test whether the engine can **choose the witness-sharing pattern itself** from more primitive copying, equality and projection operations. Require a comparison against ordinary constraint solving. Use the due mixed olympiad transfer to look for natural instances and failures of this principle. Keep Qwen and the separate human study on their own protocols.

## Context and attribution

This study builds on established trace and simulation semantics, positive modal logic and learning of logical descriptions. See [van Glabbeek on the linear-time and branching-time spectrum](https://cgi.cse.unsw.edu.au/~rvg/pub/spec1.pdf), [EL concepts and simulation](https://cgi.csc.liv.ac.uk/~frank/publ/ECAI-168.pdf), [concept separability](https://ijcai.org/proceedings/2019/233), [the distinction between objectives for short distinguishing formulas](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CONCUR.2023.32) and [conjunction nesting as a measure of expressiveness](https://bbisping.de/material/bisping_highlights23_spectroscopy.pdf). General complexity results for other languages are not invoked as theorems for this one. The constructions, bounds and experimental comparisons above are internal, without an originality or peer-review claim. Earlier results and corrections remain in the nested continuation.
