# CP66 — recursive structural synthesis (experimental solver-only track)

## Goal and design decision
Advances G1, not Qwen amplification/G2. Daniel directed a move away from serial
restriction-lifting checkpoints toward autonomous structural discovery.
This is a parallel, experimental producer, not an integration into the
legacy Worklets checkpoint format. The complete CP65 Python inventory is
unchanged byte-for-byte. One new core module and separate harnesses are added.

An occurrence hypergraph exposes constructor incidence, exact identities,
and focus dependencies. A single supplied goal policy identifies a closed
side of an equality and walks open dependency edges where all open child
occurrences have identical syntax. At each edge, every declared typed numeric
primitive competes to synthesize a return satisfying the exact local
relation; no inverse or coefficient rules, solving table, oracle input or
finite-domain witness scan. At branching nodes, a residual and forward
value-frontier search compete. The root must replay under the unchanged
exact scoped proof kernel.

New scalar language has arg, apply, named, lambda, invoke, compose, and typed
closure evaluation. The automatic synthesis lane builds scalar programs
(including arbitrary nested calls to named programs); higher-order program
values are supported and unit-tested but were not autonomously synthesized
as higher-order abstractions in this experiment. Program bodies, definitions,
provenance, measured observations and dependent compositions are inspectable.
Acquired local programs and segment compositions are verified before naming;
partial checked progress can be retained even when a root is not certified.
The scheduler competes structure vs forward work by cumulative cost and
verified local returns. No fixed count/width/depth of numeric synthesis
frontier; one resource cap and ordinary finite interpreter/runtime resources.

## Declared supplied core / boundaries (HARDCODED inventory supplement)
- CP65 exact B term, logical and elementary semantics unchanged. CP66 program
  syntax above is new declared interpreter vocabulary, not an answer.
- The single-closed-side equality target and identical-open-child spine
  projection are explicitly human-designed; not autonomous graph-view
  synthesis. Generic incidence arities/cardinalities supplied as numeric
  ports; no algebraic coefficient interpretation. Scalar typed synthesis
  enumerates by newest operand and merges aliases only per concrete binding.
- Local edge return candidate checked by reconstructing the original
  elementary relation. Local checked returns are proposals, not universally
  valid algebraic theorems. Named programs are checked on every new binding.
  First fitting local return is selected; fallback forward synthesis can
  still compete. A more general backtracking/relational search is not yet
  present. Graph currently admits elementary existential expressions.
- Goals with multiple distinct open branches remain dependent on residual or
  forward enumeration. Program-valued inputs and outputs exist but the
  structural policy itself has not been synthesized. No universal claim.
- The experimental book is persisted as portable JSON and cloned for held-out
  arms, rather than integrated with the old worklet/catalogue checkpoint.
- Test budgets 12,000 and 120,000 paid units, training 120,000 per problem.
  CP66 adds bit-size and discovery/event accounting; CP65's compact Discovery
  harness meters its existing events and B resources. Numbers are not cross
  architecture calibrated speed measurements. Training costs separate.

## Frozen fresh synthetic experiment
Developer-authored grammar randomizes arithmetic constructors, orientation,
constants, witnesses, nesting, branching and bounds. Source and generator
frozen before an OS entropy draw; generation knows answers, but runner reads
only literal input.json, never oracle.json. No independent external custody.
16 train, 12 test (10 positive, including 2 branching; 2 negative).
Each held-out experienced run forks the same training book; no evaluation
case can train a subsequent evaluation case. Cold has identical grammar and
within-problem learning starting empty.

| Arm | Train | 12k test positives | 120k test positives |
|---|---:|---:|---:|
| CP65 | 8/16 | 0/10 | 0/10 |
| CP66 cold | 16/16 | 5/10 | 8/10 |
| CP66 experienced | 16/16 shared training | 5/10 | 8/10 |

All 8 single-dependency fresh positives at 120k certified by both CP66 arms.
Both branching positives remained bounded. No false certificate on either
negative; bounded is not a refutation. CP65 had a goal-boundary exception on
the depth-16 case at 120k. Original baseline run failed and is preserved;
only the diagnostic harness was changed afterward to isolate per-claim
Invalid failures. Exact CP65 source/config/inputs unchanged; rerun is
separately recorded. CP65 result is conditional on these paid caps, not a
claim that no larger-budget CP65 can solve these tasks.

Training costs: CP66 57,481; CP65 1,541,880 paid.
Within CP66, matched certified case cost at 12k: 35,718 cold vs 32,303
experienced (9.56% savings); at 120k: 87,375 vs 83,403 (4.55% savings).
All test costs at 12k: 119,718 vs 116,303; at 120k: 567,375 vs 563,403.
Training cost not amortized/recovered by this small cohort. No learned-only
unique solve at either predeclared budget. The architectural coverage gain is
causal to the new engine, not established as a learning-only gain.

The training book contains 25 acquired definitions, of which 17 have named
dependencies and 5 call a previously acquired multi-edge composition.
Across the two tiers/forks (not independent unique definitions), 350
definition events, 262 containing named dependencies, 44 referencing prior
multi-edge compositions, and 125 definitions on ultimately unsolved roots.
Inherited segment use recorded 154 times, 104 on certified runs; 15 inherited
multi-edge segment uses (includes duplicate budget tiers).

## Exact audit
Candidate repeated from empty startup, byte-identical complete result and
event data SHA256 4a30a5b88d2c74b0b2947cf4fe5f4c6dfa7c95869d67234db3c32831ee1ae232.
50 fresh root certificates replayed from original missions (42 CP66, 8 CP65).
42 candidate winner programs re-executed. 1,804 local certificate checks
(includes repeated proof receipts). Every new definition name, dependency,
source program output and local proof chain checked. Independent exact
Fraction bounded oracle matches every root witness. 6/6 new controls pass;
old CP65 Python modules unchanged, prior full regression not rerun.
No false positives. No external assessor feedback was supplied during runs.

Retrospective, NON-held-out: frozen CP66 cold certifies CP65's old linear,
rational, nonlinear cases at 3,607; 4,194; 1,964 paid respectively. Previously
unresolved rational now yields witness -6, replayed against exact original
claim and prior oracle. Negative still bounded. Those examples were known
during development and are not new held-out evidence.

## Interpretation and next direction
The major result is autonomous acquisition of executable local transforms
and recursive compositions, including partial proof progress, and improved
coverage on fresh nested equations under tested budgets. We have not yet
established autonomous invention of general structural representations,
cross-family branching reasoning, or a learned-only new solution.
Next, synthesize the goal/representation policies themselves: general
multi-open hypergraph relation programs, a constraint/dependency agenda,
program-valued synthesis and dynamically generated proof obligations.
Don't add a family-specific branching adapter. Keep exact proof acceptance
and measure whether learned programs actually unlock cases cold cannot.

No GitHub push. Patch against CP65; CP65 must first be applied if repository
is still at CP54.
