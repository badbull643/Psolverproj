# The Shape of a Problem · V29
## What should we measure to construct a witness?

An observer knows that x lies in a box. A hidden state can admit many correct answers. Which combination of its coordinates should the observer measure to be able to return one? V28 worked with lists of good and bad observations. Here the input is a quantified system of affine inequalities over a continuum. The algorithm derives both the observation and a rule for constructing answers.

**Result.** In eight of 42 designed systems, a single derived linear measurement sufficed where reading individual coordinates required between two and six. In six other systems every single linear measurement fails, even with an arbitrary nonlinear decoder. Seven systems fail with full information. This is about dimension in an exact real observation model. Computing a weighted sum can require reading many coordinates. No time or bit savings follow from dimension alone.

## 1. A worked discovery

In generated7_1 the input specifies two real outputs. Each has two lower bounds and one upper bound. The explicit coefficients are in inputs.json, with no measurement, witness, labelled examples or solution formula. For all x in the seven-dimensional unit box centred at zero, the program found the measurement

    z = x₁ + x₂ + x₃ − x₄/2 − x₅ − x₇.

A valid simultaneous answer is

    w₁ = 19/2 + z,       w₂ = 19/2 − z.

The same measured quantity appears with opposite signs in the answers. The four lower-to-upper comparisons independently permit slopes, and the construction makes them agree up to sign and scale. The following table gives a direct way to check the answer. Each pair denotes an affine coefficient vector followed by a constant.

| Output | Lower bounds | Upper bound |
|---|---|---|
| 1 | (−2,0,1,−2,−1,2,2), −2 and (2,−2,1,2,−2,1,2), −2 | (1,1,−2,−2,−1,−2,−2), 17 |
| 2 | (0,2,1,1,1,1,2), 1 and (0,−2,−2,0,2,2,−2), 0 | (−2,−1,−1,2,−1,0,1), 14 |

Subtract the proposed slope from each lower slope, sum absolute differences and add the lower constant. The four required intercepts are 17/2, 19/2, 19/2, 19/2. For the upper bounds subtract the corresponding absolute differences from the upper constants. Each allows at least 19/2. The coordinate audit confirms that every selection of at most five raw coordinates fails. The observation direction came from a feasibility search after the first experiment. It was absent from the input.

## 2. From a quantified goal to a problem about subspaces

Let X=[−1,1]^n. For each output component the problem supplies nonempty finite lower and upper lists. We seek a single matrix M and functions w of Mx such that, for every x in X,

    aᵢ·x + cᵢ ≤ w(Mx) ≤ bⱼ·x + dⱼ     for all i,j.

The functions may differ by output component. Use all lower-upper pairs within each component. No constraints couple the outputs except the common observation. Let S be the row space of M.

**Characterisation.** For each pair (a,c,b,d) form the convex set

    K = {p : ‖a−p‖₁ + ‖b−p‖₁ ≤ d−c}.

An observation works exactly when S intersects every K. Thus the minimum number of real linear measurements equals the minimum rank of a matrix obtained by choosing one row from each K. The witness decoder can be chosen piecewise affine. The claim includes arbitrary decoders in the necessity direction.

**Proof of necessity.** Two states x,y with Mx=My must admit the same answer. Consequently a·x−b·y ≤ d−c. Maximise the left side over X² subject to M(x−y)=0. Introduce a multiplier λ for this equality and set p=Mᵀλ. The unrestricted box maximum after subtracting p·(x−y) is ‖a−p‖₁+‖b−p‖₁ by choosing signs. Linear programming strong duality gives equality of the constrained maximum and the minimum of this expression over S. The primal is feasible at zero and compact, and the optimum is attained. Each pair may pick its own multiplier.

**Proof of sufficiency and reconstruction.** For each pair choose a permitted p and define the affine function

    hᵢⱼ(x) = p·x + cᵢ + ‖aᵢ−p‖₁.

It lies above lower bound i by the box bound. Membership in K places it below upper bound j. Its value is available from Mx. Now form

    w(Mx) = maxᵢ minⱼ hᵢⱼ(x).

The inner minimum still dominates lower i and is bounded by every upper. The outer maximum satisfies all bounds. Stacking the chosen rows and keeping a basis proves the rank statement. The construction allows different intermediate witnesses to cooperate. Demanding a single common affine formula for all pairs can be stronger than necessary.

**Concrete limit of affine answers.** With full observation of (x,y) in the square, use lower bounds x+y−1 and −x−y−1 and upper bounds 1+x−y and 1−x+y. The maximum lower bound works by |x+y|+|x−y|≤2. At the four corners the answer is forced to equal xy. An affine function would have equal sums on the two diagonals, contradicted by 2 and −2. This example explains the min and max steps in the proof.

