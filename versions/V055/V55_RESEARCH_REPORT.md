# V55 · When should two variables be the same object?

The Shape of a Problem · 12 December 2026 · Internal proofs, executable experiments and a mixed olympiad transfer

**The most useful distinction was between a new variable and a different value.** A new variable gives a proof room to choose a value separately. Sometimes it must equal an existing value in one example and differ in another. In 90 of the 144 tasks solved within the original cap, every shortest rule had at least one pair of variables forced to switch in exactly this way.

V54 supplied the instruction to look for a common successor. V55 instead lets the engine copy an action relation, choose endpoints, reuse a variable or introduce one, and hide all variables except the starting point. The number of constraints, their labels, directions within the reachable pattern and equality structure come from search. We supplied the language, formally labelled inputs and the search algorithms.

The comparison also produced a negative result. A learned order found a valid rule sooner in more tasks, but tended to return larger rules. All 144 bounded successes had some fitting pattern that had fitted at least one training task. The learned experiment therefore gives no evidence of inventing an unprecedented pattern. An independent exact solver uses no training or pattern library.

## 1. A rule the engine found

[Try the four choices in the interactive example](V55_Witness_Lab.html). The case is sparse 19, selected after inspection because it had a unique shortest pattern up to renaming. The task gives two positive examples where a rule must work and two negatives where it must fail. Each example lists which A and B arrows exist. The root x is always state 0.

The unique shortest rule was

\[
\exists y,z\quad B(x,y)\ \land\ A(y,z)\ \land\ B(y,y)\ \land\ B(z,y).
\]

Follow B from x to a point y with a B loop. From y follow A to z. A B arrow must return from z to that same y.

| Example | What the four constraints force |
|---|---|
| Positive 1 | The only assignment is (x,y,z) = (0,0,2). |
| Positive 2 | The only assignment is (0,1,2). |
| Negative 1 | The first step and loop force y = 0. The A arrow forces z = 2. There is no B arrow from 2 to 0. |
| Negative 2 | There is no B arrow from the root. |

Merging x with y loses positive 2. Requiring them to differ loses positive 1. Allowing the last B arrow to finish at a new, unrelated variable admits negative 1. **The engine needed freedom in one position and an exact match in another.** Inequality is an explanatory diagnostic only. It was excluded from the grammar.

All four constraints are needed. Only one of 1,392 patterns through four constraints works. Moreover, no rule with only one reuse of an existing destination can work, regardless of its length. Section 4 gives the finite certificate for that stronger statement.

## 2. What the engine is allowed to construct

A rooted pattern consists of edge constraints a(u,v), each labelled A or B. All variables must be reachable by directed edges from the root. The root is fixed. The other variables are existential, so they can have the same value even if their names differ. There is no negation, counting, inequality, arithmetic, named nonroot constant or external feature. The primary size is the number e of constraints. In a pattern with v variables including the root, exactly v−1 edges suffice for a directed spanning tree. Define

\[
r=e-v+1.
\]

This counts the extra identifications after introducing each nonroot variable once. For example, the four-edge rule above has three variables and r = 2. Larger r is not automatically better. Forcing identifications can make a positive example fail. Too few identifications may allow a negative to pass.

When r = 0 the pattern is precisely a rooted tree. It expresses a V54 test by conjoining the tests required on outgoing branches and taking the appropriate preimage for each. Conversely an unrolled V54 formula gives a tree with fresh variables for each occurrence. Thus this boundary allows comparison with the **entire** earlier language, not only short words or familiar syntax.

