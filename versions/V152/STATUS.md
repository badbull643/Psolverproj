# V152 · Compositional task objects and live reference population

15 December 2026. Standalone opt-in extension of V151. Prior status:
runs/v152_development/V151_STATUS.md. Existing term grammar, mathematical
agenda, proof kernel, naming/learning, V150 whole-grant checks and V151
candidate work evidence remain unchanged. Two narrow backwards-compatible
generic hooks in task_population.py and task_capabilities.py are shown in
the exact diffs; old controller lane_tasks.py is byte-identical.

## Architecture

1. `compositional_objects.Objects`: exact typed tuple/set construction
   from already checked local child refs, including explicit set
   collapse rejection if distinct typed operands cannot coexist in the
   original Python frozenset representation. Canonical container pointer
   map is bounded by arena node count; optional source aliases retain
   only previously inspected immutable values. Child refs compose exact
   portable objects. No new mathematical T operation.
2. Portable identity is still Q.digest, original SHA256 of typed compact
   JSON. For a tuple reuse the original exact child byte encodings;
   atom/set ordering uses the original codec. Bounded wire cache (4 MiB
   payload bytes) and per-object portable digest cache. Hashing a new
   parent still reads its complete portable bytes. Local refs not portable
   identities or semantic equivalences. 32768 node cap, 32768 alias cap.
3. `ReferencePopulation` integrates this in actual general task
   submission. Prepare descriptor to canonical immutable value, reuse
   validated static fields only for the same exact object. Each admission
   checks live handler/depth/dependency availability; the old base
   parent-depth, collision, whole-batch atomic capacity/record admission
   remain authoritative. Compare exact typed data on collision; default
   behavior of old runtime unchanged. Capability emission sort uses
   portable identity hook. The old readiness, scope, dispatch, work,
   result verification and apply_batch guards still operate.
4. Live population projections share immutable row values only while
   spec/public object and typed current scalar state match. Changed row
   is freshly composed from current fields; unsupported or full
   arena yields normal portable values. Cached row is not a ready or
   authorized claim. Full snapshots do not retain whole relation refs
   by default; projected subrelations compose row refs, used by ordinary
   allocation/obligation queries and generic task environment bindings.
5. Optional generic DescriptorTemplate stores fixed child refs and
   composes the changing environment. Binding does not admit a task.
   Template mode in the lane adapter uses pre-existing exact
   allocation-query inputs (policy, arm count, mode, force) and the
   original obligation query; no modified control logic or search policy.
   Eight template keys bounded per controller. Foreign template rejected,
   capacity fallback produces ordinary descriptor. Ordinary T still
   reads fully portable tuples, not arena-local tokens.

## Frozen experiments

All seven V151 cohorts retain identical construction trials, task IDs,
full task trace, decisions, proof requests, unique certificate and
result records, gates/fusions, evidence and cost rows. Additional
independently specified cyclic-triple modular/asymmetric band encoded
before first run, paired old V151, reference-only and template modes at
N=6,7 and 6145 trials. New reference runtime is not a different
mathematical solver. Frozen initial implementation traces retained;
after restoring old controller to preserve historical hashes, corrected
adapter namespace and canonical container lookup. Final freeze includes
optional template mode. No older cohort/policy retuned.

### Whole-graph CPU seconds (single readings; historical where noted)

| Cohort | V151 | V152 refs | V152 templates | Events | Trials |
|---|---:|---:|---:|---:|---:|
| Old positive current pair | 11.564 | 12.143 | 11.638 | 211 | 4097 |
| Old null historical | 16.995 | 17.745 | — | 74 | 4097 |
| Nested historical | 14.443 | 15.007 | — | 224 | 4450 |
| Cover historical | 21.320 | 21.746 | — | 109 | 6145 |
| Quad historical | 48.665 | 48.328 | — | 119 | 6145 |
| Fresh scaled nested historical | 33.522 | 35.549 | 32.583 | 262 | 6145 |
| Fresh nonaffine historical | 22.734 | 24.472 | — | 112 | 6145 |
| Fresh cyclic triple current pair | 30.354 | 32.962 | 30.133 | 106 | 6145 |

