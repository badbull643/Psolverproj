# V153 · Exact shared elementary evaluation regions

15 December 2026. Standalone opt-in extension of V152. Prior status:
runs/v153_development/V152_STATUS.md. Existing T grammar and fast
compiler logic, mathematical agenda, proof kernel, population, learning,
naming, V152 descriptor representation and V150 grant guard remain
byte-identical. The new evaluator subclasses the existing generated-code
expression builder, not a separate mathematical interpreter.

## Work delivered

- `shared_evaluator.Evaluator` retains exact compiled root/helper plans
  from immutable portable syntax. Lexical free variables and parameters
  are separate and exhaustive, including nested shadowing. Region key
  is exact syntax plus typed immutable data for every free input.
  An unchanged subcomputation can be shared across changing parent
  queries, and across different terms with the same region syntax.
- Uses V152 structural arena machinery. Evaluation-specific frozenset
  key preserves actual observed order (including nested sets), since
  host-language short circuit and tied max/min can observe it. This
  is a local evaluation key, not a portable content identity. Raw T
  constants whose portable round-trip would reorder a set fall back
  to original raw T.fast; task wire evaluation uses the original
  descriptor decode semantics. Unsupported pure syntax/inputs,
  opaque/external/unbounded operations and cap exhaustion fall back
  to ordinary evaluator. Exceptions and mutable outputs never persist
  across evaluations. Private finite domain/order objects may be
  reused only within one invocation.
- Explicit bounds: 32768 syntax nodes, 65536 value nodes, 32768 memo
  entries, 2048 each plans/helpers; count not byte bound. Existing codegen
  operations and evaluation order preserved; no specialized mathematical
  operation. Initial lexical boundary rule binder bodies size >=5
  and old cached regions; all-mode finer; root-only and plan-only
  controls. After negative fine-region measurements, tested coarse
  alternative: existing binder nodes + domains/cached region boundaries,
  scalar bodies inline. Coarse-plan is matching no-cross-work reuse.
  Rule is structural and general, not economic optimality or a learned
  operation. No retuning of mathematical search or name policy.
- `evaluator_population` actual ordinary task handlers, original emission
  admission and portable results; optional ready/choice queries use
  same evaluator with independent literal/witness checks. Lane adapter
  keeps V152 template modes, old task/proof guards, exact budgets.
  Original T.fast in the rest of mathematical solver/proof kernel
  unchanged. No whole-engine semantic equivalence or learned basis.

## Results

Eight inherited V152 workloads and independently fixed fresh quad
residue-band N=5,6 at 6145 trials. Complete steps, decisions, task IDs,
events, gates/fusions, final relations, proof/certificate results,
evidence rows and ordinary cost-consumer events equal to controls.
New fresh mathematical control also checks exact legacy search trace.
No extra mathematical construction capability at equal trial budget.

| Cohort | V152 control CPU s | V153 fine s | V153 coarse s | Events |
|---|---:|---:|---:|---:|
| Old positive current paired control | 12.629 | 11.594 (seeded) | 10.966 | 211 |
| Old null historical | 17.745 | 18.597 | 16.701 | 74 |
| Nested exclusion historical | 15.007 | 15.866 | — | 224 |
| Cover historical | 21.746 | 21.815 | — | 109 |
| Quad mix historical | 48.328 | 47.576 | — | 119 |
| Scaled nested historical template | 32.583 | 34.607 | 32.199 | 262 |
| Nonaffine historical | 24.472 | 24.277 | — | 112 |
| Cyclic triple historical template | 30.133 | 30.813 | 30.208 | 106 |
| Fresh quad residue current control | 44.837 | — | 45.471 | 106 |

All times single process-CPU readings. Old positive fine seeded replay
11.205 s, coarse replay 12.184 s, coarse initial 10.966 s. Timing
variation, no robust global speedup claim. Fresh quad best (4,16,5),
one unique and two reused proof requests, no fusion; no improvement in
best construction. Old cold positive still screens at 769, validated
cost-3 name and activation, 227 events; cold null screens 769/1025,
no acquisition, 74 events; exact V152 trace parity.

### Direct evaluator and independent task controls

- Old positive fine actual 295 evaluations, 116 root plans, 179 plan
  hits, 6636 cross-region hits (seeded final), exact 211 graph events.
  Initial shared vs plan-only computations 15540 vs 19075, initial
  eval CPU .474 vs .357 s; root-only 19079 computation and no cross
  hits. Term-only (no readiness replacement) used 84 evaluations,
  4 root plans/80 plan hits, 6636 cross hits, .062 s local evaluation.
  Shared cache overhead on cheap regions can outweigh work savings.
  Coarse actual 1804 requests /1192 computations /545 cross hits,
  same output; corrected replay CPU .366 s includes raw term preparation.
  Capacity zero exercised original fallback on all 295 evaluations,
  exact trace. Old baseline unaffected.
