# The Shape of a Problem · V31
## How freedom in the answer changes the information a proof needs
11 December 2026 · Internal mathematical and computational checkpoint

**Result.** For two quadratic bounds on all of real space, we can calculate exactly how many linear measurements suffice to return any answer between the bounds. The formula also applies to arbitrary decoders and to smooth observations with independent first derivatives at the origin. With rational inputs, an exact algorithm constructs optimal rational measurements by eliminating one direction at a time.

**What changed from V30.** V30 recovered quantities whose variation was forced. Here the solver can choose any intermediate answer. In eight pairs of tasks, neither of the two measurements chosen in isolation served both tasks, yet a third measurement served both. An elementary shortcut looked perfect on a small exhaustive collection and failed under a change of coordinates.

## 1. A reason to keep choices open

For all real x,y, choose two numbers u and v satisfying

    −x²−2xy ≤ u ≤ x²+y²
    −x²+2xy ≤ v ≤ x²+y².

The individual solver chose x−y for the first task and x+y for the second. Each works alone, using half the square of its measurement. Keeping x−y fixed at zero leaves the second lower bound unbounded above along x=y. Keeping x+y fixed at zero similarly defeats the first task.

Instead observe y alone and take **u=v=y²**. The lower gaps become (x+y)² and (x−y)². Both upper gaps are x². Zero observations cannot suffice since each lower bound is unbounded above. This is the pair small_1_23 and small_7_23 in the exploratory study.

Each first answer used the minimum possible number of measurements. The two choices together used twice the necessary number. This exposes an obligation at the level of proof construction. Before committing to a local optimum, ask which alternatives could also satisfy another obligation. The next sections derive the space of those alternatives directly.

## 2. A general information criterion

A hidden state x permits a real answer between L(x) and U(x). An observation z admits a decoder exactly when

    z(x)=z(y) implies L(x) ≤ U(y) for every ordered pair x,y.

Necessity follows from the common answer. For sufficiency, take the supremum of L on each nonempty fibre. It is finite because any one U on the fibre bounds it, and it lies below every such U. For several answer components with separate bounds, impose the criterion on each component with the same observation. Coupled answer constraints can require higher-order compatibility, as in V30.

This criterion says exactly which pairs must be distinguished. Widening the intervals removes constraints. The amount of widening alone gives an incomplete description. For any δ>0 the requirement x²≤w≤x²+δ on the real line still forces at least one measurement. Conversely x²−y²≤w≤x²+y² permits w=x². The bounds meet along a whole line and still allow us to discard y.

## 3. Exact dimension for a quadratic sandwich

Let A and B be real symmetric n by n matrices. Write A≼B when B−A is positive semidefinite. We require, for every x in real n-space,

    xᵀAx ≤ w(Mx) ≤ xᵀBx.

M is a fixed linear observation and w can be any function. The cost is rank M, counting exact real scalars. If A≼B fails, even the full state cannot satisfy the problem. Let p(A) count strictly positive eigenvalues and q(B) strictly negative ones, with multiplicity.

**Theorem.** For A≼B the minimum observation dimension is

    r = p(A) + q(B) = min {rank C : A≼C≼B}.

A quadratic decoder attains this even when competitors are unrestricted functions. The assertion concerns measurement dimension. Computing a dense linear measurement may read all variables.

### Proof, first step. Recovering an intermediate form

Use coordinates (s,t) with s the independent observations and t hidden. The lower form is sᵀPs+2sᵀRt+tᵀHt. A feasible decoder implies a finite supremum over t for every s. Thus H≼0 and R annihilates ker H, as otherwise some line makes the expression unbounded above. Completing the square gives the supremum

    sᵀ(P−R H† Rᵀ)s,

where † denotes the Moore–Penrose inverse. This form lies below every upper bound on the same fibre. Pulled back to x it gives C between A and B with rank at most rank M. Conversely, a rank-r symmetric C admits a congruence decomposition C=Mᵀ diag(d) M with r rows. Return the weighted sum of squares of those observations. Hence the two minimisation problems agree.

