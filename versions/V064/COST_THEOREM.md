# How many choices does a signed cover protect?

V64 · Internal theorem in two explicitly restricted models · No priority claim

## Statement

Take r ≥ 1 independent hubs and k = r + g disjoint triangles, with g positive and even. Each triangle has one distinguished vertex, its port. Join every hub to every port and add no other edges. Choices are edges, obligations are vertices, and a feasible set is a perfect matching. Denote this graph by G(r,g). It has r + 3k vertices and rk + 3k edges.

The following three claims concern the same inputs.

1. No perfect matching exists. An integer signed cover exists.
2. The minimum worst-path number of choices in the additive-leaf branching model below is **exactly r**.
3. In the static binary product model below, degree one always fails. Degree two refutes the graph exactly when **g is 2 modulo 4 or r ≤ 2**. In particular, at every r ≥ 3, the cases g = 2 and g = 4 have identical branching depth but opposite quadratic outcomes.

The two measures have different units. A degree-two test can be much more expensive than r choices. This is neither a time lower bound nor an estimate for unrestricted polynomial calculus, cutting planes, integer programming or matching algorithms.

## A quick conventional proof

Every triangle has odd size and a single port. An integral matching covering it uses exactly one crossing edge. There are k such demands and only r hubs. Equivalently, deleting the hubs leaves k odd components, violating the necessary condition in Tutte’s theorem. This argument is available even for g = 4. If the cut is given, counting its components takes linear graph work. The frozen graph reference tries equal-open-neighbourhood classes, which include the hub class here.

## 1 · An exact conditioning cost

A node fixes a previously unchosen vertex and splits on **all** surviving incident edges. In each child remove the chosen edge’s endpoints and all choices meeting either. A leaf may close only by a modular additive contradiction on that residual system. For incidence matrix A it must exhibit m ≥ 2 and weights h with

    hᵀA = 0 (mod m),     hᵀ1 ≠ 0 (mod m).

Any modulus is allowed. An isolated vertex already has such a proof. Each edge taken costs one, including a forced one. Memoisation is allowed. No free matching cuts, inequality reasoning, negative branch fixing or other presolve are allowed in this depth claim.

**Upper bound.** Query the r hubs successively. Every choice removes one distinct port. Afterwards g untouched triangles remain and have no crossing edge. Unit weights on one of them, zero elsewhere, give the contradiction modulo two.

**Lower bound.** Fix in each triangle the edge opposite the port. Whatever vertex is queried, reply using either an available hub-to-port edge or that opposite edge. Never use a port-to-interior edge. Before r replies there is an unused hub, and the number of active ports equals the number of unused hubs plus g. The two interior vertices are either both present or both absent. These facts guarantee a permitted reply for every query. We need only one such continuation per query.

Now consider a state after t < r replies. At most t triangles have been touched, so an entirely untouched triangle remains. Let u ≥ 1 be the remaining hubs and p = u + g the active ports. Assign target crossing sums 1 to all active ports except the port of an untouched triangle, which gets 1−g. They sum to u. There is an integer u by p matrix with these column sums and all row sums 1. For example put a single 1 in the first column for each of the first u−1 rows, and fill the final row with the remaining column sums. All entries correspond to legal edges.

An active port whose interior vertices are gone already receives 1. In any complete triangle with crossing total b, put (1−b)/2 on each inside edge touching the port and (1+b)/2 on the opposite edge. These are integers since b is odd, and every vertex has total 1. A surviving pair without a port takes weight 1 on its edge. This constructs z with Az = 1 throughout the protected path, including at the root. For any proposed leaf, hᵀ1 = hᵀAz = 0 modulo m. Therefore no earlier leaf is possible. Together the bounds give r.

The argument is about the **cost of a family of surviving witnesses**. An arbitrary single root solution does not certify depth r. The continuation rule and checkable residual solutions are the extra information.

## 2 · The static product model

Work over the two-element field. For every vertex impose the parity equation saying its incident edge variables sum to one. At degree two include each such equation multiplied once by each edge variable, replacing squares by the original variable and products of different overlapping edges by zero. Give every disjoint unordered pair one common unknown. Use linear combinations of these rows only. A contradiction is a sum with all variables cancelled and constant 1. A consistent assignment to singleton variables x and formal pair variables y forbids every such proof. It need not arise from true choices. Ordinary elimination gives this alternative on the finite linear system.

