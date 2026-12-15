# V154 · Endogenous selection of exact evaluation-region names

15 December 2026. Opt-in extension of V153. Prior status:
runs/v154_development/V153_STATUS.md. All prior frozen source and data
unchanged; no new T opcode, mathematical agenda rule, task kind, proof
rule, allocation/fusion gate or change of mathematical trial limits.

## Mechanism

- `region_learning.Profile` instruments V153 coarse-plan evaluation
  (no cross-invocation memo). Candidate regions are root expressions and
  coarse finite binder boundaries, not task-specific labels. Bounded
  reified evidence: exact region ID, calls, successful keyable immutable
  computations, recurrences across distinct invocations, CPU spent
  recomputing recurring keys, measured key/admission CPU, inclusive
  work CPU, invocation support, distinct observed keys. Typed and
  set-order-observing values use V153's existing structural arena.
  Repeated equal outputs are not recurrence: all exact free inputs
  must match. Same-invocation local hits are not training recurrence;
  exceptions/mutable/unkeyable results do not become evidence.
- Name catalog: content-addressed exact portable syntax, all lexical
  free variable names and parameter names. Exact containment provides
  a conflict relation; no claim of semantic overlap or independence.
  Up to 512 observed regions, 16384 observed keys, four selected names,
  with V153's original syntax/value/memo/plan bounds unchanged.
- `selection_query` is a normal T term composed of setof/exists/count,
  arithmetic, comparisons, membership, image. Positive estimated net CPU
  = recurring observed computation CPU minus measured key/admission
  CPU; positive recurrence and support in at least two invocations.
  Rank by this score and exact ID, remove regions dominated by higher
  ranked containing/contained regions (a conservative local heuristic,
  not a maximum-cost optimizer), then take at most four. Inclusive
  nested computation costs are not additive. The cost estimate is
  noisy, omits global plan/matching/discovery costs, and can falsely
  predict benefit. No universal threshold fitted to experiments.
- Ordinary reference task population executes this selection as a
  term task and independently checks it against literal rank/filter
  logic. A second dependent ordinary term task projects exact name
  records. No new task kind. Both actual meta events/descriptor results
  and CPU are retained, outside workload graph to avoid reentrant
  dispatch. The catalog, row and conflict relation are portable;
  all meta decisions replay from frozen evidence exactly.
- `Selected` is V153 codegen/evaluation with cross-cache permission
  restricted to validated exact region names. Unmatched wire terms
  use ordinary fresh T.fast. No training values, proof assertions,
  or mutable state are transferred with a name. V153 guarded key
  and immutable result admission are preserved, including raw set
  observation fallback and cap cutoffs. The cache admission body is
  the existing V153 implementation with its cross predicate changed
  in the new subclass, leaving the frozen parent module identical.
- `Adaptive`: one bounded prefix profile, two meta task transitions,
  fresh selective evaluator. No continuous feedback, retirement,
  learned selection formula, alpha-generalized or projected dependency
  keys. V154 adapters use actual normal task and live lane populations.
  The profile/selection costs are additional; equal trial budgets are
  mathematical budgets, not equal CPU or total meta-work budgets.

## Controlled fixed-prefix experiments

Four training snapshots; 12 held-out. All values equal ordinary,
coarse and coarse-plan controls. Adaptive decisions replay from their
recorded evidence and fresh named evaluator reproduces every held-out
value. No training memo carried across the phase. Final source
rerun values and all workload traces equal initial isolation run;
timings vary. CPU seconds include training, actual selection tasks
and deployment, not independent experimental verification.

| Workload | Ordinary total | Coarse total | Adaptive total | Adaptive holdout | Named | Cross hits |
|---|---:|---:|---:|---:|---:|---:|
| Exposure 64 | .0147 | .0213 | .0363 | .0168 | 1 | 410 |
| Exposure 512 | .0555 | .0327 | .0466 | .0195 | 1 | 410 |
| Exposure 4096 | .3971 | .0560 | .1740 | .0672 | 1 | 410 |
| Exposure 16384 | 1.5818 | .1682 | .6071 | .2113 | 1 | 410 |
| Unfamiliar count / new outer consumer | .1749 | .0429 | .0921 | .0334 | 1 | 352 |
| Same count / held-out dependency drift | .1759 | .1620 | .2099 | .1511 | 1 | 0 |
| Unique expensive inputs throughout | .1043 | .1194 | .1165 | — | 0 | 0 |
| Actual workflow, 60 events | .5683 | .2223 | .2945 | .1783 | 1 | 240 |

