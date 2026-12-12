# V71 · From an impossible common answer to a necessary question

12 December 2026 · Internal proofs in finite deterministic models · [Prior work](SOURCES.md)

## 1. Fixed information

A finite nonempty set S of possible situations is given. Situation i has p binary observations x(i) and an acceptable answer set W(i). A block B of situations can stop when the intersection of its answer sets is nonempty. The empty block imposes no requirement. A conflict is a block that cannot stop. Deleting rows that leave a conflict until none can be removed gives an inclusion-minimal conflict. It need not have minimum cardinality.

For a conflict B let D(B) be the coordinates on which at least two members differ. A fixed selection J permits a correct answer function of the selected observations if and only if it meets every D(B) for minimal conflicts B.

**Proof.** Missing such a set makes all its rows indistinguishable and a common answer is impossible. Conversely, if any observation class fails, it contains a minimal conflict disjoint from J in the stated sense. Otherwise choose one valid answer in every class. This characterizes unrestricted lookup after a fixed selection. The cost of representing or discovering that lookup can be large.

A conflict on identical rows rules out every decision tree on these tests. A singleton conflict means that one situation itself has no acceptable answer. Pair comparisons suffice for distinct unique outputs. They miss {A,B}, {B,C}, {A,C}, even though all three together rule out a constant. For any k≥2, k rows each forbidding its own label from k choices give a minimal conflict of size k.

## 2. How big can a conflict need to be?

Suppose an answer is an object built from allowed resources. Each row permits a set of resources. A common answer is an object contained in their intersection. A blocker is a resource set meeting every possible object in the full universe.

**Claim.** Provided the full universe supports an object, the largest possible size of an inclusion-minimal conflict over arbitrary rows is the largest cardinality of an inclusion-minimal blocker.

**Proof.** The resources forbidden by at least one row in a conflict contain a minimal blocker F. For each member of F take one row forbidding it. The chosen rows already form a conflict. If the original conflict was minimal, all its rows were chosen. Conversely use one row per member of a minimal blocker, each forbidding just that member. Removing any row restores an object. This is the usual transversal argument. The equality describes a worst case over allowed presentations. On one particular input a shorter conflict may exist.

### Matching

For a complete n by n bipartite graph and perfect matchings, the sharp maximum is floor((n+1)²/4).

If the allowed intersection lacks a perfect matching, Hall's condition fails for a left subset A of size a. At least n−a+1 right vertices have no allowed edge from A. Choose that many as B. All edges of A × B are forbidden. Thus at most a(n−a+1) rows suffice to witness failure. Conversely every such rectangle is a minimal blocker. If even one edge across it is restored, use it, match the remaining a−1 left vertices of A to the a−1 right vertices outside B, and the n−a remaining left vertices to the n−a remaining vertices of B. Balancing the two rectangle dimensions gives the maximum. This is an application of classical bipartite matching theory.

### Routing

For a complete directed graph on n≥2 vertices and distinct fixed source and sink, the sharp maximum for a directed path is floor(n²/4).

Take the vertices reachable from the source in the intersection. If the sink is unreachable, every arc from that set to its complement is forbidden. The cut size is at most floor(n²/4). In the complete graph the cut is a minimal blocker. Restoring any crossing arc permits the source to reach its tail and its head to reach the sink within the two complete sides, allowing zero-length portions. Balance the sides for equality.

These are bounds on the number of situations needed to demonstrate a failure. They do not by themselves bound the cost of discovering an explanation. The independent enumeration in audit.py checks all matching masks through n=4 and all masks on arcs belonging to a simple source-to-sink path through n=5. The implementation used deletion and intersection oracles, without passing the solver a rectangle or a cut.

## 3. An answer pattern that need never occur

A decision tree asks one binary question per internal node. A leaf returns any common answer for its remaining rows. Write D* for the minimum worst-case depth. Exclude infeasible instances for the following statements. At a current block choose any proposed answer string z for the tests. It need not equal any row. Define

    E_z(B) = { j : some i in B has x(i) at j different from z at j }.

Let τ(z) be the minimum number of tests meeting every E_z(B) for conflicts in the block. Equivalently it is the smallest number of agreements with z that suffice to leave a block with a common answer, possibly the empty block. This is a version of the specifying-set idea for overlapping answer sets.