Old positive exact refs replay 11.511 s, compared with initial 12.143 s.
No global speedup demonstrated; variation larger than some effects.
Fresh cyclic result at both sizes checked, 1 unique and 2 reused proof
requests, no fusion, unchanged best score (11,33,5). Difficult quad
unchanged. Longer budgets did not add mathematical capability.

### Representation metrics and ablations

- Old positive reference population: 112 new static validations, 36
  repeated static admissions, 13315 unchanged row hits, 323 builds,
  77 composed relation projections. 112 portable digest builds / 84 hits.
  2261 canonical nodes, 4 MiB retained byte cache. Exact same 211 events.
- Same run without byte cache: 249939 subtree encoding visits vs 9667
  with cache (96.1% fewer); graph 13.407 vs 12.143 s. No rows ablation
  12.969 s, no static memo 12.303 s, zero arena 12.798 s; identical
  task/evidence results. Cap-zero fallback is correct but costly:
  96032 fallback attempts, no retained structural nodes.
- Template mode (old positive 3 templates, 76 bindings): 104860 ->
  27489 structural visits (73.8% fewer), exact same 211 events.
  Fresh scale 152637 -> 36438, 3 templates/93 bindings, same 262 events.
  Fresh cyclic 119283 -> 11530, 3 templates/53 bindings, same 106 events.
  Actual graph speed compared to V151 approximately flat on current
  paired runs, not evidence of robust improvement. CPU counters may
  overlap (identity includes wire CPU, admission includes identity).
- Independent generic task workload: 48 ordinary source descriptors
  composed from child refs; 312 duplicate task submissions plus 8
  snapshot reductions and dependent consumer. 57 static validations,
  312 static hits, 57 digest builds and identical 57 events, work,
  task IDs, final snapshot and result 35769. Wire vs reference
  graph .158 vs .131 s; replay .158-ish vs .123 s. Small benchmark,
  not a theorem or statistically established benefit.
- V146 actual self-application workflow: ordinary symbolic query emits
  4 representations (including engine scheduling goal), ordinary
  query emits 8 dependent proof/optimize tasks, then applies checked
  batch of 4 claims. Identical original V146 trace (66 events) and
  exact mathematical process records; V152 refs 11.264 s vs wire
  10.677 s. Same capability, new representation path.
- Cold positive: same V151 screen at 769, one synthesis cost-3 name,
  activation and 227 events. Cold null 769/1025 screen, no synthesis,
  74 events. Exact parity excluding CPU. 
- Eight new unit tests: typed/foreign/collapsing set handles, canonical
  wire randomized checks incl Unicode and caps, live row object
  changes, dynamic admission on repeated descriptor and batch atomicity,
  digest collision, capacity fallback, actual ordinary emission/consumer,
  template and real lane prefix. Release suite 389 passed.

## Assessment

The substantial change is architectural: common symbolic task objects
now share static structure, identities and projections through the actual
engine runtime. This does not make the engine a more powerful solver by
itself. Repeated structural processing can be reduced when the structure
is carried at creation, as with V151 and now templates; general interning
alone can impose overhead if data is rebuilt first. The new generic task
and self-scheduling experiments support reuse outside the earlier
exclusion-specific path. Do not optimize more narrow policy operations.

V153 proposed: extend the exact object representation to ordinary
term evaluation, especially relation construction/selection and reuse
of common subcomputations over changing snapshots. Test whether
unchanged fields/rows can be carried through elementary query
composition without treating changed mutable facts as equal. Retain
portable replay and independent literal/proof guards. Compare whole
runtime and opportunity/cost against ordinary no-reuse and unfamiliar
challenging problems, including negatives. No claim of general
self-application closure or automatically discovered elementary basis.
