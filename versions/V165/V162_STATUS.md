# Psolver V162 — joint evidence allocation

**Scope:** opt-in finite maximum-avoidance root controller, based on V161 and the
complete V161 end-to-end challenge. All previous Python modules and historical
experiments are retained unchanged. See `V161_STATUS.md` and
`END_TO_END_REPORT.md`. This is a control experiment, not a new mathematical
primitive or a claim of unrestricted self-improvement.

## Why this version

V161's grid6/7 runs already had checked upper bounds 12/14 after recursive
cover acquisition, but spent 100,000 additional root expansions without
raising the incumbent or lowering the upper. A fixed external greedy extension
then closed the interval. A cover-only certificate replayed both exact answers
with no branch nodes. The bottleneck was allocation, not representability.

## Implemented

`psolve/evidence_allocation.py` wraps the unchanged V161 local recursive
controller with an actual root task population:
- feasible-witness tasks reuse the existing generic shuffled greedy operation;
  each returns a relation-bound feasible mask, checked directly.
- upper-search tasks retain the existing maximum-session frontier. Quanta
  start at 32 and double to the configured maximum. A deterministic
  checkpoint task independently replays the same requested search prefix
  with the unchanged V160 verifier. Live upper observations are provisional.
- cover acquisitions are offers over the unchanged recursive region grammar.
  Checked children may be named and used in multiple covers. A checked
  cover-only root uses the existing V160 zero-search proof form.
- joint offers compare expected endpoint improvement per estimated paid work
  using the existing V161 symbolic arithmetic/minimum term (gain in
  thousandths). Branch gain uses latest measured upper improvement with
  exploration floor; witness gain uses gap and unsuccessful-batch count.
  Initial branch probe is 32 nodes; witness batches start at 64 restarts,
  double on misses up to 256, and use distinct seeds; at most 1024 restarts.
  The policy is deterministic and identical across targets.
- Branch replay costs are reserved during execution. A blocked agenda with a
  redundant provisional upper may release that hold and reconsider other
  offers. Construction already paid is never refunded. A genuinely stronger
  provisional upper is not released by this rule.
- Independent combined certificate: exact relation binding, feasible mask
  and lower, existing named proof DAG and checked upper. A closed interval
  is exact only when the verified bounds agree. One root per controller;
  incomplete results are returned honestly.

No new T operator, no special geometry/field formula, no modification to
branch law, original projection/transport, proof checker or local solver.
V162's new wrapper still contains host orchestration and hand-written
exploration priors. Root policy has not yet been synthesized by the engine.

## Results

Same original four avoidance-cardinality problems, no target optimum
supplied. Cold grid6/7 independently rediscover a generic representation
from literal terms (1536 trials each). Cap3 and interval29 independently
recheck saved V161 representation certificates to isolate the root change.
For all four, fresh DAG replay, literal witness and separate exact original
projection verify the result. The generic representation proof is not
selected jointly with root control yet.

| Case | V161 initial interval | V162 final | V161 nodes generated | V162 nodes generated | V162 proof replay nodes | V162 proxy paid |
|---|---|---|---:|---:|---:|---:|
| grid6 | 11–12 | 12–12 | 100128 | 512 | 0 | 37920 |
| grid7 | 13–14 | 14–14 | 100128 | 2048 | 0 | 125856 |
| cap3 | 9–9 | 9–9 | 76038 | 75942 | 75910 | 4893336 |
| interval29 | 11–11 | 11–11 | 17248 | 14699 | 14603 | 981732 |

V161 initial optimization proxies (not including its later greedy extension):
6404224, 6404352, 4863360, 1103872 respectively. V162 includes additional root
metering, so proxies are not exactly the same accounting; node counts are
directly comparable. Cap3 wastes the entire 1024 witness-restart allowance,
but root search remains essential; total proxy roughly 0.6% higher. Interval29
also uses 1024 non-improving restarts, but a short-pilot cover is chosen and
reduces proof expansions. Grid6 needs 448 new restarts, grid7 960.
Grid proof DAGs have one 64/128-entry table respectively and no branch replay.
The root visits 512/2048 expansions, all discarded at completion. This is not
claiming zero search occurred.

## Negative controls / causality

Same 192000 proxy and 3000 branch cap, same checked grid representation,
same V162 policy except witness restart cap 0 versus 1024:
| Case | Disabled | Enabled | Disabled nodes | Enabled nodes |
|---|---|---|---:|---:|
| grid6 | 11–12 | 12–12 | 2913 | 512 |
| grid7 | 13–14 | 14–14 | 2835 | 2245 |

Before the generic redundant-replay-hold amendment, grid7 enabled was
13–14. It had a 72384-unit hold for a stalled frontier with upper14,
blocking all further offers despite checked cover14. Releasing the redundant
hold re-admitted a new witness batch, closing the gap at 132984 paid work.
The before/after artifacts are preserved; the main policy was unchanged
apart from this posthoc resource-liveness rule. Control deliberately
reuses the original target, and is not independent holdout evidence.

Coupled35: exact15, 31 constructed/replayed nodes, 4264 charged units
(including root initialization and witness checking); V161 same 31 nodes.
Random unstructured seed160 n60, seed161 n55, new holdout seed162 n48:
V162 [16,23], [17,23], [16,18], all unresolved; V161 and direct 3000-node
posthoc comparisons give identical intervals. V162 performs fewer branch
expansions under its stricter accounting (2875,2885,2859). No general
advantage on unstructured instances established.

## Scope of cost proxies and limitations

One unit per root greedy point offer (including branch initialization and
selected root replay initialization), one per inspected root witness conflict
(conservatively count all conflicts), 32 per branch expansion/replay, one per
local table entry/replay and restricted assignment/recheck. Does not count
candidate scoring, local greedy ranking/initialization, induced relation
construction, hash/checkpoint/compile/policy overhead, provenance checks on
the original literal predicate, or the independent external replay (reported
separately). No seconds conversion and no universal speedup claim.
Repeated deterministic seed work is charged; restart batches do not yet keep
a single persistent RNG stream. One root task may give way to another when
a checked cover strengthens the bound, preserving its spent work but not
migrating the frontier. Source acquisition and representation coordination
remain in inherited stages. Partial root branch checkpoint creation currently
replays from scratch, not a succinct incremental proof. Promotion remains
host-mediated. Task scoring priors are empirical and not proof facts.

## Reproduce

From this version root:
```
PYTHONPATH=.:tests python -u tests/v162_experiment.py all
PYTHONPATH=.:tests python -u tests/v162_compare.py
PYTHONPATH=.:tests python -u tests/v162_ablation.py
PYTHONPATH=.:tests python -u tests/v162_verify.py
PYTHONPATH=.:tests python -m unittest discover -s tests -p 'test_*.py'
```
See `runs/v162_development/` for population traces, source and combined
certificates, before/after budget-ablation, controls, logs and source checks.

## Next

Move more host coordination into the ordinary population: persistent
resumable evidence tasks and budget holds, adaptive allocation based on
measured outcomes (learned/encoded rather than fixed gain priors), explicit
representation acquisition offers alongside upper/lower objectives, and
named policy fragments that can transfer to held-out problems. Preserve
independent certificate checks. Test longer and broader problem families;
do not claim a general mathematical discovery engine on these results.

Final corrected worktree regression: 473 tests passed; legacy ResourceWarnings about unclosed encoding files are retained in the log. Fresh replay checked all eight primary/control and four ablation certificates.