For exposure 16384 heldout fresh deployment 5.8x vs ordinary
(1.2303/.2113), total 2.6x including profiling. Unfamiliar count
transfers from image to total with 352 held-out hits; 3.9x held-out
(.1312/.0334), 1.9x including train. One selected cheap region was
unprofitable; same name under input-drift did not hit. Static coarse
is faster in highly reusable cases; adaptive selection is not a general
speedup. Unique expensive inputs selected nothing.

Independent actual ordinary 48-source task workflow: first three rounds
train on image of an arithmetic score over completed task rows, nine
later rounds use a different total expression over the same score.
One exact inner-region name, 240 cross hits, literal score verification
and all 60 workload events/status/results/work equal; two separately
accounted meta events. Final CPU .2945s vs .5683s ordinary incl
discovery; coarse .2223s faster. No source query contained the name.

## Projection diagnostic: a representational gap

Changing row identity and metadata while preserving the single field
a repeated expensive score reads destroys exact whole-row recurrence.
Original ordinary .4069 s, adaptive .3638 s (no names, no hits; timing
noise, not a speedup claim). Explicit elementary composition that
binds the used field through a one-element tuple, then applies the
same arithmetic total: ordinary .3169 s, adaptive .1362 s, one name
and 352 cross hits. All outputs equal exactly. The equivalent
expression was **supplied as a control**, not discovered by the engine.
This shows a possible general extension: discover smaller dependency
representations using existing elementary projection/binding, validate
equivalence independently, then reuse in that representation. Do not
invent a problem-specific cache opcode.

## Actual previous and new mathematical workloads

| Cohort | Control CPU s | V154 CPU s | Workload events | Trials | Named regions |
|---|---:|---:|---:|---:|---:|
| Old positive, V153 coarse | 10.966 | 11.299 | 211 | 4097 | 0 |
| Old null, V153 fine | 18.597 | 16.841 | 74 | 4097 | 0 |
| V153 fresh quadruple residue | 45.471 | 45.476 | 106 | 6145 | 0 |
| Fresh quadruple weighted gap, paired wire | 43.342 | 45.143 | 106 | 6145 | 0 |

All exact steps, allocation decisions, proof requests, certificate
checks/results, task events, gates/fusions, final rows, name calls,
evidence rows and ordinary work-consumer events matched controls.
Fresh weighted gap independently matched original retained legacy
search (44.444 s legacy baseline); N=5,6 original optima 5,5;
best score (2,8,5) reached by 769, no further improvement through
6145 trials, one unique and two reused proof requests, no fusion.
No additional solving ability or robust mathematical-search speedup.
One fresh lane's new control and adaptive both tested with same caps.

Actual self-application workflow (V146): same four emitted representation
tasks including the engine scheduling problem, eight dependent proof/
optimize tasks and four applied claims; all 66 exact workload events.
Three selected setof regions over actual population, 42 cross hits,
11.782 CPU s vs V153 current wire 10.590 s. Two separate meta events.
Self-application remains correct but this workload is not accelerated.

## Verification and limits

Nine new unit tests: exact name/dependency validation, symbolic ranking
and containment/capacity & actual dependent projection, typed input
recurrence vs same output, true null selection, cross-consumer transfer,
bounded/unsupported and observational set correctness, exceptions not
recorded, actual task phase transition, local recurrence is not cross
evidence. Full final source suite **407 passed**. All 1,509 inherited
files byte-identical other than seven extended documentation files.
All final decisions replay exactly on recorded evidence, including actual
meta task event identities; new measurements are not deterministic
economic decisions. Initial and final independently measured direct and
workflow runs retained; all workload results identical. Freeze notes
record syntax-only setup fixes and isolation of inherited evaluator.
No selection policy synthesis, automatic semantic dependency projection,
online name retirement, or new proof/representation capability.

## Direction

V154 demonstrates conditional endogenous reuse selection, but the next
pressing issue is representational: full lexical variable keys can mask
invariant projections, even when no mathematical operation is missing.
Pursue V155 as general, independently checkable dependency factorization
using existing T projection/binding and composition/name machinery.
Then make recurring evidence and measured actual costs feed bounded
reassessment and retirement of names; account for full costs and
compare against static coarse and ordinary controls under fresh tasks
and adverse dependencies. Avoid a special cache operation or tuning
on the positive exposure families.
