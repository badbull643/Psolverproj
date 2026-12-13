# Naming discovered objects: investigation and refined proposal (not implemented)

**13 December 2026** · This follows the collaborator's proposal: when the engine discovers an object, it should *name* it, storing it as a defined object (a function, a set, an operation) the way mathematics names a permutation "a bijection σ of a set to itself". Investigation only; the engine is unchanged. The probes used development and exposed laws only.

## 1 · The problem

V102's bottleneck is the last step. The engine finds an object (a bridge curve, a one-variable piece) but can only name it by fitting formulas from a vocabulary.

| Law | Object | What V102 did |
|---|---|---|
| I_16_6 | bridge (needs artanh) | found numerically; no name |
| test_10 | bridge (needs log tan(θ/2)) | found numerically (quality 1.6e-5); no name |
| II_35_21 | one-variable piece (tanh) | measured exactly; no name |
| test_1 | one piece (needs 1/sin²) | measured exactly; no name; two other pieces not measurable |

Naming by fitting is also the time sink: 58–90 s and about 900 fits per object in the probe, with no name found.

## 2 · What mathematics and computer algebra do

1. **A name is a definition, not a label.** Classical special functions are antiderivatives with no elementary form that were given names, and once named they express a wider class of integrals (Wikipedia, *Nonelementary integral*). Closing the elementary functions under integration gives the Liouvillian functions.
2. **Equations as data structures.** The gfun package works on the principle that linear differential equations and recurrences can stand in for their solutions as data structures (Salvy and Zimmermann). D-finite functions are the solutions of linear ODEs with polynomial coefficients; the class includes sin, cos, exp, log, arcsin, arctan and Bessel functions (Salvy, Banyuls 2014).
3. **Guessing from data.** gfun searches data for recurrences, differential equations, algebraic equations and rational forms, and computes the equations of sums, products and substitutions. Guessing means over-constraining the shape of a hypothetical solution with finite data. The reciprocal of a D-finite function is generally not D-finite, which motivates larger classes (Teguia Tabuguia, arXiv:2207.01037), such as D-algebraic functions, which satisfy *polynomial* differential equations (D-algebraic guessing, arXiv:2510.26869).
4. **Concept formation.** HR builds each new concept from one or two old ones with a production rule, and derives the new concept's definition from the old definitions (Colton, Bundy and Walsh, IJCAI 1999).
5. **In the project.** The origins notes name reification (roots → bijections → permutation groups) as the crucial generative operation. V77 lists *name* among the verbs. The engine never used either as a constructive step.

## 3 · Probe results (development and exposed laws; `probe*.py`, logs in this folder)