The problem is closely related to established conjunctive-query fitting and constraint satisfaction. [Ten Cate, Dalmau, Funk and Lutz](https://arxiv.org/abs/2206.05080) study the fitting problem, homomorphisms and direct products. The generalisation issue is developed separately in [Extremal Fitting CQs do not Generalize](https://arxiv.org/abs/2312.03407). We use a rooted, forward-reachable fragment. We make no priority claim for the general method or for the internal refinements below.

## 3. A constructive test for feasibility and minimum size

Form the direct product of all positives. A product point records one state in each example. There is an a-edge when every component has the corresponding a-edge. Start at the tuple of roots and retain only reachable points. Call the resulting structure D.

**Product principle.** A pattern fits all positives exactly when it admits an edge-preserving map to D taking root to root. For the forward direction, combine its separate assignments coordinate by coordinate. Reachability ensures that their tuples are retained. For the reverse, project a map back to each coordinate.

**Unlimited feasibility.** If D maps to a negative, any successful positive assignment composes with that map and the negative also accepts. This is an impossibility certificate. Otherwise D itself, read as a pattern, fits. The reasoning includes the case of multiple negatives.

**Minimum edges.** Map any fitting pattern to D and retain its image edges. Their rooted image is reachable. It still maps to every positive. Any map from the image to a negative would compose to a forbidden map of the original pattern. Hence a minimum-edge answer exists among reachable edge subsets of D. Searching these subsets in increasing size is exact. This proof does not promise to preserve the maximum possible number of variables at a fixed edge count. Two variable names may happen to take the same tuple of values. We use independent enumeration of unmerged syntax to measure that freedom.

**How to rule out every tree.** Test whether the product root is simulated by each negative root. A simulation matches every labelled move by a move to another related pair. If even one negative simulates the product, all positive tree tests also pass there. Conversely if each negative fails, finite simulation refinement constructs a separate tree test true at the product and false at that negative. Conjoin them at the root. This is one tree ruling out all negatives. Feasibility for general patterns and feasibility for trees are therefore separately decidable without a length cap.

A useful control is supplied by two positive rooted A-cycles of lengths 2 and 3 and a negative of length 6. Each positive separately has a distinguishing return test. Their reachable product is the 6-cycle itself. No single rule in this grammar can satisfy both positives and exclude the negative. Separate successful ideas need not have a compatible joint version.

## 4. How much identification can be necessary?

### Total deterministic negatives

If there are q negative systems and each action has exactly one successor everywhere in those systems, **every shortest fitting pattern has r ≤ q**. Choose a rooted spanning tree. Its variables receive a unique assignment in each negative by following the labels from the root. Since that negative fails the full rule, some extra edge is violated. Keep one such edge for each negative and keep the tree. The positives still accept. Every negative still fails. If there were more than q extra edges, this would give a shorter rule. Positive systems need not be deterministic.

The bound can be attained for arbitrary q. Take a finite rooted full binary tree with q leaves. At each internal vertex the A and B actions lead to the two children. Both actions loop at every leaf. In negative i only leaf i changes, becoming a two-state toggle for both labels. A rule consisting of the tree plus an A loop at each leaf fits.

For the lower bound fix any fitting pattern and a spanning tree of it. In the positive the tree forces the value of every variable. In negative i the forced values project to those in the positive by collapsing the toggle. An extra edge can fail only when its destination projects to leaf i, since elsewhere the projection has one-element fibres. Consequently one edge cannot exclude two different negatives under the tree assignments. At least q extra edges are necessary. The code checks the two-leaf optimum and several transition tables. The general argument is mathematical.

### A single nondeterministic negative

The bound changes radically. Use a loopless complete directed A-graph on m points as the positive and the corresponding graph on m−1 as the only negative. Neither has B edges. A fit must use only A and have an underlying undirected graph of chromatic number m. Proper colourings can be permuted to send the root to the required colour. Pick a vertex-minimal subgraph still needing m colours. Each vertex has degree at least m−1, since otherwise an (m−1)-colouring of the rest extends. It has at least m vertices and is connected.

If this critical subgraph has s vertices, it has at least s(m−1)/2 edges. For m ≥ 3 its excess over a spanning tree is at least s(m−3)/2 + 1 ≥ (m−1)(m−2)/2. Passing to the connected full pattern cannot reduce that excess. Opposite directed copies only raise the edge count. The m = 2 case is immediate. The transitive orientation of the m-clique, rooted at its first vertex, attains both that bound and the minimum m(m−1)/2 edges. The explorer checks m = 2,3,4. **One negative with several possible continuations can require unboundedly many shared destinations.** These controls were designed to test the theorem.

### The all-length check for sparse 19

The first negative is total, with possible choices. In a tree plus a single extra edge, follow the tree from the root to the lowest common ancestor of that edge's endpoints. From that ancestor, two paths must end at the same value. One path follows the tree to the destination. The other reaches the source then follows the extra edge. Either tree portion may be empty. All other branches can be filled freely in a total negative.

For any fitting positive assignment, record the product vertex of the ancestor and the set of negative states reachable by the prefix. From that vertex record each suffix's product endpoint and the full binary relation it induces on the negative. The two suffixes end at one product vertex. If their relations have a common output from some reachable ancestor value, the negative accepts. This suffices even if additional, distinct pattern variables happened to coincide in the positive.

The check closed the reachable prefix and suffix summaries under both actions. It found 48 prefix summaries, 1,508 suffix summaries across starts and 10,171 comparisons of different relations at common endpoints. Equal relations intersect automatically by totality. There was no incompatible pair. Every one-reuse candidate working on both positives must therefore work on the first negative. The four-edge rule achieves r = 2. This retrospective check removes the original atom cap for that necessity claim.

## 5. The experiment

We generated 96 training records with one positive and one negative. Test had 192 fresh records with two positives and two negatives. Each test family has 48 records. The first three use five states, the last uses four. Each of the two relations is a uniform total function, independently sampled edges at probability .23, a uniform permutation, or an affine function on two binary coordinates. The generator supplies no target rule. The learning code receives no family labels. Observable function and permutation tests define the optional classifier. The generator, schedules, inputs and code hashes were frozen internally, with extensions labelled.

| Test family | Fits in 1–4 edges | Longer fit | Impossible | Feasible but no V54 tree |
|---|---:|---:|---:|---:|
| Total maps | 39 | 3 | 6 | 42 |
| Sparse relations | 29 | 0 | 19 | 12 |
| Permutations | 38 | 8 | 2 | 46 |
| Affine maps | 38 | 1 | 9 | 39 |
| **Total** | **144** | **12** | **36** | **139** |

The last column overlaps the first two. **139 out of 156 feasible tasks** needed something beyond the V54 tree grammar. This high rate is strongly affected by design. On any total system, every positive tree test is true everywhere. Of those 139 cases, 127 came from the three total-action families. The 12 sparse cases are the more informative transfer check. No claim about frequencies in ordinary mathematics follows.

All 192 four-example records were distinct. One individual relation system recurred from training in permutation 44. There was no repeated system within a single test record. Isomorphic copies are possible. These are labelled fitting tasks, with no target concept tested on hidden new points.

| Minimum edges | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Records | 14 | 52 | 51 | 27 | 9 | 2 | 1 |

Two exact methods agreed on all 192 outcomes through the preselected cap of four. The first generated all 4, 21, 146 and 1,221 respective shapes up to rooted renaming, testing assignments by backtracking. The second searched product subsets against the negatives by Boolean variable elimination. All 12 feasible longer cases had deterministic negatives. The later extension used forced assignment propagation to settle all 12 through seven edges. The extension does not change any budget score.

**Forced switching.** For each shortest rule within the cap, enumerate all successful assignments on both positives. Mark a variable pair if every assignment in one positive makes them equal and every assignment in the other makes them unequal. In 94 tasks some shortest rule has such a pair. In 90 every shortest rule does, with the affected pair allowed to vary by rule. In 78 tasks every shortest rule needs at least three variables. In five tasks shortest rules differ in variable count. These are retrospective measurements over all 144 capped successes. The forced-switch condition is stronger than a difference between two arbitrarily chosen assignments.

## 6. What learning bought

The learner chooses the next complete pattern covering the most as-yet-uncovered training records. After the gain disappears it orders the rest by individual success frequency. This is an empirical coverage prior, not a calibrated probability forecast. Type conditioning repeats the procedure on three observable classes. The shortest-first order uses lexicographic ties. The random comparator averages 32 shuffled libraries per task.

| First accepted rule at 64 trials | Fits | Minimum size |
|---|---:|---:|
| Shortest first | 67 | **67** |
| Pooled training | **111** | 39 |
| Type-conditioned training | 87 | 26 |
| Random mean | 86.4 | 6.4 |

Only 144 tasks had any solution in the ranked library. At 16 trials pooled found 71 versus 47 shortest-first. At 256 it found 126 versus 117. The direction for minimum-size answers is reversed, with 43 versus 117 at 256. For type conditioning the weak result is particularly visible on permutations, with 10 fits against 23 pooled at 64. Sparse 19 appeared at rank 919 pooled and 950 typed. It was deliberately chosen for interpretation after search and neither early order recovered it.

Of 1,392 shapes, 1,333 fitted at least one training record. All 144 solvable bounded tasks shared at least one fitting shape with training. The structural comparison against all V54 trees is genuine. It is a different question from learning entirely new syntax from examples. The exact solver constructs rules without consulting training data. Future training tests need to isolate shapes more aggressively.

## 7. Computational costs and reproducibility

All timings are local Python 3.12 measurements. The initial run took about 0.745 s for training and 5.00 s for the full test, including generation, controls, repeated random permutations, consistency checks and file output. Individual components have different deliverables.

| Component on 192 test records | Time | Work or output |
|---|---:|---|
| Generate bounded grammar | 15.8 ms | 1,392 distinct rooted shapes |
| Complete syntax enumeration | 1.85 s | 267,264 record-pattern checks, all fits |
| Product, full homomorphism and simulation decisions | 21.5 ms | All 192 feasibility classifications |
| Bounded search given products | 1.09 s | 16,587 subsets, 17,092 elimination queries |
| Longer-case extension alone | 15.0 ms | 12 additional minimum sizes |
| All-length one-reuse check | 23.5 ms | Sparse 19 only |
| Post-hoc hybrid exact search | 78.6 ms | 5,163 subsets across 192 records |

The hybrid explorer checks impossibility first and chooses forced propagation for deterministic negatives or elimination for the others. The median of five complete runs after warmup includes product construction, decisions and returning one minimum rule or an impossibility certificate per record. Its cap of seven was chosen **after** the results. It does not enumerate all minimum rules. It shows how competitive a conventional specialised solver is on small labelled inputs.

At the primary budget the median lookup times including actual pattern matching were 42.8 ms for shortest-first, 49.5 ms pooled and 58.6 ms typed. The respective numbers of pattern attempts were 8,935, 6,820 and 7,842. Larger patterns can cost more per trial. These figures exclude building the library and training. The measured advantage of pooled search was coverage at a fixed trial count. It did not save wall time here.

The scalar audit cross-checked 44,544 pattern-system truth values on the first two records per family, verified all returned shortest rules including the extension and checked every blocking map. A separate implementation checked simulation. See the replay instructions. These are internal code and proof checks. Hash comparisons establish file integrity, not mathematical correctness.

Product size can grow multiplicatively with the number of positives. Searching edge subsets, eliminating high-width constraints and enumerating assignments or variable renamings can all be expensive. The grammar cannot express arbitrary negation, counting or inequalities. No general efficiency or mathematical originality claim follows.

## 8. Transfer beyond the engine

We selected [the whole first day of IMO 2009](https://www.imo-official.org/assets/documents/problems/2009/2009_eng.pdf), froze three manual proofs, then compared with the [official shortlist](https://www.imo-official.org/assets/documents/problems/2009/IMO2009SL.pdf). All three attempts closed under internal checking. P1 used the same modular product from every cyclic starting point. P2 used a shared tangent-circle parameter to obtain equal powers. P3 aligned two evaluations of a single block of consecutive differences. The proofs and comparison appear in [the frozen attempts](TRANSFER_ATTEMPTS.md) and [the review](TRANSFER_REVIEW.md). These public problems may have appeared in training. No official marks, matched comparison, Qwen results or human data are implied.

P3 yielded a useful elementary consequence. For a bounded real sequence d, suppose that for each n there is a block of a terms summing to a times dₙ. Within that same block, h designated terms sum to within ε of a fixed C, with 1 ≤ h ≤ a. Write m and M for the infimum and supremum of d. Then
\[
C-\varepsilon+(a-h)m \le a d_n \le C+\varepsilon+(a-h)M.
\]
Taking the infimum on the left and supremum on the right yields |dₙ−C/h| ≤ ε/h for every n. A constant shifted sequence attains the bound. The exact case forces constancy. This is a post-freeze generalisation. The grammar does not yet derive the needed substitutions from the contest statement.

## 9. Research decision

Keep variable introduction distinct from enforced inequality and track the number of shared destinations as well as the number of atoms. A good next test is whether the engine can request a **new discriminating example** when several minimum rules survive. Withhold answers on fresh structures, control the cost of generating the example and compare against random and conventional active learning. Include cases where no further distinction is possible in the language. This addresses the present gap between fitting and generalising. The evidence does not yet justify another live Qwen run.