Degree one fails by the signed root construction. For degree two, write X(a,i) for the crossing edge from hub a to port i. Hub rows give sum over i of X(a,i) = 1. Summing all three vertex equations in triangle i gives sum over a of X(a,i) = 1 because internal edges occur twice. The same identities hold after multiplying by any edge. Crossing edges in the same row or column conflict.

**The pair discrepancy.** For each unordered pair of different hubs, the product of their sums is 1. To derive this, multiply the first sum equation by each term of the second, add, then use the second base equation. The analogous assertion holds for each pair of ports. Sum the hub-pair identities and separately the port-pair identities. Both left sides count each unordered nonconflicting pair of crossing choices once. Hence consistency requires

    choose(r,2) = choose(k,2)   (mod 2).

The difference is rg + g(g−1)/2, of parity g/2 for even g. Thus g congruent to 2 modulo 4 gives a refutation. The argument constructs a sum from at most choose(r,2)(k+1) + 3 choose(k,2)(r+1) original or multiplied row occurrences, before cancellations. This counts row uses when port groups are known. The anonymous engine must find a sum, and pays for the elimination.

**The small exceptions.** With one hub take two ports. Their product identity requires 1 but every term conflicts. With two hubs, multiplying port j’s identity by X(1,i) for i ≠ j leaves just y[(1,i),(2,j)] = X(1,i). Reversing roles gives the same pair equal to X(2,j). Because k ≥ 3 this forces all crossing means equal. A port sum of two identical bits cannot be 1. These arguments apply to every positive even gap.

## 3 · When all pair tests fail

Let r ≥ 3 and g be a positive multiple of four. The following is an explicit consistent assignment to the full quadratic system. The construction uses three hubs, a regular orientation of an odd complete graph and padding.

Set q = g + 3. Reserve three hubs and q ports as a rectangle. Match every other hub to a distinct remaining port. Put singleton 1 on the matched edges and on every opposite edge in each triangle. Set all other edges outside the rectangle to 0. For such fixed entries set every pair involving one of them equal to the fixed bit times the other singleton. No fixed 1 conflicts with a different nonzero edge.

Inside the rectangle put every singleton equal to 1. Base sums are correct since both dimensions are odd. Give the three hubs the directed cycle. Number the q ports cyclically and direct i toward j if j−i modulo q lies between 1 and (q−1)/2. Each port has odd outdegree and indegree because q is 3 modulo 4.

Set diagonal entries equal to 1, and different entries sharing a hub or port to 0. For a pair of distinct hubs and distinct ports set the pair bit to 1 exactly when the hub direction agrees with the port direction. Swapping both endpoints reverses both orientations, so this is symmetric.

Fix any rectangle edge as multiplier. Its own row and column sum to one via the diagonal. In either other hub row, a directed half of the other ports contributes, an odd number. In each other port column exactly one of the two other hubs contributes. Fixed matched rows, columns and triangle interiors give the required singleton by the fixed-bit rule. If the multiplier was fixed, every equation is already its fixed value times a base equation. Thus every required multiplied equation holds, as do all exclusions. This proves the negative half of the classification.

**A useful extension.** The degree-two classification alone carries over if each triangle is replaced by an odd component with one port and a perfect matching after deleting its port. Summing its vertex equations still gives the crossing sum, and a matching of its interior supplies the fixed ones in the countermodel. This does not assert the same depth bound for arbitrary components. It explains why related graph controls in the trial are mechanistic tests rather than blind mathematical discoveries.

## 4 · What was checked and what remains open

The direct checker in moments.py tested 24 countermodels. Development elimination used every combination of 1–7 hubs and gaps 0, 2, 4. Gap zero is a positive control. The protected-state enumeration through four hubs and gap two checked 1,430 residual states and 23,220 possible queries. Counts are regression tests, not inductions.

A naive two-hub construction for g = 4 satisfied some row totals while failing the other port equations. It was discarded. The three-hub construction is essential to the proof given here. Likewise, choosing an internal edge incident to a port can immediately isolate a vertex. The lower bound does not claim that every possible reply survives.

This analysis leaves the next sufficient static degree for g divisible by four open in this project. It also leaves open the cheapest way to find the relevant aggregate identities from anonymous incidences. Both questions are subject to the programme’s stop rule and prior-work check.