### Proof, second step. Counting unavoidable directions

Any intermediate C is positive definite on every subspace where A is positive definite, and negative definite wherever B is negative definite. By inertia, p(C)≥p(A) and q(C)≥q(B). Their sum bounds rank below.

First take D=B−A positive definite. Change coordinates by congruence so D becomes I and A becomes diagonal with entries aᵢ. Then B has entries aᵢ+1. For C take the element of each interval [aᵢ,aᵢ+1] nearest zero. The surviving entries consist exactly of the forced positive and forced negative directions. Congruence preserves rank and inertia.

For singular D replace B by B+εI. For all sufficiently small ε>0, q(B+εI)=q(B). The constructed matrices lie in the bounded closed interval from A to B+I for ε≤1. Take a convergent subsequence as ε decreases to zero. Its limit satisfies both original bounds and has rank at most r because all minors of size r+1 vanish. The lower bound gives equality. This proof establishes existence without requiring a numerical limit in the solver.

### Local transfer to smooth observations and nonlinear bounds

Suppose z is continuously differentiable near zero with derivative of full row rank m there. For vectors a,b with Dz(0)a=Dz(0)b, the implicit function theorem provides a curve y(t)=tb+o(t) satisfying z(y(t))=z(ta). Indeed use local coordinates consisting of z and complementary linear coordinates, setting the latter equal to those of tb. The linearised equality gives the stated derivative. The fibre criterion applied to ta,y(t), divided by t², yields aᵀAa≤bᵀBb. Therefore the derivative itself passes the linear test and m≥r.

The same argument applies at a contact point for twice differentiable lower and upper functions with common value and both gradients zero. Use half their Hessians for A,B. This supplies a local lower bound. It need not supply a global decoder. For example x⁴ as both bounds has zero Hessian at zero yet requires information away from zero. The full-row-rank assumption matters. Allowing singular nonlinear measurements permits simply reporting xᵀCx, whose derivative vanishes at zero. Neither a restriction on arbitrary encodings nor a computational lower bound follows.

### Approximate answers

If a fixed additive error ε≥0 is allowed on both inequalities throughout real space, the linear minimum remains r. For any Mx=My, apply compatibility at tx,ty, divide by t² and let t grow. This recovers the original inequality. On a bounded ball, the situation changes. On the unit ball a zero-measurement answer for x² in one dimension becomes possible at ε=1/2, by returning 1/2. For relative widening by ε‖x‖² the theorem applies directly to A−εI and B+εI. Thus rank changes at explicitly computable spectral thresholds.

## 4. Constructing an optimal answer with rational arithmetic

The exact solver begins at C=A. Its recursive question is which direction can be made invisible while preserving C≼C'≼B. Set D=B−C. Seek v with y=Cv nonzero, y in the range of D, and

    vᵀCv + yᵀD†y ≤ 0.

Since y is nonzero in the range, vᵀCv<0. Update

    C' = C + yyᵀ/(−vᵀCv).

The update annihilates v and preserves the old kernel. Its rank is exactly one, so the rank of C decreases by exactly one. The rank-one domination test yyᵀ≼aD is equivalent for a>0 to y in the range of D and yᵀD†y≤a. To see this, test first on ker D, then whiten D on its range and use the sole nonzero eigenvalue of an outer product. Thus C' stays in the interval.

**Why there is always a next step.** The chosen update cannot increase the positive inertia. In a basis starting with v and extended inside the C-orthogonal complement of v, it replaces one negative diagonal block by zero. The positive inertia stays p(A). Apply the theorem to [C,B]. If rank C>r, there exists an intermediate H of rank r. Choose v in ker H outside ker C. Writing E=H−C gives Ev=−Cv and vᵀEv>0. By Cauchy–Schwarz for E,

    (Ev)(Ev)ᵀ/(vᵀEv) ≼ E ≼ D.

This is precisely the required update condition. Every successful step leaves the same target rank. No backtracking is necessary in the single-answer setting.

