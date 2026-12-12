# V72 · How much new information can a failure contain?

12 December 2026 · Internal mathematical note · [Report](V72_RESEARCH_REPORT.md) · [Related work](SOURCES.md)

## 1 · The problem and the feedback

A legal situation s has p visible bits x(s) and a set F(s) of forbidden resources. A structural family of outputs is given. An output might be a choice, a perfect matching or a directed path, each specified by resources it uses. It works at s exactly when it uses no member of F(s). A plan only sees the bits. A valid plan must work for **all** legal situations with those bits. There may be many valid outputs. If a finite set of possible outputs has an arbitrary acceptance relation, it can also be treated as a selection problem with one resource per output. That translation can be expensive.

A question computes the XOR of a chosen subset of visible bits. A depth-d plan is a binary tree asking at most d such questions along any path. Later questions can depend on earlier replies. A primitive question uses one bit. Depth and the number of original bits read are different prices.

The verifier is given a proposed leaf, the replies leading to it, and the proposed output. It must produce a legal failing situation or establish that none exists. It does not supply a minimal conflict. In the experiments every hidden binary vector is legal. The visible readings are independent linear forms in that vector. Each rule forbids a set of resources when a conjunction of binary linear equations holds. For every rule affecting the output, add the path equations and solve the resulting system over the two-element field. A consistent system yields a situation. Inconsistency for all relevant rules certifies the leaf. The rank argument below does not require this convenient verifier. The implementation costs do.

## 2 · One question learned directly from rejected answers

Fix two candidate outputs L and R, for replies zero and one respectively. Write q for the unknown coefficient vector. A failure of L at a situation with reading x imposes q·x = 1. A failure of R imposes q·x = 0. If both fail, both requirements apply. Dot products use binary arithmetic.

**Criterion.** One question with these two ordered outputs exists exactly when all the resulting equations are consistent. This follows by checking the two possible branches at every situation. The all-zero question is permitted here and implements a constant. One can also try constants first.

An inconsistent system has a checkable explanation. Combine equations by XOR until all coefficients cancel while the right side equals one. A basis of at most p coefficient vectors plus one dependent equation suffices. Each right side can be checked by evaluating the supplied situation. Such a certificate rules out that ordered pair. To exclude the entire one-question language, do this for every ordered pair after checking constants. The number of outputs can itself be large. Our implemented argument uses at least two structural outputs per problem. For a single possible output, simply check it directly.

A geometric restatement is useful. Take the affine hulls of the readings at which L fails and at which R fails. If both are nonempty, an affine functional separating them exists exactly when these hulls are disjoint. Indeed, write the hulls as a+U and b+V. Disjointness means a+b is outside U+V. Extend a basis of U+V by a+b and define a linear functional zero on the first basis and one on that extra vector. This gives opposite values on the two hulls. Swap the branches if necessary. Disjointness of the raw lists alone is insufficient. The reading at a failure restricts a whole future family of question expressions.

## 3 · A finite budget for genuinely new failures

For each resource e, let f_e(x) equal one when the proposed plan uses e. Let φ_d(x) list all square-free monomials in the p bits of degree at most d, including the constant one. Write

    M(p,d) = sum of binomial(p,i) for i from 0 to min(d,p).

The following is a general linear-algebra argument specialised to failure of a plan. It combines standard polynomial and sequential independence ideas. No claim of originality.

**Lemma.** For a depth-d parity tree, each f_e is linear in φ_d over the binary field.

A path with questions qᵢ and replies bᵢ has indicator given by the product of the factors 1 + qᵢ·x + bᵢ. Each factor is one precisely on agreement. Add the indicators for leaves using e. At most one leaf is reached, so the sum is the desired indicator. Its degree is at most d. On bits, repeated powers reduce to the same bit. The questions on different paths need not agree.

**Theorem.** Suppose every new candidate has depth at most d and satisfies every previously reported situation. Each failed plan gives one new situation. For resource e form the span V_e of φ_d(x(s)) over all legal situations forbidding e. The number of failed candidates is at most

    sum over e of dim(V_e)  ≤  number of resources × M(p,d).

**Proof.** Keep the corresponding span of examples already reported for each resource. At a new failure, pick a forbidden resource used by the current plan. Its use indicator was zero on all previous examples forbidding that resource and is one at the new example. A linear functional vanishing on all previous feature vectors vanishes on their span. The new vector therefore raises the rank for that resource. Charge the failure to that increase. The sum of ranks cannot exceed the displayed budget.