**Beyond boxes.** For a nonempty compact convex domain C replace the two norms by the support functions h_C(a−p)+h_C(p−b). Translate to the affine hull and choose x=y in its relative interior to obtain strong duality with the equality constraint. Equivalently the attainable differences and objective values form a compact convex image, with zero in the relative interior of M(C−C), so a supporting affine upper bound exists there. Use c+h_C(a−p) as intercept. For a centred Euclidean ball the support function is the Euclidean norm. A general nonconvex replacement can change the answer because convexification introduces new pairs in an observation fibre. These extensions are mathematical derivations. Only boxes were executed.

## 3. Exact coordinate discovery

If J is the set of observed coordinates, minimise the pair loss coordinate by coordinate. For k in J any value between aₖ and bₖ attains |aₖ−bₖ|. For hidden k the slope must be zero and the loss is |aₖ|+|bₖ|. Thus observing k buys the pair exactly

    gₖ = |aₖ|+|bₖ|−|aₖ−bₖ|.

Opposite signs give zero. Equal signs give twice the smaller magnitude. All pairs demand that the sum of gains on J reach c−d+‖a‖₁+‖b‖₁. These are simultaneous weighted covering inequalities generated directly from the goal. A failed pair also produces two incompatible states. Choose equal visible signs maximising (a−b)·x and independent hidden signs maximising a·x and −b·y. Both states are corners. This proves that a corner audit covers the continuum.

The feasible Boolean predicate on coordinate sets is increasing. Its inclusion-minimal masks give the unique irredundant positive DNF, one conjunction per mask. Indeed every true mask contains a minimal one, and each minimal mask forces its own term. No claim of minimum arbitrary Boolean circuit size follows.

## 4. Frozen primary experiment

Six hand-selected cases and 36 seeded variants in dimensions 3, 5 and 7. Some upper constants were constructed relative to full-information feasibility, so the sample deliberately controls slack. Cases are correlated. Inputs are preformalised arrays representing quantified inequalities. The generated tasks combine one or two outputs and up to three bounds on each side. All coordinate arms output the same full list of minimal sufficient masks. The vertex method groups corners by their visible coordinates. Endpoint elimination directly evaluates worst cases. The gain methods derive the weighted constraints first. All methods except full enumeration skip supersets of known sufficient masks.

| Method | Mask tests | Sum of case median ms |
|---|---:|---:|
| Vertex grouping | 1,231 | 23.31 |
| Conventional endpoint elimination | 1,231 | 3.47 |
| Gain constraints, full enumeration | 2,076 | 5.81 |
| Gain constraints, skipping supersets | 1,231 | 2.96 |

Three cyclic runs. Primary process 0.286 s, peak RSS 46,728 KiB. Timings include mask generation and reduction. They exclude imports, manual formalisation, independent audit and reporting. The small difference between the two fastest methods does not establish a runtime advantage. Each is an implementation of the same exact worst-case elimination. A corner method can require 2^n states per mask. Gain elimination costs O(nP) per mask with P pairs and a possible exponential number of masks. The audit independently generated incompatible pairs of corners and checked every one of 2,076 masks as a hitting-set problem.

**Failed construction rule.** For full-information feasible systems, taking p=a, p=b or the coordinatewise median of 0,a,b produces feasible rows. We compared their matrix ranks using SymPy, with 44.66 ms aggregate median time for all three together. The midpoint task has lower x,y and upper x+2,y+2. A constant 1 works, yet all three rules give rank two. In generated7_1 the ranks were four, two and four. Choosing a convenient slope independently for each obligation can waste measurements. This prompted a second experiment.

## 5. Exploratory joint construction

First check each K for emptiness via ‖a−b‖₁>d−c. Then discard pairs allowing zero as those work from any observation. If nothing remains, use zero measurements. For each of m remaining pairs try to place pⱼ on one common line. For fixed signs sⱼ seek a vector v and scalars tⱼ≥1 satisfying

    ‖tⱼaⱼ−sⱼv‖₁ + ‖tⱼbⱼ−sⱼv‖₁ ≤ tⱼ(dⱼ−cⱼ).

These are linear constraints with auxiliary variables for absolute values. A solution gives pⱼ=sⱼv/tⱼ. Conversely if pⱼ=αⱼv₀ with nonzero αⱼ, scale v₀ by the largest |αⱼ|, take each t as that scale divided by |αⱼ|, and use the signs of α. Fixing the first sign positive loses nothing by reversing v. Thus 2^(m−1) orientations suffice. Each failed orientation uses nonnegative multipliers combining the constraints into 0≤−1 up to positive scale. Unknown is retained if rational recovery fails.

