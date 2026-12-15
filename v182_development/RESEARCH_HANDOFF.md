# V182 -> V183 research handoff

Read STATUS, V182_PROTOCOL, HARDCODED and full raw records. V182 protects
direct work and gates exploration; 13/20 vs V181 adaptive 12/20, same
direct 13, V180 witness has two unique successes. On 12 common solutions
V182 gate pays 21.36% less than adaptive, on 13 common with direct it
pays 72.88% more. Class checks (five deferrals across 162 attempts)
cost more with no coverage gain. A policy of only direct misses two
constructive witness successes; oracle union is 15/20 but not a solver.

**Most concrete new bottleneck:** case 10 V180 witness solved using
[(x+y), pair(x,z)], acquired as V182 offer 18 but never started because
all 8 constructed cursor slots already committed. Case 05 correct
representation x+y actually admitted but only 1792 candidate trials
(gated), best loss 1; V180 witness found actual solution at 4727 total
with different root-probe kernel/cap allocation. Note "same partition"
does not imply same cheap realization; these full-fiber alternatives
matter. Distinguish discovery, admission, realization, transport.

V183 suggested research, not implemented:
1. Bounded active slots, inactive/paused cursors with explicit memory
   cap, rotating/evictable slots; keep direct protected and retain
   all feasible offer metadata. Admission queue by novelty and estimated
   value, periodic guaranteed late-offer probes subject to available
   budget; compare irrevocable V182 cap to revocable cap on same cursor
   and fixed acquisition order. No permanent mathematical exclusion
   from loss.
2. Test a two-level portfolio that preserves V180 witness-priority
   exploration alongside direct without assuming that separate full-budget
   successes imply a shared-budget union. Compare same-kernel probe
   budgets, record counterfactual *posthoc* route diagnostics as such.
   In particular case 05 compare same feature independently across
   kernel/cap controls; case 10 check acquired offer becomes eligible,
   not hardcode its index/feature. Prior V180/V181/V182 cases exposed,
   excluded from fresh evaluation.
3. Reduce expensive class checks or replace with conservative cheap
   exact finite translations; charge them, retain mixed evidence;
   test whether admission churn rather than class exclusions is what
   matters. If ignored equivalent representative remains unprobed,
   do not claim sound completeness. No proof of equal grammar cost.
4. Freeze protocol/source before new tasks; obtain independent curator
   if possible. Include withheld structurally distinct cases, preserve
   controls and paired budgets/coverage; full inherited formal suite
   still outstanding. Later separate counterexample-guided refinement
   study on expanding finite grids. No universal theorem without
   symbolic verification.

Reproduce by reconstructing archive per archive_index.json; in extracted
v182_development check MANIFEST.sha256, engine_frozen.sha256 and
inputs_frozen.sha256. Replay records with PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=. python audit/replay.py; tests with PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=. python -m unittest discover -s tests -v. Re-run primary in a
new copy with results removed, never overwrite raw archived run.
