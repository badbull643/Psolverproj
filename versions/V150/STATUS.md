# V150 · Scoped exact work evidence and live pre-acquisition screening

15 December 2026. Standalone opt-in extension of V149. Prior status
runs/v150_development/V149_STATUS.md. No changes to the original
term grammar, proof kernel, construction agenda, proof transport,
task names or previous runtime modules.

## 1. Exact pure-work evidence

`psolve/work_evidence.py`: a bounded ledger of immutable portable
work requests, registered pure operation + exact fixed scope binding,
identity, value. Lookup compares the typed portable wire format (not
Python's coarser equalities, e.g. True == 1); scope rebind with foreign
binding is rejected. Name, result, request and scope are different
concepts; identity is exact structural request, not semantic equality.
Cap 4096 retained records; at cap compute without retention, not a
false inference or unbounded cache. Measurements separated into
computations, hits, unretained, call-role counts and CPU. Recompute
ablation pays the same pure computations, verifies identical values,
retains identical portable rows, executes same symbolic queries and
commit protocol. Exact cache scope/bound operation is trusted host
infrastructure; not an untrusted code sandbox or self-derived operation.

`psolve/shared_task_evidence.py` reuses three exact pure work types:
- transport descriptor and content ID scoped to the immutable cohort
  and expanded syntax/depth;
- independently distilled primitive program scoped to cohort;
- typed named/primitive surface program scoped to exact lane registry.
  Compare the two independently constructed programs on every use.
  Across arms only identical cohort/expanded-key pure work is shared.

Lane head, local admission probe, full symbolic candidate window,
independent commit and consumption use the same evidence. The old
local floor 3, frozen name, policy horizon and ordinary named query
remain exactly V149. No new candidate selection logic. Full literal
prefix comparison is still independent of the named query. Whole grant
guard binds each current row to the correct prepared descriptor and
checks live status, actual record spec, exact program, result length,
negative disposition and improving score; before mutation, not a
memoized success of a mutable task-state predicate. Current request
must match head of grant. Actual consumption checks program again.
V147/V148/V149 exact output and event ledgers are the parity control.
Record mutation in adversarial test is not a supported external task
operation. This trust boundary assumes fixed context, registry and
authoritative completed proof records; no arbitrary semantic reuse
or speculative cross-context certificate transport.

When a lookup repeatedly requests the same calculation, counts reflect
pure computations avoided, not total engine instructions or proof checks.
Work evidence rows and aggregate work counters are ordinary portable
relations; an actual term task evaluates their totals separately
(diagnostic extra work not charged to graph runtime). On a generic
ordinary term evaluator test, seven requests for x*x+1 over 3 distinct
inputs require 3 computations / 4 hits (vs 7 computations); a separate
actual query selects evidence rows and dependent consumer computes 86.
Both paths exact same task events and evidence rows. Exact replay.

## 2. Frozen controls

Five workloads frozen before experiment: old_positive (exclude_affine
N6/7) and old_null (triple_band N6/7) at 4097 ceiling; fresh
exclude_nested, cover_asym (N6/7) and deliberately hard quad_mix (N5/6)
at forced 6145 ceiling. Same original 769/2305 retained pause phases,
128 trial quantum, certificate/optimization checker. Fresh atomic
control also compared against original legacy portfolio. Old matched
atomic comparisons reuse already established legacy parity and rerun
atomic graph, not new legacy timing. Compare old warm V148 always,
V149 economic, V150 shared and selected no-reuse ablation. Same names
and cost floor throughout; no retraining in primary. Keep task caps
separate from construction trial budgets.

Two implementation corrections transparently retained:
- quad_mix initial parse error (one missing closing parenthesis),
  corrected and encoding hash updated before any search trace.
- typed request equality review found generic bool/int collision
  in preliminary memo index. Actual lane keys are pre-encoded
  expressions, so pure counts/trace unchanged; corrected general
  index and recomputation equality to typed portable wire, preserving
  initial output files in pre_typed_key_fix/. Rerun shared/recompute
  and cold controls, adversarial test type identities. No policy/score/
  certificate/fixture change from identity fix. Use corrected CPU
  results, not the faster preliminary path.

## 3. Live pre-acquisition screen

Separate opt-in cold trials start with no name installed and the same
retained evidence lane population. First bounded 769 trial phase
proceeds atomically. Read exact request/event ledger; compute disjoint
possible administrative savings using existing generic grouping
mechanism (no synth/objective windows until admitted). Screen again
at existing nonforced 2305 limit if not yet attempted. Forecast
observed savings * historic 8.828ms/event * scenario horizon,
less historic 5.571s acquisition cost. This is explicit heuristic
and hypothetical 1/64 workloads, not actual future reuse guarantee.
Ordinary T setof selects admitted horizon rows in an actual separate
term population, independently checked against literal calculation.
Screen CPU includes trace extraction and query; no claimed constant
time overhead or zero-cost opportunity identification.

If admitted, induce leading-run labelled examples solely from actual
live events, call existing N.synthesize bounded grammar, independently
validate on 764 abstract cases (not train on abstract target), install
name at complete slice boundary and continue same retained lane,
proof and work stores. No prior name or target expression supplied
to initially untrained population. Compare complete mathematical
steps, decisions, exact proof request ledger, certificates and
phase/score results against atomic. Never re-run paid initial trials.

| Cohort / horizon | Screen checkpoints (trials; estimated saved events) | Synthesis | Final transitions |
|---|---|---|---:|
| old_positive / 1 | 769;16, 2177;218 | none | 758 |
| old_null / 64 | 769;0, 1025;0 | none | 74 |
| old_positive / 64 | 769;16 | 1, cost 3, verified and activated | 227 |

Positive acquisition learned from 74 distinct observation examples,
1285 candidate trials, rediscovered task_fragment_9670e443d9f2db5ad13d.
Independent 764-case validation passed. One admitted checkpoint uses
actual retained continuation; old warm V149 211 transitions, cold
227 (early atomic work already paid). Corrected diagnostic
screen CPU ~0.478 s, acquisition ~1.735 s; actual total graph/screen/
learning CPU 15.331 s. Cold horizon 1 declined twice without paying
synthesis (screens ~0.371 + 0.121 s), same 758 event count, actual
total 19.526 s. Null horizon 64 declined twice (each ~0.004 s),
74 transitions. Abstention can be wrong if opportunity only appears
later; no unbounded extrapolation or complete cost model. No general
autonomous objective generation or universally valid newly learned
commit strategies. This is a genuine decision before doing the costly
search, not proof of globally optimal economics.

## 4. Interpretation

We have shared a common representation of deterministic work across
parts of actual self-application, not invented a new mathematical
primitive. The existing independent proof checks are retained.
Reduced pure-work computations may still leave graph CPU dominated
by original agenda and proof checking, serialization and bounds.
Timing is descriptive, under parallel workload load. Negative
results retained. See summary and logs for exact measured comparisons.

| Workload | Trials used / requested | Atomic / V148 / V149 / V150 transitions | Atomic / V148 / V149 / V150 graph CPU s | V150 computations / hits |
|---|---:|---:|---:|---:|
| old_positive | 4097/4097 | 758/198/211/211 | 18.639/12.360/12.679/14.063 | 102/3807 |
| old_null | 4097/4097 | 74/74/74/74 | 16.976/16.678/17.436/18.782 | 5/13 |
| exclude_nested | 4450/6145 (exhausted) | 889/211/224/224 | 23.544/15.773/16.108/15.873 | 102/4551 |
| cover_asym | 6145/6145 | 109/109/109/109 | 20.485/20.795/21.304/22.586 | 8/16 |
| quad_mix | 6145/6145 | 119/119/119/119 | 47.815/50.398/46.894/46.215 | 16/32 |
| Total | | 1949/711/737/737 | 127.460/116.004/114.420/117.519 | 233/8419 |

V150 is ~3.1 CPU seconds slower than V149 in this descriptive
aggregate despite 97.3% hits on these selected pure operations.
No end-to-end improvement over V149 claimed. New exclusion nested
still an exclusion-like source; other hard families no fusion.
The new quad_mix at full 6145 trials matched legacy/atomic exact
proof checks and verified mathematical values (4 unique proofs,
4 reuses, one different-surface exact reuse). Legacy fresh CPU
12.820 / 20.218 / 49.019 s on nested/cover/quad respectively.
No general advantage over legacy.

| Ablation | Recompute pure work CPU s | Shared pure work CPU s | Recompute / shared total graph CPU s |
|---|---:|---:|---:|
| old_positive | 2.671 | 0.392 | 15.458/14.063 |
| old_null | 0.019 | 0.003 | 16.665/18.782 |
| exclude_nested | 4.620 | 0.746 | 18.510/15.873 |

These are corrected typed-key implementation measurements. Both
use the identical new evidence representation and decisions, so
the useful-cohort reduction isolates reuse rather than replacing
a mathematical algorithm. CPU measurements descriptive, not
statistically repeated independent timings; no-op difference much
larger than pure work CPU likely timing/load/other path variance.
All primary shared runs match V149 full task events, gates, query
results, proof work, final rows and exact mathematical trace;
new groups atomic also compare original engine. No paid proof
checks removed. Sharing is useful in an isolated layer, but typed
key encoding, duplicate requests to ledger, population snapshot
construction and general reasoning dominate remaining time.

## 5. Validation and next step

374 source-tree tests pass (6 new). Typed scope equality, cache cap
and no-reuse ablation, immutable result and purity error, bool/int
identity, and live cached-negative status/whole-grant tampering
checked. Four corrected matched shared replays and three corrected
no-reuse replays passed; three cold scenarios and generic term
evidence replay exactly. Quad_mix primary exact matching passed at
full longer trial allowance; long separate replay launched but
not required for frozen result (incomplete replay log excluded at
archive freeze; script provided). All inherited V149 manifest files
unchanged except six documentation files, original solver default
unchanged. Initial syntax error and type fix documented and retained.
Reproduce with PYTHONPATH=.:tests python -m unittest discover -s tests;
python tests/v150_experiment.py TAG MODE --replay;
python tests/v150_cold.py TAG HORIZON --replay;
python tests/v150_generic_evidence.py --replay.

Next: don't fit a different local threshold. Give portable immutable
task/term descriptors canonical IDs at construction and carry
references to already interned structural evidence in the population
(same exact identity semantics, no hash-only inference). Profile
portable key formation, repeated relation snapshots and query input
projection; derive general shared computations from actual control
query expressions/ledgers rather than register lane-specific cache
routines manually. Compare fully paid cold/warm graph cost, identity
tamper/alias controls and hard problem ceilings, retain independently
checked live grants and primitive fallback. The critical direction is
to make *the engine's own work representation* cheap enough to
reason over, not stack another mechanism on top of the same cost.