| Object | Pool name of the object / derivative / inverse | Relation found from the data |
|---|---|---|
| II_35_21 piece (tanh), exact oracle data | none / none / none | **Polynomial relation P(t, g, g′) = 0, relative singular value 1.4e-12** (a Riccati equation). A linear ODE with polynomial coefficients: not exact (1.6e-5), as theory predicts for tanh. |
| test_1 piece | none / none / **the inverse is named exactly** as arcsin of a vocabulary map (6.3e-13) | — |
| Velocity addition bridge (V96 coordinates) | spline-based: relations not identifiable (2e-7, next 6e-7) | **Ladder: exact Möbius recurrence, 1.2e-17** |
| I_16_6 bridge | none at any level (the data cross the bridge's singularity at y′ = 1, so spline methods fail) | **Ladder: exact Möbius recurrence y_{k+1} = (y_k + t)/(1 + t·y_k), 4.0e-17** (the relativistic addition law) |
| test_10 bridge | none at any level | **Ladder:** in the raw angle not exact (5.5e-7); in cos θ, exact Möbius (9.6e-17); in **tan(θ/2), an exact pure scaling (5.8e-16)**, so the bridge is log tan(θ/2) |

**The ladder (web construction).** Fix a₀, a₁ and b₀, and let y₀ = f(a₀, b₀). Then repeat:
- solve f(a₀, b_k) = y_k for b_k;
- set y_{k+1} = f(a₁, b_k).

If f = F(g(a) + h(b)), then φ = F⁻¹ advances by the same constant at every step. So the ladder gives **exact** values of the bridge's inverse on an arithmetic grid, using only oracle equalities and root-finding, with no spline and no family. This is the classical net construction behind the Thomsen and Reidemeister conditions.

**Three lessons:**
1. **Objects found from exact data can be named by a relation they satisfy,** even when no formula in the vocabulary fits.
2. **Approximate objects (splines) are not good enough to identify relations,** and they fail at singularities. Exact constructions (ladders, oracle derivatives) are.
3. **Relation-finding is linear algebra** and took about a second per object, against 60–90 s of failed fitting.

## 4 · Refined proposal: the verb *Name*

**What a named object is.** A typed definition:
- **type:** a function of one or more variables, an operation (binary law), a set (membership test) or a relation;
- **defining property:** an equation from a small closed list, ordered by cost;
- **construction certificate:** the exact data and the nullspace gap that identified it;
- **evaluator:** how to compute it anywhere the definition holds;
- **domain of validity:** where the evaluator is trusted (up to the first singularity).

**How names are constructed, cheapest first, each from exact data:**
1. **Closed form from the vocabulary,** as now, but only *after* the cheaper relation tests, which can also suggest which coordinate to try.
2. **Addition law on a ladder** (for bridges). Find the coordinate c (identity, or one map from the vocabulary) in which the ladder step is a shift, a scaling or a Möbius map.

   The bridge is then the **canonical coordinate** of that one-parameter group:
   - c itself for a shift;
   - log c for a scaling;
   - log|(c − p)/(c − q)| for a Möbius map with fixed points p and q.

   This yields artanh (I_16_6) and log tan(θ/2) (test_10) *constructively*, and both extend beyond the data. It is the Galois idea in this domain: the object is named by the group it carries.
3. **D-algebraic relation P(t, g, g′) = 0** (for pieces), with the smallest degrees that give an exact null vector. The object is then defined as the solution of that ODE through a measured point. The evaluator is ODE integration, which continues up to the first singularity. This covers tanh-type pieces (Riccati), and every D-finite function as a special case.
4. **Inverse or integral of an already-named object** (the Liouvillian closure), e.g. test_1's piece, named by its inverse.

**Acceptance, to stop naming from becoming cheating:**
- **Minimality with a gap.** The smallest relative singular value must be below 1e-12 and the next above 1e-6. Two near-null vectors (tanh showed 1.4e-12 and then 4.1e-11) mean the relation isn't unique, so take the sparsest one or treat it as ambiguous.
- **Held-out exact checks.** Further ladder points or oracle points not used to find the relation.
- **Short definitions.** At most one vocabulary map plus one relation of bounded degree.
- **Rivals.** Two minimal relations that disagree outside the data lead to abstention, using the existing machinery.

**Reuse.** Named objects join the library as new primitives. The verbs act on them (compose, invert, differentiate, integrate). If two names turn out to define the same object, that is a law of the operations and one name is dropped.

**Generalisation beyond law discovery.** For the combinatorial engines (V86–V95), the same verb names *sets and groups*: a symmetry group named by the relations it preserves (the Pol–Inv correspondence flagged in the V100 audit), stored and reused across problems. That would be the next test of whether *Name* is general.

## 5 · Limits and risks found

- **Ladders need room.** Within the data box, velocity addition gave only 6–7 ladder points, and test_10 only 5 along one input. A bilinear relation has 4 unknowns, so the minimum is about 6 points plus held-out checks. Smaller steps give more points.
- **Exactness depends on oracle access.** Without extra measurements (a data-only setting), ladders and exact derivatives aren't available.
- **Not every failure is a naming problem.** test_1's other two pieces can't be measured inside the box. Laws certified non-quasi-sum have no ladder.
- **Ambiguity.** The tanh relation had a second near-null vector, so a selection rule (sparsity, smallest degree) must be fixed before any test.
- **Evaluator range.** ODE-defined names extrapolate only to their first singularity. Past it the engine must abstain, consistent with V102's return obligation.

## 6 · A clean test needs new laws

**All 119 Feynman laws in PMLB have now been used** (V96b 20, V98 20, V99 20, V100 20, V101 20, V102 19). A clean test of *Name* needs an independently chosen set, frozen before running. Options:
- a set of about 20 laws from other physics or chemistry texts, picked by Daniel or the collaborator (as in the V80 blind retest);
- laws with the same equations but new ranges or noise (weaker independence);
- another public benchmark, after checking overlap with Feynman.

## 7 · Proposed V103, if approved

- *Name* as a solver step: ladders for bridges, exact slices for pieces; relation guessing (addition laws, D-algebraic, inverse); canonical coordinates; ODE and recurrence evaluators; the acceptance rules above.
- **Development cases:** I_16_6, test_10, II_35_21 and test_1.
- **Clean test:** a new law set chosen by the researchers.
- **Measured:** recoveries, wrong laws, abstentions, time per object, and reuse of named objects.
