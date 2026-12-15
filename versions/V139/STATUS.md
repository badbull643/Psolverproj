# V139 · Incremental execution and finite frontier projection

15 December 2026. Standalone checkpoint derived from V138. Previous
status: runs/v139_development/V138_STATUS.md. No changes to the original
numeric encodings, default solver or logical proof kernel. Two explicitly
opt-in engineering extensions. The frontier and efficiency fixtures were
frozen before execution; projection transfer is a separately frozen
post-diagnosis amendment.

## 1. Frontier challenge, original representation

C04's original finite cap-set problem is a cardinal maximum over subsets
of an explicit domain, already expressible in the ordinary term language.
The literal evaluator was given 2 seconds per dimension. The original
staged solver was given a soft 30-second budget at dimension four
(seed 0; 36.1 seconds elapsed). It returned search value 16 (not an
optimum and not a final witness-bearing certificate), 40,408 probes,
482 forbidden sets and an unsuccessful explanatory sample test.
CP-SAT was unavailable in this environment. The baseline log preserves
the original misleading "complete up to size 3" claim after timeout;
V139 fixes the generic learned-forbidden arity accounting to report
only finished arities. No re-timing or outcome-conditioned budget changes.

| dim | literal space | direct best/status | projected supports | V139 interval |
|---:|---:|---|---:|---|
| 1 | 8 | 2 exact | 1 | 2..2 exact |
| 2 | 512 | 4 exact | 12 | 4..4 exact |
| 3 | 134217728 | 5 timeout | 117 | 9..13 unresolved |
| 4 | 2417851639229258349412352 | 4 timeout | 1080 | 18..49 unresolved |

The dimension-four projected result construction of 18 is checked with
the original literal predicate; 49 is an admissible but loose upper
bound from bounded generic search, not the actual optimum. The four
projection searches visited respectively 27, 729, 19683 and 531441
ordered assignments. Complete representation does not imply a completed
optimisation. At dimension four projection plus search took about 4.4
process CPU seconds (one observed run, excluding independent replay);
not a controlled speed comparison against the staged engine.

## 2. General projection / symbolic representation

For a finite explicit ground G and a constraint of the form
forall x1 in S ... forall xr in S : phi(x1,...,xr), where the terminal
phi does not depend on S, traverse G^r (ordered including repetitions),
evaluate every assignment, reject undefined/non-boolean evaluated
predicates, and collect the support of each violating assignment.
Delete inclusion-supersets of smaller forbidden supports. The result is
an exact forbidden-support representation when completeness
is established by the traversal (incomplete projections might happen
to be exact but are treated only as relaxations). No cap-set formulas,
symmetry assumptions, external solution values or domain-specific
optimisers. In particular unary conflicts can follow from repeated
variables and nonsymmetric predicates require both orders.

Reify the derived predicate in the existing ordinary language: for
every forbidden support E there exists x in E with x not in S.
Return a term with the original outer domain/objective and that
predicate, plus an ordinary relation asserting equivalence for a complete
projection and original implies projection for incomplete traversal.
Each support has an original violating assignment; replay checks it and
regenerates the whole projection. Bounded greedy construction and
best-first maximum search branch by excluding each possible member of
an active forbidden set. Disjoint active conflicts supply a lower bound
on omissions, hence an upper bound on attainable cardinality. A checked
lower witness and remaining frontier upper bound are distinct. Fixed-size
counting enumerates combinations under a separate cap; incomplete
projection does not claim a projected count as the original answer.
Exact result needs the two bounds to coincide. No new kernel inference
or automatic discovery of this reduction; checker is deterministic
semantic/re-execution evidence, not a proof assistant derivation.

Projection and search limits: ground <=128, arity <=4, max 2M assignment
cap, experiment 600,000 assignments; 3000 maximum expansions, 100000
count visits, 32 greedy restarts, seed 0. Explicit admitted domains,
integer parameters, scalar whitelist and finite static integer inner
quantifiers. S-dependent terminals, noncardinality objectives, and
other domain shapes abstain. Bounded finite evaluation is still
potentially expensive; assignment cap does not bound the cost of every
nested quantifier evaluation. Exact guarantees apply to defined finite
admitted semantics.

### Post-diagnosis transfer (not unseen independent benchmark)

| Case | forbidden supports | result | original exhaustive |
|---|---:|---|---|
| C01 size 3 | 8 | 6 exact | 6 |
| C01 size 5 | 152 | 9..11 unresolved | too large |
| C08 board 4 | 76 | 2 exact | 2 |
| C08 board 5 | 160 | 10 exact | 10 |
| directed_gap N12 | 10 | 6 exact | 6 |
| repeat_unary N10 | 3 | 7 exact | 7 |

