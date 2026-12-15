# V151 · Exact structural references and reusable object identity

15 December 2026. Standalone opt-in extension of V150. Prior status:
runs/v151_development/V150_STATUS.md. Existing mathematical engine,
task population, name learner, proof kernel, V150 evidence and whole-grant
guard are not modified.

## Direction
A repeated exact object should not need to be reconstructed and encoded
every time another operation refers to it. V150 shared the pure result,
but still paid for recursive request-key construction at each access.
V151 introduces local canonical structure, rather than adding a new
problem-dependent mathematical or policy operation.

1. `structural_identity.Arena`: exact type-tagged atomic keys and keys
   built from canonical immediate child slots for tuples/finite sets.
   Distinct typed portable data remains distinct, even with the same
   Python hash; equal children are physically shared across different
   parents. References are allocated tokens checked by object identity,
   never digest-only identity or cross-arena permission. The set ordering
   is local; the original portable encoding establishes portable identity.
2. `reference_evidence.ReferenceEvidence`: existing exact scope and
   evidence interfaces, plus an interface using retained operand refs.
   A hit resolves its local refs and indexes exact scope, operation and
   slots, without rebuilding the typed encoding. Misses still compute
   the original operation and record original portable request/digest.
   With arena cap exhaustion or unsupported local data, typed-wire
   fallback preserves the old semantics. No eviction, no unsafe alias.
3. `structural_task_evidence.StructuralPopulation`: optional live lane
   adapter. At first encounter seal legacy candidate surface and expanded
   syntax; retain exact immutable tree and reference. Each subsequent
   candidate use checks the live list wire against private copies;
   different or changed syntax cannot stand behind an old reference.
   Candidate references are bounded; the old mutable candidate object is
   not an identity proof. Same independent typed/primitive program
   equality, same query and literal relation comparison, same V150
   whole-grant check of current status, descriptor, rejection, score and
   result, same consume check. Arena cap 32768, candidate cap 4096/lane.
4. Ordinary term descriptor demonstration: different environment bindings
   share a canonical goal subtree; repeated descriptors share refs; all
   still go through actual ordinary Q.Population validation. A portable
   evidence relation is selected by a term task and a dependent consumer
   computes 86, same IDs, records and events in wire, reintern, carried
   implementations. This is not yet reference-based population admission.

## Measurement and independent controls
Frozen fixture, implementation and evaluation harness before the primary
experiment. Additional unfamiliar nonaffine residue-band encoding frozen
before its run; controls never retuned. V150 fixed learned name, economic
floor 3, same trial and resume caps. Every carried run compares full
steps, decisions, proof requests, certificate/results, mutable population
events, gates/fusions, final rows, work counts and portable evidence rows
against V150. Fresh controls first compare atomic tasks to legacy engine,
then V150 shared and V151 to the verified atomic mathematical trace.
The same actual ordinary cost-total task consumes portable ledger data.

Diagnostic ablations:
- V150 wire, V151 reintern every request, V151 carried refs.
- Arena cap zero exercises the V150 exact fallback in a live run.
- Cold acquisition uses same V150 bounded screening and naming, not a
  warm name supplied to the untrained population.
- Seven new unit tests cover typed equality, sharing, hash collisions,
  foreign/fabricated refs, capacity/fallback, repeated operation purity,
  changed agenda syntax and authoritative grant checks, and ordinary
  descriptor/dependency admission. Full final suite: see logs (381 tests).

## Results

Process CPU seconds (one run per cell; compare fresh wire runs where
available). V151 evidence-path subtotal = evidence evaluation CPU plus
candidate snapshot/ref CPU; the latter includes its own arena interning,
so do not add the arena CPU again. Depth interning outside this subtotal
is tiny. Full graph CPU includes all work performed inside experiment.

| Cohort | V150 wire graph s | V151 graph s | V150 evidence s | V151 evidence-path s | V151 computations / hits | Trials |
|---|---:|---:|---:|---:|---:|---:|
| Old positive, rerun | 11.922 | 11.702 | .375 | .067 | 102 / 3807 | 4097 |
| Nested, rerun | 14.779 | 14.443 | .573 | .077 | 102 / 4551 | 4450 |
| Old null, historical | 18.782 | 16.995 | .003 | .003 | 5 / 13 | 4097 |
| Cover asym, historical | 22.586 | 21.320 | .005 | .004 | 8 / 16 | 6145 |
| Quad mix, historical | 46.215 | 48.665 | .012 | .013 | 16 / 32 | 6145 |
| Fresh scaled nested N=8,9 | 35.033 | 33.522 | .661 | .087 | 102 / 6618 | 6145 |
| Fresh unfamiliar nonaffine N=6,7 | 22.402 | 22.734 | .007 | .007 | 11 / 19 | 6145 |

Old positive carried vs reintern: 7,462 vs 325,886 arena visits,
97 vs 5,288 intern requests, 183 canonical nodes on both. 48 initial
candidate seals, 1,331 retained-candidate hits vs 1,379 seals without
carrying. Work evidence rows and 211 graph events are identical.
Wire / reintern / carry graph CPU 11.922 / 11.830 / 11.702 s;
carry replay 11.909 s (so small whole-graph differences not robust).
Reintern evidence execution .144 s, arena .256 s, candidate .044 s
(nonoverlapping on this ablation), versus .067 s subtotal with carry.
Arena cap zero uses exact wire fallback; same task/evidence rows, graph
12.529 s initially. No interaction with proof budgets. A final bridge
correction reconciles local and fallback representations that have
identical typed portable wire (such as a Fraction subclass), checking
exact wire under the same digest before returning the prior record.
Adversarial forced digest collision rejects unequal request wire.

Scaled nested group: 1252 atomic events vs 262 shared/carry, 25 unique
proofs and 538 reused proof requests, all 6145 trials; legacy graph
parity, atomic graph 54.658 s, legacy 31.434 s. The event gain belongs
to reused/fused V150 task control, not V151. V151 merely reduces lookup
work while preserving every V150 event. New curved residue-band
problem: 112 events in every graph variant, 3 unique proofs, 2 reused
requests; no fusion, no improvement in construction quality. Exact
checks at both sizes and same final result at equal trial budgets.
Some runtime slight variation is expected; the unfamiliar case does
not profit from this representation. Quad case remains hard and is
slower than the historical V150 measurement.

Cold run: positive screen at 769 trials (1 group, 16 saved transitions
estimated), synthesis validated previously unnamed cost-3 query,
activation true, 227 graph events; null screen at 769/1025 no support,
no synthesis, 74 events. Both cold traces match V150 exactly after
excluding CPU fields. No new learned capability as a result of V151.

## Conclusion / next step

The representation change is successful on its limited target:
carrying exact objects drastically reduces selected repeated-key work,
without altering search, proof states or portable results. Local
improvement is not a theorem of general engine speedup, memory
reduction, more solved problems, or learned primitive discovery.
The old proof/task population still serializes descriptors, full snapshots,
and relation environments. V152 should generalize structural identity
to the common task construction and admission data path: compose
canonical parent objects from already checked child references, avoid
rebuilding portable identities when unchanged, carry reference-backed
relations across ordinary term tasks, while validating mutable
eligibility and proof status independently. Compare an actual ordinary
dependency workflow and challenging held-outs, not just the successful
exclusion family. Do not add a special mathematical operator or extra
control-policy constraints. Preserve exact portable graph semantics.
