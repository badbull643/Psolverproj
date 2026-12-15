# V140 · Compositional capability discovery

15 December 2026. Standalone checkpoint derived from V139. Previous
status: runs/v140_development/V139_STATUS.md. No new ordinary term
opcode, primitive proof-kernel inference, original encoding change,
default solver switch or specialized optimizer. Explicit opt-in
experiment. The ordinary term construction, limited recipe search,
checker and local-pattern compilation are new supplied machinery; not
unrestricted discovery or self-hosted implementation.

## Motivation and frozen design

V139 recovered complete forbidden supports for finite universal subset
predicates, but manually supplied the projection operation. A separate
post-V139 check reproduced all ten support sets via existing terms:
product, substitution, collect, image, cardinality, membership and
quantification. Three paired projection-only measurements on C04
dim4 were about 1.27s composed vs 1.50s V139; not equivalent workloads
because V139 constructs a witnessed certificate. V140 tests whether
the composition can be selected from elementary choices without
giving the correct support relation or using C04 training outcomes.

Frozen tests/fixtures/v140_composition.json and five new literal
encodings, hashes in runs/v140_development/evaluation_freeze.txt.
Training: directed_gap N6, repeat_unary N5, redundant N5 (128
candidate subsets total). Validation: directed_gap N8, repeat_unary N8,
C01 size3 (1024 subsets). All ten original V139 cases are post-selection
transfer. New transfer comprises C05/C06 at sizes 3/4/7 and three
constructed controls signed/ambient/weighted. C02/C11/O12 and a
nested subset-dependent existential remain abstention controls.
The new local dependency mechanism is separately supplied and checked
on these exposed cases; it was not selected by the recipe-learning
experiment.

## 1. Derive a reusable ordinary composition

Enumerate a bounded Cartesian grammar:
- collect true, false or all ordered assignment rows;
- identity, image of all tuple coordinates, first coordinate or last;
- identity, inclusion-minimal or inclusion-maximal filter;
- outer forall/exists, inner forall/exists, member/nonmember, negation.

This is a 576-candidate manually admitted grammar, not 576
domain-specific solvers. Each candidate generates ordinary terms using
existing operations. Extract the leading universal subset chain,
bind ordered assignment tuples over the finite ground, substitute
tuple coordinates, and put the generated predicate back into the
original outer problem. Exact feasibility truth-table agreement on
all 128 training subsets is required, not merely an equal optimum.
No target forbidden sets, reference V139 certificate, C04, validation
or transfer used in selection. Evaluate the ordinary finite minimum
over admitted records with ranking (number of represented rows,
represented element occurrences, syntax nodes, stable candidate index);
an ordinary existential witness checks the selected score. Costs are
structural proxies, not trained process CPU.

576 candidates, 10 pass all training checks; all 10 also agree on
the 1024 validation subsets. Index 262 selected before validation.
Recipe: select=false, map=image_all, reduce=minimal, outer=forall,
inner=exists, membership=absent, negate=false. Score (8,14,341,262).
The tuple-identity alternatives also fit but retain 12 rows and 24
element occurrences on training; selected recipe retains 8 and 14.
Selected recipe named by hash, saved as ordinary-query selection record
and serializable parameters in learned_recipe.json. Recompose with
original elementary operations on each problem; not a new kernel
primitive, nor a learned V126 proof-register procedure.

### Exact transfer to V139's original challenge and control suite

| Case | Derived minimal supports | Certified interval / exact |
|---|---:|---|
| C04 dim1 | 1 | 2..2 |
| C04 dim2 | 12 | 4..4 |
| C04 dim3 | 117 | 9..13 |
| C04 dim4 | 1080 | 18..49 |
| C01 size3 | 8 | 6..6 |
| C01 size5 | 152 | 9..11 |
| C08 board4 | 76 | 2..2 |
| C08 board5 | 160 | 10..10 |
| directed_gap N12 | 10 | 6..6 |
| repeat_unary N10 | 3 | 7..7 |

All ten *sets of supports*, optimum bounds, original-valid witnesses
and optimizer accounting equal the frozen V139 results. No call to
V139 projection during candidate construction or proof checking;
only its generic optimum/count search reused when safe and
reference certificate read after selection for comparison. Six tiny
cases checked the ordinary generated equivalence and projected answer.
The largest C04 optimum remains unresolved: complete representation
is separate from search. C04 no tuning or changed original encoding.

## 2. General dependency-local composition (separate engineered transfer)

V139 could not handle a terminal predicate mentioning the subset.
Do not add a special projection for C05/C06. Instead, for each lifted
ordered assignment, construct the finite set M of exact membership
queries relevant to the assignment (including guards for originally
subset-ranged binders). Admit a terminal whose dependence on S is
only direct member(expr,S), where expr depends on assignment/parameters,
not S or nested-bound variables. Other finite static ambient universal
ranges can occur in the leading chain. M is intersected with G.