For rational matrices compute a rational basis V for the restriction Cv in range D. Solve DZ=CV exactly, setting free variables to zero. Diagonalise VᵀCV+(CV)ᵀZ by rational congruence. A negative pivot supplies v. If there is no negative pivot, a null direction with CV nonzero is required and exists by the preceding proof. The choice of Z in the null directions of D has no effect. The final rational congruence gives both M and the decoder coefficients. The proof yields a rational optimum for rational data, including singular gaps. It does not control intermediate coefficient growth.

## 5. Frozen primary experiment

The solver received only A and B. Five named examples include an infeasible control, exact indefinite equality, a blind solution and two coupled or rotated forms. We then used all 146 ordered pairs satisfying A≼B among two-dimensional symmetric matrices with entries −1,0,1. Finally we generated 48 seeded dense systems in dimensions 3,4,6,8 using positive definite and singular differences. The named examples can overlap the exhaustive family. Counts below are run records.

| Stratum | Feasible / total | Strictly lower rank than best of A, B and midpoint | Fewer measurements than coordinate selection | Exact elimination steps |
|---|---:|---:|---:|---:|
| Named | 4/5 | 1 | 1/4 | 3 |
| Exhaustive two-dimensional | 146/146 | 28 | 36/146 | 74 |
| Dense | 48/48 | 41 | 25/36 tested | 92 |

In 37 feasible records the optimal response was constant zero. The three simple choices used 122 additional dimensions in total compared with the optimum, summed separately per input. The coordinate procedure enumerated subsets through dimension six until a sufficient one was found. It tested 1,369 masks including the infeasible case. The independent verifier checked the winning subset and all subsets of size one less whenever the inertia lower bound allowed a smaller answer. Monotonicity covers still smaller sizes.

**Singular control.** In the coupled case the forms are 2xy−y² and 2xy+y². Both have one positive and one negative eigenvalue. Two measurements are necessary. Agreement of the bounds along the x-axis alone might suggest one may discard that axis. At y=1, changing x moves both bounds without limit. The interaction term survives the zero-gap direction.

| Method | Named ms | Exhaustive ms | Dense ms | Output |
|---|---:|---:|---:|---|
| Exact inertia | 3.07 | 92.54 | 369.61 | Minimum dimension |
| Exact recursive construction | 9.68 | 244.35 | 1,389.22 | Rational measurement and decoder |
| Generalised spectral clipping | 1.05 | 22.16 | 77.26 | Approximate matrix on 2, 47 and 24 positive-gap cases |
| Exact coordinate enumeration | 11.98 | 297.91 | 6,098.99 | Coordinate choice through dimension six |

Sums of case medians over three rotations. The spectral comparator includes a rational definiteness screen on the timed applicable cases. All 73 applicable numerical ranks agreed, with bound violations below the specified 10⁻⁷ check tolerance. Rejected singular screens are outside those subtotals. The numerical row and coordinate row cover different subsets. Conventional spectral clipping is fast where applicable. No general advantage over it is claimed. Simple endpoint ranks were recorded outside the arm times. Exact construction includes reconstruction and replay. Primary elapsed time 26.43 seconds, process peak RSS 82,612 KiB. The largest recorded numerator or denominator among final matrix and measurement entries was 209 bits. Peak intermediate sizes were unmeasured. The method uses up to n dense elimination steps, each involving several matrix solves and congruences. These are roughly cubic in dimension per step in ordinary arithmetic, with additional rational bit cost. Imports, generation, manual interpretation and separate verification are excluded from arm timing.

The initial audit used characteristic polynomials and Descartes sign changes for inertia. All roots are real by symmetry, so the sign changes for the polynomial and its reflection give exact counts after zeros are removed. It verified every intermediate update, rational reconstruction, rank and matrix order, using 1.66 seconds. This is independent checking code within SymPy. It is not external peer review.

## 6. Sharing freedom across answers