- 57-event V152 generic ordinary 48-source task/dependency workflow:
  same 312 duplicate submissions, snapshot, result 35769, and events.
  Coarse and fine slower than ordinary (.116 current wire, coarse
  roughly .27 s; final seeded figures in summary). Generic arithmetic
  and task queries do not automatically become cheaper by memoizing.
- New independent actual 54-event workflow: two ordinary term queries
  share the same nontrivial finite arithmetic region on completed task
  rows; third computes actual pending resource conflicts independently
  checked with literal overlap. Identical outputs and all events.
  Corrected seeded wire .206 s, fine .530, coarse .326,
  coarse-plan .303. Fine 32349 computations, coarse 1206,
  coarse-plan 2664; coarse 1332 cross hits. 72 raw scope-query fallbacks
  for order safety. Count reductions are not global speed proof.
- V146 actual self-application workflow (4 generated representations,
  8 generated dependent proof/optimize tasks, applied verified batch
  of 4 claims), 66 identical events and exact old mathematical process
  records. Original wire ~10.59 s, fine ~10.58 s, corrected coarse
  ~11.11 s. No new self-scheduling rule.
- Mathematical direct elementary maximum with unfamiliar nonaffine
  triples over N=5..10 and repeated N; exact values across modes.
  Fine .059 s vs .009 s ordinary; low-reuse changed relation .463 vs
  .030 s, coarse much lower overhead but still slower. Initial
  changing-relation plan-only 89175 computations vs fine 8826
  (parent hits avoid descendant calls), ordinary .016 s vs fine .049.
  Coarse vs coarse-plan 202 vs 1830 computations, 814 cross hits;
  corrected coarse .029 s, still not universally faster than ordinary.

### Fixed exposure sweep — conditional payoff

Ten changing relation snapshots, fixed repeated region structure,
vary only explicit arithmetic loop work bound. Same values in all
modes. All sizes fixed before this sweep; no threshold fitted into the
engine. Times include raw syntax/guard preparation.

| Inner work bound | Ordinary fresh CPU s | Coarse plan-only s | Coarse reuse s |
|---:|---:|---:|---:|
| 64 | .0084 | .0195 | .0137 |
| 512 | .0360 | .0451 | .0168 |
| 4096 | .2384 | .3046 | .0451 |
| 16384 | 1.0039 | .9430 | .1414 |

Fixed 728 coarse-plan computations vs 114 coarse, 307 cross hits,
regardless of bound; ~7.1x at largest controlled exposure and loss
at smallest. Supports amortization of expensive repeated regions,
not universal speedup. This is a controlled repeated-work exposure
test rather than another mathematical problem solved by the engine.

## Verification and limitations

Nine new tests: typed/ordered keys (including hash-colliding set
members), raw constant tied-extremum observation, lexical scoping and
lazy exceptions, domain/quantifier and capacity parity, opaque and
mutable fallback, raw mutable term changes, live task readiness and
emission, actual lane prefix. Full final source suite 398 passed.
Initial evaluation freeze and pre-observation diagnostics retained.
A raw constant ordering issue discovered in review was corrected with
a fallback and new test. A replay of pre-correction fine metrics
with unspecified hash seed differed in diagnostic counters, but all
portable task/proof traces checked first and matched; seeded final
fine replay exact, corrected coarse replay exact. Some lawful
enumeration/short-circuit counts depend on Python hash seed. No cache
truth of a changed mutable fact or exception. Workflow output path
correction restored inherited artifact byte-for-byte.

## Assessment / next

The theoretical direction holds conditionally: elementary evaluation
regions can now be reusable objects in the actual runtime, rather
than requiring a new specialized capability. Large repeated regions
pay for exact reuse; cheap region overhead and constantly changing
dependencies often do not. Retain the independent guards and existing
fast path. V154 should make the region work/recurrence evidence a
symbolic relation and investigate the engine's own selection and
construction of profitable reusable regions (rather than hardcoded
extra policy), with a fresh cost exposure test and unknown mathematical
problem. Refine exact dependency representation so unchanged relevant
fields and carried syntax can be reused without rebuilding complete
rows, while ensuring mutable facts and ordering remain independently
bound. No claim of fully self-applying engine, global optimal reuse,
complete elementary basis or arbitrary proof generalization.