Use ordinary subset domain subsets(M); collect J for which the
original range-membership guards hold and the terminal with S := J
is false. Map each J to (J, M minus J). Image across all lifted
assignments yields a nested ordinary set of signed failure patterns.
The reified predicate says for every pattern, some required element
is absent or some prohibited element is present. Thus it supports
non-hereditary predicates without misrepresenting them as monotone
forbidden subsets. See THEORY.md for local membership theorem.
No union/flatmap opcode required: retain nested image and quantify
over each group. The reporting adapter flattens materialized values.
Only all-positive patterns can use old monotone optimizer; remove
redundant supports using the same existing collect/subset comparison.
An empty forbidden support or unsupported objective abstains from that
backend; signed patterns continue as ordinary terms, no claim of a
generic efficient signed solver.

The local composition is authored, not autonomously found by the
576-candidate grammar. It shares the same elementary operations and
guarded finite subset admission, not a new logical inference.

| Problem | patterns | representation | output |
|---|---:|---|---|
| C05 size3 | 5 | positive | 7 exact |
| C05 size4 | 14 | positive | 11 exact |
| C05 size7 | 91 | positive | 26..31 unresolved |
| C06 size3 | 9 | positive | 6 exact |
| C06 size4 | 36 | positive | 9 exact |
| C06 size7 | 441 | positive | 21..33 unresolved |
| signed N7 K3 | 6 | signed | 1 exact ordinary count |
| ambient N6 | 5 | signed | 3 exact ordinary minimum |
| weighted N7 K3 | 6 | positive | 9 exact ordinary weighted minimum (learned recipe) |

C05/C06 size3 and 4 exact results independently verified against
literal exhaustive evaluation; size7 is bounded only. C06 size7
checks 30,674 local patterns over 2,401 lifted assignments rather than
enumerating 2^49 original subsets. The work bound is conservative:
assignment_count * 2^number_of_query_expressions <=2M, actual local
patterns can be much fewer. C05 size7 1,456 over 343 assignments.
Signed and ambient controls abstain from old monotone maximum/count
backend yet ordinary projected term and exhaustive original agree.
Weighted minimum preserves original objective rather than replacing it
with cardinality. Four out-of-scope originals/controls correctly abstain:
C02 unbounded ground, C11/unsupported_nested subset-dependent inner
existential, O12 non-subset domain. Avoid tuning those.

## 3. Decomposed verification

Existing R.instantiation_procedure repeats single universal-elimination
steps; original source and membership premises are explicit. Every
retained forbidden support (or unique local signed pattern) has a
representative ordered original assignment, each corresponding
instantiation step is independently replayed, membership premises
evaluated in the witness subset/local environment, and the instantiated
terminal evaluates to false. 5,823 elementary steps across 19
transfer cases, plus 16 across three training cases. This is a
conditional instance derivation and checked concrete counterexample,
not a formal kernel proof of negation introduction or universal
equivalence.

For selected ordinary recipe:
1. independently enumerate the original ordered assignments, evaluate
   terminal with original variable names, check exact violating rows;
2. check support image exactness and actual stage execution;
3. check every retained support belongs to original family and every
   original support contains a retained one (bidirectional containment
   coverage);
4. check local quantifier-duality interpretation (forall exists absent,
   or not exists forall present), reconstruct normal term.

For local construction:
1. guard-lift original finite quantifiers;
2. syntactic check that all terminal free S dependencies are the
   stated local membership queries (no hidden dependence/shadowing);
3. independently enumerate each local subset and evaluate the literal
   body in its original variable environment, compare exact pattern
   collection to ordinary image execution;
4. check reconstruction of signed quantifier condition and instances.

These are exact semantic-stage certificates for the finite admitted
class, with structural justification for transport. The old kernel
does not yet express a general discharged equality of set predicates;
no empirical sample is accepted as a universal equivalence. Tiny
ordinary relation queries independently tested on 11 transfer cases.
All original numeric/semantic proof inference modules unchanged.
Reject tampered stages, missing supports, wrong polarity and
unsupported dependent scopes in engineering tests.

## 4. Limits / next steps

Frozen search enumerates a deliberately narrow grammar with provided
input arity, literal predicates and subset syntax. It discovered the
particular composition, not the elementary vocabulary, search grammar,
goal decomposition or the local-dependency recipe. Validation and
transfer exposed, no independent benchmark claims. Selection objective
uses relation sizes, not paid computation or general representation
cost. New local bounds cap ordered assignments and local pattern count,
not cost of every finite nested quantifier/term evaluation. Unsupported
unbounded/dependent scopes abstain. Original default runners untouched.

Next: expose individual compositional actions to ordinary symbolic
procedure search, use applicability/return obligations rather than
fixed recipe slots, and distill learned register DAGs across distinct
representation tasks. Investigate the smallest missing proof
transport principles (e.g. membership comprehension and guarded
quantification equivalence) instead of a projection proof axiom.
Extend composition to alternating quantifier shapes only through
existing operations/verified small lemmas. Retain the frontier as a
frozen diagnostic rather than a target for bespoke optimizers.
Complete proof-carrying bound derivation and total-compute acquisition
remain open.

## Reproduction

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/replay_v140_experiment.py
    PYTHONPATH=. python tests/replay_v139_experiment.py

The replay regenerates all 576 candidates, exact training score and
selection, validation outcomes, 19 transfer certificates/checks and
bounds, four abstentions; historical CPU timings are observational.
V139 replay regenerates 64 execution ablation rows, selected primary
29 and reserved 32 V138 transfer records and forced partial controls,
ten V139 projections and five abstentions. Prior historical replay
logs preserved rather than asserting all were rerun this turn.