After seeing the primary results we froze a joint experiment. For several pairs Aᵢ,Bᵢ, a hidden subspace H must permit each ordered pair x,y=x+v with v in H. Put Dᵢ=Bᵢ−Aᵢ. The difference between the upper at y and lower at x is

    xᵀDᵢx + 2xᵀBᵢv + vᵀBᵢv.

Minimising over x yields the exact simultaneous test

    Bᵢv ∈ range Dᵢ,     vᵀ(Bᵢ−BᵢDᵢ†Bᵢ)v ≥ 0

for every i and every v in H. If the range condition fails, movement along the nullspace makes the difference unbounded below. Otherwise complete the square. The minimum number of measurements is n minus the maximum dimension of a subspace satisfying these restrictions jointly. This supplies a common object to construct from the separate freedom sets.

In two dimensions parameterise a hidden line by (1,t) and separately (0,1). Linear equalities and quadratic inequalities change truth only at their roots. Evaluate every real boundary, one point from each open interval and the vertical direction. If two individually rank-one tasks admit a common hidden line, one measurement perpendicular to it suffices. Otherwise they need two.

All 68 individually rank-one systems of the exhaustive family yielded 2,278 unordered pairs. The exact procedure found **698** admitting a single shared measurement. The remaining **1,580** require both dimensions.

| Choice of shared information | Pairs served by one measurement |
|---|---:|
| Original coordinate axes | 240 |
| Reuse the first primary answer, in enumeration order | 625 |
| Reuse either primary answer | 690 |
| Full projective direction search | 698 |
| Four small integer directions | 698 |

The full procedure included all comparisons in one 6.74-second pass, with common preprocessing across pairs. It evaluated 48 direction representatives per individual task. An independent principal-minor check of the three-variable comparison form used 40 direction representatives and verified every pair and reuse decision. It also performed the recoding below in a combined 0.67 seconds. No isolated timing claim for the grid shortcut.

**Deliberate stress test after the grid matched.** Replace x by Tz, with rows of T equal to (2,3) and (3,5). This is an invertible integer change of coordinates with determinant 1. Hidden directions transport by T, so the exact count stays 698. Reusing the same four integer directions in the new coordinates served only **6** pairs. A basis-dependent heuristic can look complete on an exhaustive finite collection. A change of representation can remove nearly all of that apparent success. The transformed comparison was chosen after the original result and is a counterexample to robustness, not an estimate across random changes.

## 7. Historical connection, precedents and limits

The current use of slack means the pointwise difference between admissible output bounds. The nested V8 historical sources Quantitative_Interface_Research/sources/N100_SYNTHESIS.md and N129_RESEARCH_CHARTER.md describe upper feasibility slack as the largest allowed increase in recovery budget k for which collective avoiding cost G stays finite. The historical conjecture asks for superpolynomial collective work at fixed budget with stronger-budget feasibility, constant protected mass, polynomial description and the stipulated ordinary and individual optima. In that setting increasing the recovery budget tightens avoidance. Here widening an answer interval relaxes compatibility. Both studies track which perturbations preserve a barrier. A circuit lower bound would require a separate reduction. The original conjecture stays open.

The tools here include classical inertia, simultaneous congruence, Schur complements and positive rank-one updates. Related material includes [Boyd and Vandenberghe on convex optimisation](https://web.stanford.edu/~boyd/cvxbook/bv_cvxslides.pdf), [extremal ranks of symmetric matrix expressions](https://epubs.siam.org/doi/10.1137/S0895479802415545), and [work on sets of positive operators](https://epubs.siam.org/doi/10.1137/0611014). The proofs above give the assumptions and claims used in this project. Publication priority is unassessed.

V31 takes quadratic bounds as the input language and measures linear or locally regular information. The solver was supplied that choice. The general transfer question is whether a failed distinguishing obligation can itself identify which transformations of the hidden state may safely be ignored. For nonlinear tasks such transformations may depend on the state, and compatible local freedoms need not assemble into a single global observation. The next checkpoint should challenge that step on multiple domains. The human pilot and controlled model evaluation are pending. Last full public olympiad transfer was V29.
