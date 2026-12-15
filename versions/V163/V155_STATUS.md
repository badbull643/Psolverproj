# V155 · Checked elementary dependency factorization

15 December 2026. Opt-in extension of V154. Prior status:
runs/v155_development/V154_STATUS.md. No new T opcode, mathematical
agenda rule, task kind, proof rule, allocation/fusion gate, or trial
budget change. Prior source and data are byte-identical.

## Mechanism

- `dependency_factorization.discover` traverses the actual lexical
  expression. An access is an ordinary free variable/parameter followed
  by zero or more literal integer index operations. Binder declarations
  are not reads; domains are outside their binder's scope. Dynamic
  index expressions retain the base or its valid static prefix and
  the independent index dependency. Whole reads dominate descendant
  reads. Nested, negative and multi-field paths allowed. The fixed
  structural access grammar is supplied; no learned semantic rewrite.
- Reify finite access rows and strict prefix relation. Ordinary T
  setof/exists/member computes the prefix-minimal sufficient cover,
  independently checked against literal prefix logic. Use fresh
  variables to abstract direct and nested projected inputs. Each
  certificate is a content-addressed tuple of exact source wire,
  projection slots and abstracted term wire. Independent checker
  verifies canonical pure syntax, source dependencies, freshness,
  unique complete slot binding, no remaining free parameters and
  **exact original syntax after capture-avoiding T.substitute_many
  expansion**. Different templates cannot assert arbitrary semantic
  equivalence. Lexical names and param/var kinds remain separate.
- This is a proof of structural factorization, not a general proof
  of invariance over arbitrary user code. Runtime key projection only
  takes literal int indices of exact tuples; all selected paths must
  succeed. A failed speculative path (e.g. lazy branch on missing
  field, string/subclass/non-tuple, invalid index or unkeyable
  projected value) falls back to a distinguishably tagged full
  dependency key or unkeyed original evaluation. Never eagerly execute
  the abstraction. Original compiled source and laziness are unchanged;
  exceptions are not cached. Exact typed observations, including set
  enumeration, use V153 arena. Valid projections can omit changing
  unused tuple fields, not fields read anywhere in the source.
- `factor_learning.Profile` uses the checked projection keys in V154
  coarse-plan observation. The original full key is fallback and the
  V154 control. The original region ID remains part of cache identity.
  No result sharing across different region syntax and no alpha-
  normalization, semantic independence test or arbitrary optimizer.
  Profile evidence and cost include discovery and actual key preparation.
  V154's ordinary two-task selection ranks exact named regions on
  measured recurrence after projection. Selected names carry checked
  factor records; no frozen computed values are passed to deployment.
  The cover query runs as ordinary T evaluation, not another task kind;
  the two selection/projection meta events remain actually dispatched
  in their isolated meta-task graph.
- Bounds: 512 candidate region factor plans, 64 distinct accesses,
  2048 source nodes per discovery; V154 512 evidence regions,
  16384 observed keys, 4 selected names, all V153 arena/plan/memo
  caps. Candidate generation is structural normal form with finite
  prefix minimization, not a search over arbitrary equivalent terms.
  `factor_population` actual opt-in ordinary task and lane adapters.
  No online reassessment, retirement or semantic learning yet.

## Fixed controlled and actual workflows

Four prefix snapshots and twelve held-out snapshots for direct workloads.
Actual task workflows have their own fixed prefixes. All outputs
independently equal ordinary source evaluation; every V155 factor
cover, exact expansion and ordinary meta selection replay from frozen
evidence. A fresh deployment from recorded names/certificates also
reproduces every direct held-out value. CPU in seconds includes prefix,
symbolic selection and actual deployment; independent oracle excluded.
Single process-time measurements, not statistical benchmark claims.

| Cohort | Ordinary total | V154 total | V155 total | V155 heldout | V154 hits | V155 hits |
|---|---:|---:|---:|---:|---:|---:|
| V154 failed projection, original source | .3440 | .3616 | .1386 | .0360 | 0 | 352 |
| V154 manually projected control | .3041 | .1337 | — | — | 352 | — |
| Unfamiliar nested/multiple fields, novel consumer | .3902 | .4459 | .2173 | .0932 | 0 | 332 |
| Relevant projected inputs drift | .4402 | .4444 | .5495 | .4165 | 0 | 0 |
| Whole-row use prevents reduction | .1803 | .2273 | .1912 | .1330 | 0 | 0 |
| Runtime index prevents reduction | .1245 | .1380 | .1372 | .0930 | 0 | 0 |
| Lazy malformed rows | .1325 | .1181 | .0589 | .0178 | 119 | 327 |
| Actual all-row/train, done-only/test workflow | .306 | .217 | .233 | .090 | 180 | 180 |
| New actual task identities every round | .3604 | .3732 | .2776 | .1511 | 0 | 96 |

- Original projection gap: recovered exactly 352 heldout hits on
  unmodified original query; learned slot path row[1], bound stays
  whole. V155 2.5x overall versus ordinary, 2.6x versus V154, 7.1x
  heldout versus ordinary. Comparable to supplied manual control;
  the source was not rewritten or explicitly labelled. 