Six tiny challenge/transfer cases have ordinary symbolic equivalence and
ordinary projected-answer evaluation checked (C04 dim 1/2, C01 size 3,
C08 board 4, directed_gap, repeat_unary). C08 board 5 matches independent
literal enumeration; full relation not evaluated via ordinary interpreter
because larger space. Five out-of-scope cases abstain: C02 and C11
(non-cardinality objective), O12 (not explicit subset domain), C05
and C06 (terminal depends on S). The first three were kept out of
capability fitting, not solved. These are exposed transfer/control
families, no claim that overfit to the broad subset class was ruled out.

## 3. Incremental execution of the self-applying symbolic runner

Profile of V138 identified repeated term encoding/reconstruction,
certificate decoding and rigid-mask support checks. Scope-local bounded
LRU (2048 entries) caches decoded contract/procedure metadata by exact
certificate text; rigid support mask by exact canonical term plus live
index identity and generation. Index insertion changes generation, clone
has separate identity. No proof acceptance, branch result or unverified
proof cache; independently verified proof production and replay remain.
Opt-in sharing preserves unchanged subterms, uses read-only binding
maps and shares immutable-in-practice states, and copies the currently
mutable trace row while retaining historical rows. Mutable frontier
heaps, indexes, ledgers and catalogues are still copied, not full
persistent data structures. Shared term and trace objects must be
treated as immutable by internal continuations; not an API promise
against arbitrary mutation of public Python objects.

Frozen exact ablation: 16 tasks x four execution modes, equal canonical
records and verified proofs. Eight timing families, distinct timing
partition, three rotated paired repetitions per mode; sum of per-family
median process CPU. Stats summed across all 24 runs in each mode.

| mode | CPU ms | charged probes | actual rigid-feature checks |
|---|---:|---:|---:|
| reserved legacy | 819.4 | 2761 | 3030 |
| shared only | 894.8 | 2761 | 3030 |
| cached only | 746.9 | 2761 | 1068 |
| combined | 741.0 | 2761 | 1068 |
| skip legacy | 799.9 | 2802 | 0 |
| skip combined | 709.0 | 2802 | 0 |

Cache reduces actual repeated rigid feature checks 64.75%, combined
mode cuts reserved legacy CPU 9.57%, shared-only regresses 9.2%.
Combined reserved policy still consumes about 4.5% more CPU than
matched combined skip despite 41 fewer charged probes. Not a timing
win for acquisition itself. Scope counters: 429 rigid-mask hits, 252
misses, 3564 procedure hits, 168 misses, 24 contract hits, 192 misses;
shared 45 fork states, 159 avoided binding entries, 93 shared
historical trace rows, 152343 preserved terms. Scope peak entries
reported as sum across runs, not one process peak. Timing is noisy
descriptive exposed evidence; no CPU-aware policy fit, default mode or
policy change. Historical copy_work remains logical frame cardinality
and separate counters describe actual sharing.

## 4. Validation and reproduction

From version root:
    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/replay_v139_experiment.py
    PYTHONPATH=. python tests/projection_experiment.py
    PYTHONPATH=. python tests/efficiency_experiment.py

Frozen baseline, fixture hashes, source encodings, raw timing rows,
projection terms/certificates, and old archives live under runs and tests.
The V139 replay checks 64 exact mode rows and counter records, 29
primary and 32 reserved V138 chosen-policy transfer runs under combined
mode plus positive/negative forced-partial reuse controls. Independently
checks all ten projected results, five unsupported cases, original tiny
values and all direct baseline witnesses. Recomputes timing summary
arithmetic, not historical times. V125–V138 deterministic replay
transcripts retained. Numerical regression: 48/60 completed as in V138
and all 48 completed values unchanged; O07 b4 c4 timed out in both,
different unexhausted incumbent (342290001921 -> 268780488705). No
claim of numerical timeout-value equivalence.

## 5. Interpretation / next step

V138's self-experimentation can be made cheaper without changing its
logical behaviour, but self-application is not yet reliably worthwhile
on total compute. The frontier separates representation from search:
exact forbidden structure is readily obtainable when a restricted
general semantic theorem applies, but even complete constraints do
not yield a tight optimum bound by themselves. Avoid bespoke cap-set
mechanisms. V140 should prioritise a generic proof-carrying symbolic
reduction/bounding mechanism for constraints (e.g. checked packing and
decomposition with tighter bounds) with a frozen transfer and abstention
suite, alongside eventually learning measured total-cost acquisition.
Explore S-dependent predicates as a further distinct projection class,
not by declaring arbitrary dependencies to be forbidden supports.
Use the reified projected term and relation as ordinary inputs for the
symbolic engine; ultimately learn when to derive, verify, acquire and
reuse such representations instead of an explicit hand-selected runner.