**Depth lower bound.** D* ≥ τ(z) for every z. Follow the branch indicated by z. Until each conflict has been hit, at least one entire conflict remains, so the process cannot stop. The last answer could lead to an empty set, but the preceding nonempty block still requires the question. An optimal tree need only contain tests splitting its live block, so no empty branch is necessary.

**A checkable rule for the next move.** Suppose t conflicts have nonempty pairwise disjoint E_z sets. Each requires a different test on this branch. With fewer than t questions left the subproblem is impossible. With exactly t left, the next question must lie in their union. A test outside their union leaves all t conflicts intact on its z side and only t−1 steps remain. If every E_z is a singleton, this forces the set of tests but may leave the order open.

The algorithm uses a greedy packing. Find a conflict, shrink it by deletion, then keep only rows agreeing with z on its E_z. Repeat. By construction later sets are disjoint. Greedy packing can fall short of τ(z). The same argument applies to both children with a new current block and a fresh z each time. This is a necessary test on a recursive subproblem. Passing it does not prove that a tree exists.

## 4. When the lower bound gives a complete construction

For each test j call the situations disagreeing with z on j its exceptional side. Suppose that for every test in a minimum hitting set J for z, the exceptional side alone admits a common answer. Then

    D* = τ(z) = minimum fixed test count.

For the upper bound, query J in any order. On the first disagreement return a common answer for that exceptional side. If none occurs, use the common answer guaranteed by τ. The same lookup can be implemented from all fixed test results. The reverse inequalities follow from section 3 and the fact that a fixed test scheme is a special case of an adaptive one.

A sufficient condition identifiable without knowing J is that each test has at least one side admitting a common answer. Orient that side away from z. More generally, if each exceptional side in J can be solved in at most h additional steps, the same proof gives τ(z) ≤ D* ≤ τ(z)+h. Unused or already answered tests may be skipped. This extra bound is theoretical only.

**Specialist.** If every nonempty exceptional side is a single row and every row is isolatable, τ(z) equals the number of rows minus the greatest number accepting one answer. Ask about exactly the rows rejecting that answer. For a matching or path in the union graph with at most one missing resource per row, give each edge a weight equal to the number of rows forbidding it. The weight of an object counts its rejecting rows exactly, since no row charges two of its edges. Minimum-weight assignment or shortest path therefore solves the question-count problem. This reduction need not work when one row can charge multiple edges.

## 5. A sharp gap between what each example needs and what a solver needs

There are m groups. An output chooses A, B or C independently in each. Exactly one situation (g,t) is hidden. It forbids choice t in group g. The tests are equality to individual situations.

- Every pair of situations has a common plan. The three prohibitions in one group form a minimal conflict.
- Each actual situation has a one-question certificate. An affirmative equality test isolates that situation. A constant plan cannot serve all rows.
- At the all-negative reference string the m conflicts have disjoint E_z sets. This forces depth at least m, even though no actual situation produces that entire string.
- Test whether A is forbidden in each group. If yes use B there and A elsewhere. If all replies are negative use all A. This takes at most m. No test order can improve the worst case.

Thus considering only the hardest *actual row's shortest certificate* can underestimate optimal adaptive depth by an arbitrary factor. The false reference is a way to analyse a legal sequence of unresolved prefixes, never an extra example used in place of the true input.

The same situation table is realised by perfect matchings on m disjoint copies of K₃,₃, where a row forbids one edge out of the first left vertex of one copy. Every choice for that vertex extends to a matching. For paths, concatenate m stages each with three two-edge routes and forbid one first arc. Both encodings are polynomial size, unlike listing 3^m plans. The three domains are linked realisations of one obstruction.

In the follow-up, a test flags two of the three rows in one group. The all-negative branch still needs one test per group. Both flagged rows can accept the third choice, so the depth is again m. Adding binary group-index tests can destroy the disjointness. The previous lower bound cannot then be carried over.

## 6. Verification boundary

An optimal tree can be computed by stopping at a common answer and otherwise taking one plus the minimum, over splitting tests, of the greater of the two optimal child depths. This is the ordinary exact recurrence used in the independent audit. The search algorithms use iterative deepening. Both have exponential worst cases. The stress results measure one favourable structure. No assertion of general efficiency or priority is made.