- Independent nested count: discovered row[1][0], row[2], bound.
  Subsequent different consumer, with relevant fields changing for
  some rows and metadata changing for all. 332 projected hits /432
  projected requests; exact results. Abrupt shift of both read fields:
  name selected on old evidence but no heldout hits, slower overall.
- Whole read and dynamic index: no factors acquired, no names selected.
  Lazy guard test: 120 heldout speculative path failures correctly fell
  back to full keys; 240 projected requests, 208 projected hits,
  327 total cross hits. Invalid demanded paths/errors checked in tests.
- Actual 48-event workflow: first three rounds score all real live
  rows, later total over completed rows. The exact region name's
  projected task dependency is DESC/ENV/0/1, plus bound. Same 180
  hits as V154; no gain over V154 despite smaller key, all events and
  independent literal scores equal.
- Fresh independent 170-event workflow: 160 distinct actual source
  task IDs, descriptors and results (16 per batch, 10 batches);
  same n field but new batch, task ID and result. Prefix image,
  heldout total, exact source access DESC/ENV/1/1 detected, 96 of
  112 projected held-out requests hit, V154 zero. All task values,
  events, snapshots, work and independent literal scores equal.
  V155 total 1.34x faster than V154, including evidence acquisition;
  no change to task descriptors/identities. 
- V146 actual self-application: four emitted representation tasks
  including scheduling goal, eight dependent tasks, four applied
  claims, exact 66 workload events. V155 discovered one factor in
  profile (14 projected repeats), selected no factors, selected
  one ordinary V154 name, 42 full cross hits. CPU 12.114 s vs
  V154 11.782 s; no speed improvement.

## New semantic representational failure

The inner arithmetic region reads x in `k*k+x-x`; x changes in
every row and invocation but the result is independent of x.
V155 structurally detects the access, never discovers the algebraic
invariance, selects no name and has zero successful cross hits.
Ordinary .2155 s, V155 .2372 s. A supplied equivalent simplification
`k*k` (integer domain) yields 287 hits and .0274 s V155, same values.
This is **not discovered** by V155. The next generalization should
investigate existing equivalence/rewrite/representation operations as
a way to find checked dependency-reducing equivalents, not introduce
a special cancellation/key opcode. Validate type/exception semantics;
semantic equivalence under mathematical assumptions is not
unconditionally equivalent as executable T.

## Mathematical search tests

| Cohort | V154/control CPU s | V155 CPU s | Workload events | Trials | Selected factors |
|---|---:|---:|---:|---:|---:|
| Old positive | 11.299 | 11.859 | 211 | 4097 | 0 |
| Old null | 16.841 | 17.043 | 74 | 4097 | 0 |
| V154 difficult weighted quadruple | 45.143 | 45.409 | 106 | 6145 | 0 |
| Fresh quadruple parity gap, paired wire | 46.690 | 46.155 | 106 | 6145 | 0 |

Every step, allocation decision, proof request, certificate/check,
task event, gate/fusion, final relation, name call, evidence row and
ordinary work-consumer event exactly matched each prior control.
Fresh independent encoding also matched legacy original retained
search (46.851 CPU s legacy). N=5,6 original optima 5,5; best score
(1,4,5), reached by 769, unchanged through 6145, one unique and two
reused proof requests, no fusion. Each lane profile discovered one
factor but none was selected for deployment. No demonstrably new
mathematical construction ability or general search speedup.

## Verification and decisions

13 new unit tests: prefix/minimality, whole read and dynamic index,
shadowing and param/var names, forged/capture-invalid certificates,
changed relevant vs irrelevant fields, distinct exact source identity,
lazy invalid path guard and demanded exception, negative paths and
non-tuple fallback, typed values/set order, capacities and mutable
unsupported inputs, actual projected recurrence, actual dispatch/frozen
decision, scope in generated domain. Full source suite **420 passed**.
All 1,557 inherited files byte-identical; seven documentation extensions.
Direct protocol and diagnostic inputs/fixtures frozen before corresponding
measurement; final implementation hash recorded (no changes after first
experiment). Live-transfer and semantic-gap diagnostics separately frozen,
no new threshold or change to original workflow results. Replay frozen cost evidence, not noisy CPU sampling.
The archive contains all historical artifacts. Verification streams all
archive entries against manifest, then extracts all except the single
large V135 joint_experiment.json historical trace (not required by tests)
to avoid workspace exhaustion; that trace is included and independently
hash-verified from the ZIP.

## Next direction

V155 resolves literal static read-path factorization. The supplied
cancellation control exposes a general representational problem:
a variable may be syntactically read yet semantically irrelevant.
V156 should investigate whether existing equivalence/rewrite and
representation composition can construct *checked dependency-reducing
equivalents* (with exact execution-domain conditions, not finite
sample equality as universal proof). Use fresh and adversarial
examples, retain guarded fallback, no special per-problem operation.
Then use actual cost evidence to revisit and retire names under
changing workloads and make meta phases schedulable as ordinary
objects where practical.
