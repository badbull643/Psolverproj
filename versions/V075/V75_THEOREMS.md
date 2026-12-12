# V75 · Which choices can be forced before a question is chosen?

Internal proofs · 12 December 2026 · [Results](V75_RESEARCH_REPORT.md) · [Sources and limits](TRANSFER_REVIEW.md)

## 1 · Three different kinds of support

An input x ranges over all p-bit vectors, p≥2. Each row has a nonempty allowed set A(x) of output names. A question asks the parity of a chosen subset of bits. A deterministic tree of depth at most two must always give an allowed output. Questions can be complemented by interchanging children. A decision is forced at x if some plan exists and every such plan gives the same output there.

A leaf is the solution set of at most two affine binary equations. Its size is a multiple of L=2^(p−2). A shorter plan can always be refined on the full cube to four affine quarters of size L by inserting independent questions and keeping the old answers. This also handles a dependent second question, whose value is constant in its branch. The problem has three successive relaxations.

1. Assign a label per row, requiring every total to be a multiple of L.
2. Partition the cube into four affine quarters, each with a legal label. Allow repeated labels.
3. Require the quarters to be the leaves of one two-level tree.

At each stage the support of a row is the set of labels it receives in at least one admissible solution. These sets shrink from 1 to 3. They are empty on infeasible tasks. A singleton on a previously ambiguous row is the discovery of interest. The global frequency argument requires the whole cube. An arbitrary sample or a variable cost per observation changes the problem.

## 2 · An exact frequency test

Enumerate vectors c with nonnegative entries cᵢ divisible by L and sum 4L. For m labels there are binomial(m+3,3) vectors. Given a set S of labels write h(S) for the number of rows with A(x) contained in S, and c(S) for their total capacity.

**Feasibility.** Exactly the vectors satisfying h(S)≤c(S) for every S admit a row assignment. Necessity follows by counting. For sufficiency make cᵢ slots of label i. Every set of rows has all its possible labels in a set S, the union of its options. Its size is at most h(S)≤c(S), which is the number of adjacent slots. Hall's matching theorem gives the assignment. Empty and full S need no test for the supplied rows.

**Support.** For a feasible vector, i in A(x) is possible at x exactly when there is no tight set S with i in S, A(x) extending outside S and h(S)=c(S). To see this, reserve one slot of i for x and delete x. The left-hand side drops by one when A(x) is contained in S. The right-hand side drops by one when i belongs to S. The only new violation is the one stated. Take the union of supports over feasible vectors. Taking the intersection instead would silently enforce a preferred allocation.

Individual lower and upper bounds correspond to singletons and their complements. In the interval arm the same reservation check is applied only to these sets. A maximum-flow comparison groups identical row types, connecting each type to its allowed labels. A used edge is possible. An unused type-to-label edge is possible exactly when a residual path leads from that label back to that type, since a change between two flows with the same marginals decomposes into cycles. Each row of a type is interchangeable. This is established cardinality filtering, applied here with a union of quota vectors.

**Recorded example.** In mixed_cells_4_0 rename labels in centre order. The input integers 0 through 15 must be assigned to a nearest centre among 2,6,10,14. The only ties are 4,8,12. The permitted totals are multiples of four and each centre is needed but has fewer than eight eligible inputs. Thus each must receive four. Inputs 0 through 3 fill the first centre. All of 0 through 7 can go only to the first two centres. Those eight rows exhaust their capacity, so 8 must go to the third centre. The individual interval test misses this last deduction. Input 12 goes to the fourth. No exceptional input was identified in advance.

## 3 · A local geometric certificate

For a candidate label i let B be the inputs denying it. To use i at x, some affine quarter through x must avoid B. Fix one root parity u≠0 and let H be its half containing x. Such a quarter within H exists if and only if x lies outside the affine span of B∩H, using the empty span for an empty set.

Indeed any valid second question isolates x from all denied rows in the half. An affine function constant on those rows is constant on their affine span. Conversely, if x is outside that span, augment each vector with a final one and separate x from the linear span of the augmented denied rows by a binary linear functional. With no denied row choose any independent split in H. This proves equivalence and gives two independent exact implementations of the local test. The condition concerns a single leaf. Its siblings still need to be labelled.

