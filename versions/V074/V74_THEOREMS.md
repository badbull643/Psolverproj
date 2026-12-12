# V74 · Which answers can share a question?

Internal proofs · 12 December 2026 · [Research report](V74_RESEARCH_REPORT.md) · [Prior work](SOURCES.md) · [Explore the example](V74_Question_Lab.html)

## 1 · From a failed child to constraints on its parent

Let X be a finite nonempty set of situations. Each x has a set A(x) of allowed outputs. A deterministic plan must return a member for every input. A question from a supplied finite catalogue Q returns a bit. Either leaf order is legal. Stop early if possible. A child can ask one question and return one of a given pair P of outputs. A constant is permitted, so an unused output can be added to a pair.

Call a subset W bad for P when no such child works on W. There are two elementary ways to demonstrate this.

- A row denying both labels is a singleton obstruction.
- Otherwise only rows allowing exactly one of the two labels constrain the child. For every such row retain the oriented questions agreeing with the forced answer, including constant questions. An empty intersection is an exact obstruction. Keeping only rows which shrink the intersection gives a checkable subset. For affine questions on bits, an equivalent certificate is a combination of forced rows whose augmented input vectors sum to zero and whose replies sum to one, by V73.

**Proposition.** Let B(P,b) be the set of prospective root questions q such that for every bad W for P at least one x in W satisfies q(x)≠b. A depth-at-most-two tree exists exactly when

$$
  \left(\bigcup_P B(P,0)\right)\cap
  \left(\bigcup_P B(P,1)\right)\ne\varnothing .
$$

For a common pair put the intersection inside the union. For a fixed label budget take the union over pairs P,R with |P∪R| at most that budget of B(P,0)∩B(R,1). Assume at least two possible output names or handle constants separately. A depth-one plan can use an irrelevant root.

*Proof.* A bad subset contained in the branch forbids that child. If the entire branch has no child, it is itself a bad subset. Hence B is the exact domain of admissible roots on that side. The same root is required on both sides and children can then be chosen independently. This proves each statement. With a one-label budget use singleton sets as well. The principle extends recursively to arbitrary finite alphabets and deeper children by defining bad sets for each child language. It says nothing about the cost of generating them.

**Algorithm.** Initially every pair has every root available on each side. Screening inserts all singleton denials. When a fit fails, collect a bad W and erase each root sending all of W to one side from that side's domain for P. The erasure is valid even when learned on the opposite side. Stop when some root has valid children or the displayed intersection is empty. Each failure eliminates the just-tested triple. With r roots and m labels there are at most 2r times the binomial coefficient m choose 2 distinct triples to refute. This counts failed fits, excluding repeated successful checks. There is no time advantage guaranteed over enumeration.

**Separate feasibility is insufficient.** Consider the Boolean target xyz on three bits with every nonzero linear parity as a prospective root. It is one only at 111. The root half missing 111 is constant zero. The other half is a plane of four points with a single one. A parity on that plane returns one on zero, two or four points, even with complemented labels. Thus neither half containing 111 can work. A root of odd weight gives a workable zero side, one of even positive weight gives a workable one side, and no root works jointly. One cannot choose the two roots independently.

A nonbinary example is ternary_distance_2_1. In lexicographic order the allowed masks are 1,1,1,1,4,4,1,4,2. With the twelve questions in bank.py the viable zero sides have indices 1,3,5,6,9,10, and the viable one sides have indices 7,8,11,12. Their intersection is empty. The separate-side diagnostic depends on the convention for orienting each root. Joint feasibility is invariant under reversing any root.

## 2 · The price of using an extra answer

Now X is the whole p-bit cube. A query asks the parity of arbitrarily many bits and depth counts parity questions. Each reachable leaf of a depth-d tree, d≤p, is an affine solution set of at most d equations. Its size is a multiple of

$$ L=2^{p-d}. $$

This follows from rank and nullity. Redundant questions can only enlarge a nonempty leaf. Consequently every answer's total frequency is a multiple of L. These counts apply to the uniform cube, with all inputs required. Missing rows, nonuniform sampling or an arbitrary threshold catalogue generally invalidate this price.

For a proposed output set J require A(x)∩J nonempty everywhere. For i in J define ℓᵢ as the number of rows where that intersection is just i, and hᵢ as the number allowing i. The interval [ℓᵢ,hᵢ] must contain a multiple of L, including zero when permitted. If hᵢ<L the answer can be removed. These are necessary tests. They need not decide existence.

**Corollary.** Fix any covering set C of answers. If a given depth-d plan uses s different answers outside C, at least sL input rows admit multiple answers. Indeed those answers occupy disjoint sets of at least L rows each, all of which also allow a member of C. In particular if every successful plan needs b distinct labels while a cover of size c exists, at least (b−c)L rows must allow alternatives when b>c. Section 4 attains equality for b=3,c=2,d=2.