For one question this gives at most p+1 independent failures per resource. For two it gives 1+p+p(p−1)/2. Counting resources rather than complete paths or matchings can be much cheaper. The theorem counts rejected consistent proposals. It does not count every attempt made inside a synthesis routine, the price of finding a witness or the cost of proving that no further failure exists. For simultaneous counterexamples, one rank increase per rejected candidate is guaranteed. The multi-leaf implementation also checked the stronger property for each returned failure in the recorded runs. In the one-question search a rejected constant is a plan. Inconsistent coefficient systems can be discarded without asking the verifier.

**Sharpness for unrestricted consistent proposal order.** Give one always-allowed choice and r other choices. A hidden label determines which one of the r is forbidden. Allow all visible bit strings for every hidden label. For each label in sequence, take all subsets S of at most d positions in increasing size. Propose the corresponding forbidden choice precisely when every bit in S is one, using the safe choice otherwise. Provide as counterexample the visible indicator of S and that label. Earlier subsets for the same label do not contain S, and earlier labels permit this choice. There are r M(p,d) rejections, reaching the rank sum. For d=0 use just the empty subset. This is a worst case for consistent proposals, not a lower bound for a good synthesiser. The always-safe answer could have been proposed first.

## 4 · A reusable set of tests for all plans at once

For each resource, select actual forbidden situations whose degree-d feature vectors span V_e. A tree passes every possible situation if and only if it passes this finite test set. Necessity is immediate. For sufficiency apply the lemma to each e. It is enough to retain only the selected resource denials on these situations, rather than assigning one preferred answer to each row.

**Constructing these tests from compact equations.** Project each nonempty affine trigger onto visible space. Choose one projected point x₀ and independent directions v₁,…,vₖ, retaining a corresponding original situation and hidden directions. Generate points x₀ plus sums of at most d of the directions. These points suffice for that entire trigger. To see this, express an indicator as a polynomial in the k direction coefficients. Substitution of affine forms cannot increase degree. Its values at coefficient vectors of weight at most d determine all degree-≤d coefficients. Evaluate at the empty subset to get the constant, then at each subset subtract the contributions of proper subsets. Hence zero at those points implies zero on the trigger. Merge the resulting sets across triggers by retaining independent feature vectors for each resource.

The construction uses at most M(k,d) points per projected trigger before merging. It does not require enumerating hidden assignments. Solving the remaining strategy search can still be exponential in p, even for shallow plans. A counterexample to unlimited reuse is a two-question tree using a resource exactly when x₁x₂=1. At the three readings 00, 10 and 01 no use occurs. Those readings span the degree-one features on the square. The missing 11 matters at degree two. Any change of grammar requires rechecking the feature bound.

**Beyond parity.** The rank proof needs only a feature map in which each possible use indicator is a linear functional. If elementary tests have degree at most b over the binary field, depth d gives degree at most bd by the same product argument. A larger feature space may erase the saving. Arbitrary problem descriptions need not permit a cheap search for points spanning it.

## 5 · What is the question worth?

Given one depth-d parity policy, simulate each question by reading any needed bits not already known. With free reuse along a path its raw cost is at most the largest union of the supports on a path. Therefore this union cannot be smaller than the optimal primitive depth. A reduction in decision depth alone cannot certify a saving in original readings. A native measurement of parity at a different price would be a different access model.

For the V71 bound fix the all-zero reference. Let τ be the fewest tests whose simultaneous zero replies admit one common answer. For a minimum set J, let h be the maximum optimal primitive depth on the exceptional one-side of each j in J. Take the smallest such h over tied J. Then τ ≤ D ≤ τ+h. Follow zero replies for the lower bound. For the upper bound ask J in order, handing off to a strategy of cost ≤h on the first one, else return the common answer.

Both extremes occur. For the function that is one only at the all-ones vector, τ=1, h=p−1, D=p. The all-ones input needs every bit. For parity of all p bits, τ=p, h=p−1, D=p. The upper bound has slack p−1. Thus it may be arbitrarily loose in additive terms. On nonconstant problems h≤D by restriction and τ≤D, so it is at most twice the actual depth. V72 checks this on full small truth sets separately from the cheaper greedy bound obtained using discovered examples only.