Deleting unsupported row choices is safe. Any actual tree supplies both a frequency assignment and a valid quarter for every choice it uses. Induction preserves it through alternating passes. Each nonterminal pass deletes an option from a finite list. A fixed point alone need not give any tree.

## 4 · When do four affine quarters fit together?

Write an affine quarter as Fᵢ=xᵢ+Dᵢ, and let Uᵢ be its two-dimensional normal space, the set of parities constant on Fᵢ.

**Criterion.** A specified partition into four affine quarters is realisable with those leaves if and only if the four normal spaces have a common nonzero vector.

A first question must be constant on each leaf. Conversely, a nonzero common parity places exactly two quarters in each half by size. Within a half each quarter is a hyperplane and the other quarter is its complement. Either defining parity distinguishing the two works as the second question. This constructs a tree.

**At most three labels.** Even when the specified quarters have no common root, their output function can be implemented at the same depth whenever a label repeats. Choose two quarters carrying the repeated label as defaults. The other two disjoint affine sets can be separated by a parity. Indeed the difference of their origins lies outside the sum of their direction spaces, so a linear functional annihilates that sum and sends the difference to one. The separating parity is constant on each exceptional quarter and sends them to opposite sides. Use one more question per side to recognise that side's exceptional quarter. Everywhere else return the repeated label. Thus the distinction between an affine partition and a tree can affect row support only for an assignment with **four distinct outputs**. With four distinct labels each region is the entire inverse image of one label, so the common-root criterion is necessary for that function.

**Why three bits suffice to describe every failure of the criterion.** Any two of the Uᵢ intersect nontrivially by the separating-functional argument. If their global intersection is zero, take two different planes U,V. Their intersection is a line L and their sum has dimension three. Some third plane W avoids L. Its intersections with U and V supply two different lines, so W is contained in U+V. A fourth plane avoiding L is contained in the same sum for the same reason. One containing L also meets W in a different line, which yields the same conclusion. Thus all normals lie in a single three-dimensional space. Project to the three bits given by a basis of that space. Each quarter projects to an affine line of two points and is its full inverse image. The four lines partition the eight points with no common root. Conversely the inverse image of any such matching under a rank-three linear map has the same obstruction. This gives an exact finite enumeration in every tested dimension. The argument uses elementary subspace geometry. No originality claim is made.

On eight points there are 105 matchings. Seven have three common nonzero roots, 42 have one and 56 have none. To count them, for a specified root split the two halves independently into two pairs in 3×3 ways. Two distinct common roots force the partition into cosets of a line and then give three roots. There are seven such lines. Hence 7×9−7×3=42 have just one. Exhaustive checking confirms the counts.

## 5 · One decision that counting and leaf feasibility both miss

| Input xyz | Allowed labels |
|---|---|
| 000 | A or B |
| 001 | B |
| 010 | C |
| 011 | A or B |
| 100 | A |
| 101 | C |
| 110 | D |
| 111 | D |

Every label must be used twice. Either order for the ties works numerically. In both orders every pair of rows is an affine line, so even an actual partition into legal quarters fails to force the choice.

If 000 receives A and 011 receives B, the pair differences in order A,B,C,D are 100,010,111,001. They span three dimensions. A common nonzero parity annihilating them is impossible. Swap the ties and the differences become 111,001,111,001. Their annihilator has just one nonzero vector, 110. Ask x XOR y. On reply zero, x distinguishes B from D. On reply one, A is 011 and 100, C is 010 and 101. A working second question is x XOR z, giving one on A and zero on C. Hence 000 must receive B and 011 must receive A. [Try the interactive version](V75_Choice_Lab.html).

## 6 · Computing every supported output directly

For a root half H let Mᵢ be the bitset of all oriented second questions whose zero side in H permits i everywhere. Include both constant questions. The oriented question h can put i at its zero side and some label at its one side exactly when h is in Mᵢ and its complement is in the union of the Mⱼ. Keep those tests. Reject the root if either half has no retained test. For each surviving root, x in H supports i when a retained test for i returns zero there. Union across roots. This is exact because two valid children can be combined independently under the same root. The chosen orientation covers both branches. This method is implemented in all_support.py and checked against explicit enumeration.

The local version can forget that a single root must work across the two halves. The full version makes that shared decision explicit. Consequently an explanation that fixes most labels can be both less decisive and more expensive than directly retaining all compatible witnesses.