**A mandatory answer at the threshold.** Suppose every successful depth-d tree must use i and hᵢ=L. Then the entire allowed support of i must be a single affine flat of codimension d. It must be used in full and cannot split into two nonempty leaves. Its path uses d independent equations. Write the flat as x₀+D. Every admissible root parity has a nonzero coefficient vector in the annihilator of D, which has dimension d. Thus at most 2^d−1 candidates survive. At depth two this is three regardless of p. If the support is not flat, no plan exists. Four points 0000,0001,0010,0100 have the right size on four bits, but their affine span has dimension three. The size test alone misses this.

## 3 · Constructing the root from compact data

Suppose a disjoint partition of the cube into affine regions with constant allowed sets is given. For a proposed pair P on side b, any region x₀+D denying both labels must lie entirely on side 1−b. For a root q(x)=u·x this requires exactly

$$u\cdot x_0=1-b,\qquad u\cdot v=0\quad(v\text{ in a basis of }D).$$

Stack the equations from both sides. An inconsistent system rules out the proposed assignment. For a consistent system with f free variables at most 2^f roots remain, ignoring the zero root if unnecessary. Intersect every region with each candidate half. On the surviving slices apply the same equations to a child parity with optional complement, forcing it only when exactly one proposed answer is allowed. A slice denying both rejects that choice. The resulting test is exact because it enforces every required row. On nonconstant domains full-cube nonzero roots suffice as an extra dummy question when the problem needs fewer than two levels.

This is conventional binary linear algebra directed by failed coverage. It charges for the supplied cell description and may still leave exponentially many candidates. The compact solver uses all label pairs. A later specialised check uses the threshold corollary first.

## 4 · An exact depth law for optional answers

Let k≥2, p=k+2, with independent bits a,c and a tail x of k bits. Write v for the all-ones tail. Choose any set H of tails. Outputs are 0,1 and ★. The rules are

| Situation | Allowed answer |
|---|---|
| a=0 | x₁ |
| a=1, c=0 | 0 |
| a=c=1, x in H | 1 if x=v, otherwise 0 |
| a=c=1, x outside H | The same default or ★ |

Define t(H) as the smallest codimension in the tail cube of an affine subspace through v disjoint from H. Put t(H)=k if v is blocked. The convention also gives k when only the singleton through v is possible.

**Theorem.** With only two answer names, optimal parity depth is p for every H. With all three it is exactly

$$ D(H)=2+t(H). $$

*Lower bound.* Both 0 and 1 occur as forced answers, so a two-label plan must use that pair. The number of ones with the default choice is 2^k+1, odd. A tree of depth below p gives an even count for every output by §2. Asking every input suffices.

In any tree of depth below p, the exceptional input (1,1,v) must therefore return ★. This is the only row where returning ★ could change the count of ones. In particular v cannot be blocked. The leaf of that input is an affine flat contained entirely within a=c=1, and its tail projection contains v and avoids H. It has dimension at least p−D and at most k−t(H), giving D≥2+t(H). If depth p is required the same inequality holds trivially.

*Upper bound.* When v is blocked, read everything. Otherwise ask a, and if zero ask x₁. When a=1 ask c, returning 0 if c=0. In the remaining case take a largest permissible flat through v. Test its t(H) defining parity equations. Return ★ on the flat and 0 after any failed equation. Every failed test excludes v, making 0 legal. The equations exist by the definition of codimension. This is a constructive upper bound given the flat. Finding a largest one is a separate optimisation.

**Consequences.**

- H empty gives depth two. The third option is permitted on exactly a quarter of the cube. Its only possible roots by §2 are a, c and a+c. Root c fails on c=0, where the required value is (1+a)x₁. Root a+c fails on its one side for the same reason. This function is not affine as its four values in a,x₁ have odd sum. Thus the only successful root, up to complementation, is a. All claims survive invertible linear changes of coordinates, though supports and physical read counts change.
- Removing ★ at v alone forces depth p. Removing ★ at any one other tail gives depth three because a single parity can distinguish that tail from v. The number of permissions removed is identical.
- More generally, a global frequency obstruction can force a particular answer at a particular point. Only then does the local task of finding a large legal region around that point give the matching depth law here. In an arbitrary task other branches might cost more.

## 5 · Graph colouring and the cost of finding the region

If v is unblocked, translating the forbidden set gives the nonzero vectors H+v. The least codimension of a linear subspace avoiding them is the established binary matroid critical number, allowing unused ambient directions. This is also the minimum number of linear measurements jointly nonzero on every forbidden difference.

For any simple graph G on k vertices put a blocked tail at v+eᵢ+eⱼ for each edge ij. A t-row binary matrix M keeps v separated from every blocked tail exactly when columns i and j differ on every edge. Its columns are a proper colouring in at most 2^t colours. Conversely any colouring with at most 2^t colours supplies such columns by distinct binary codes. Redundant rows can be removed. Therefore

$$ D(H_G)=2+\lceil\log_2\chi(G)\rceil . $$

For example a five-cycle needs three colours and gives depth four, while a complete graph on five vertices gives depth five. The colouring equivalence for critical number is standard. The project-specific step here is the exact relation between allowed-answer choices and depth in §4. This construction imports a real optimisation problem into the choice of questions. It gives no fast general colouring method. Neither the graph cases nor the proof were autonomous discoveries by the tree engine. No priority claim is made.