| Classification | Cases |
|---|---:|
| Impossible with complete information | 7 |
| Constant witness available | 16 |
| Minimum linear dimension one | 13 |
| Minimum dimension at least two | 6 |

In eight of the thirteen rank-one cases the minimum coordinate cardinality exceeded one. The other five could use a single raw coordinate. The six higher-dimensional cases have upper bounds from the recorded feasible masks and slope ranks. Their precise optima above one were outside the experiment. The separate-output control forces two independent exact linear values, hence its optimum is two.

The follow-up used 21.53 seconds across 42 cases, one pass including solver and rational verification. One generated case exhausted 2,048 orientations. There were 13 positive and 2,161 negative LP certificates. Each orientation uses n+m(2n+1) variables and m(4n+2) inequality rows, stored densely for the solver. Expression construction uses at most P affine functions, then within-output minima and maxima. Observation count ignores measurement precision and implementation cost. HiGHS supplied numerical suggestions. Fraction arithmetic verified every accepted conclusion. The separate checker initially read the two absolute-value signs in reverse order and stopped. The original checker is preserved as initial_audit.py. After fixing the order the audit checked all cases and certificates in about 3.16 seconds. No solver results were changed. This is internal verification.

## 6. Public transfer

[IMO 2016 Day 1](https://www.imo-official.org/assets/documents/problems/2016/2016_eng.pdf) was selected before lookup. See attempts.md for the frozen pass. The [official shortlist](https://www.imo-official.org/assets/documents/problems/2016/IMO2016SL.pdf) was consulted afterwards. Public familiarity is possible. These are manual proofs, without external grading or a matched causal comparison.

1. The coordinate proof in attempts.md reduces the two angle bisectors to rational functions of the same slope. The final homogeneous determinant was checked by symbolic substitution. The official geometry treatment uses circle arguments. Independent prior exposure cannot be ruled out.
2. The first pass derives the 9-divisibility requirement using a 3×3 residue table. In the frozen text the margin expression 3m²/3 equals m² because m original rows each contain m occurrences of the letter. Both qualifying diagonal families pass through the middle residue cell, and the four line sums count it three extra times. The construction uses the changing block index of the row and the column residue. This is a candidate proof.
3. The first pass covered nonsplit primes only. The repair learned from official N7 uses Ptolemy and induction on vertices. Work modulo an odd prime power p^t. A diagonal whose squared length is divisible by p^t splits the proof. The triangle case follows from Heron's formula as 16S² is divisible by p^(2t) and 2S is integral by shoelace. Suppose no diagonal works. Put vᵢ equal to the valuation of the squared distance from A₁ to Aᵢ. Then v₂≥t>v₃. If vᵢ₋₁>vᵢ for 3≤i≤k−1, apply Ptolemy to A₁,Aᵢ₋₁,Aᵢ,Aᵢ₊₁. The product of diagonals has squared valuation vᵢ plus a diagonal valuation below t. The product of A₁Aᵢ₋₁ and the side AᵢAᵢ₊₁ has strictly higher squared valuation. In their difference the smaller squared valuation persists, since twice the cross product is an integer by squaring Ptolemy and its valuation is the average of the two. This difference is A₁Aᵢ₊₁ times the side Aᵢ₋₁Aᵢ. Hence vᵢ₊₁<vᵢ, contradicting vₖ≥t. This closes the proof after consultation.

## 7. Interpretation and sources

The conceptual move is to turn the residual obligation for every pair of bounds into a set of allowable measurement slopes, then construct a common space meeting those sets. It applies V28's shared-witness principle to the representation itself. The box, affine bounds, observation model and computational search were manually selected. The protocol did not supply per-case observation directions. Standard tools include linear programming duality, support functions, weighted covering and robust optimisation. Related contexts include [adjustability in robust linear optimization](https://link.springer.com/article/10.1007/s10107-023-02049-w) and [optimal recovery](https://www.sciencedirect.com/science/article/abs/pii/S0885064X23000493). No priority claim or general reasoning amplification follows.

The next general question is how a change in the output task changes the best space to measure. V29 has a common subspace because each pair of inequalities admits a linear intermediate bound. Coupled vector constraints, nonlinear observables and soft error tolerances test which parts survive. Keep the previous failures, original open conjectures and pending human and weaker-model experiments intact.
