# V145 · Proof-guided name activation and resumable generic optimisation

15 December 2026. Standalone from V144; preceding status in
runs/v145_development/V144_STATUS.md. Research path is opt-in. The original
T grammar, evaluator, kernel, typed construction actions, certificate
transport, V144 acquisition model and one-shot generic solver are unchanged.

## Main changes

- `psolve/proof_activation.py`: after an independent primitive probe, replay
  the first checked candidate's certificate for every context. Construct
  the extremal row family of the literal source using ordinary setof,
  exists and forall with proper inclusion. Independently check both
  transports. The extremum is minimal or maximal according to the existing
  outer/inner quantifier orientation. With equality in every context,
  skip optional named lanes; with non-equality or unavailable proof,
  activate the same intermediate and hierarchical lanes as V143 RR.
  Never install the diagnostic frontier as an answer or a construction
  primitive. The policy is explicit, not learned or globally optimised.
  It is a row-family opportunity signal, not a syntax/work lower bound.
- `DelayedPortfolio` retains the original primitive lane, independent heap,
  checked ledger, allocation state and cumulative trial count. Optional
  names are lazy and appended without resetting stagnation. Activation
  once per probe, no ongoing retirement or adaptive repurchase. The
  policy does not replace the V144 historical acquisition implementation.
- `psolve/resumable_optimization.py`: retain the exact existing maximum
  search heap, incumbent, seen masks, serial order, conflict degrees and
  node count. Non-shrinking consumed-work budget, wall cutoff between
  expansions, one greedy initialization per session. Same branch ordering,
  child generation and packing upper bound as the one-shot generic search.
  Verified wrapper independently replays the full certificate once,
  supports existing unrestricted cardinality maximum and complement
  minimum, and checks every returned feasible witness in the original
  condition. Other objectives/shapes abstain. No serialized portable
  checkpoint yet; session is in-memory and does not replace count search.
  Existing MAX_NODES=100000 cap retained.

## Frozen held-out gate trial

Six new problem families, two parameter instances each. Before
implementation, hash-froze fixture, encodings, hierarchy and historical
stress inputs. Quantum 128, shared cap 4096, primitive probe cap 512,
same V143 RR pause/fairness, max cost 12. All first checked candidates
arrived at 128 trials. All four modes have same allocation budget and
pause rules after the probe; matched delayed control activates regardless
of evidence. No new learned names and no target program or expected
support family supplied.

| Group | Primitive | RR | Delayed control | Gate | Gate decision | Gate final score (rows/elements/primitive cost) |
|---|---:|---:|---:|---:|---|---|
| pair_gap | 1152 | 1152 | 1152 | 1152 | exact, skip | 12/24/5 |
| cycle_cover | 922 | 1152 | 1152 | 922 | exact, skip | 11/22/4 |
| existential_avoid | 984 | 1152 | 1152 | 984 | exact, skip | 6/11/6 |
| mixed_triple | 1408 | 2176 | 2176 | 2176 | slack, activate | 13/27/10 |
| nested_fiber | 1152 | 1152 | 1152 | 1152 | exact, skip | 5/10/6 |
| mixed_quad_gap | 2176 | 2176 | 2176 | 2176 | slack, activate | 10/20/10 |
| Total | 7794 | 8960 | 8960 | 8562 | 2 of 6 | |

All 24 runs completed, with no wall-cutoff or unchecked successful
representations. Replayed their full deterministic traces, activation
records, certificates and results. Every final projected objective
checked on the literal finite problem. Other quantified shapes abstain
from the generic backend. Gate preserves RR/delayed-control representation
quality for all six. Relative to primitive-only, mixed_triple has 33/87/7
vs 13/27/10 under the pause policy. Mixed_quad_gap primitive-only has
10/20/9 vs 10/20/10, a syntax-cost loss despite equal row family.
Neither observed improvement nor activation indicates necessity of names.
The explicit gate selected two of six. Early rows vs extrema:
mixed_triple 13/5 and 20/8; mixed_quad_gap 7/4 and 15/6.
The other four families matched the extremal family exactly in both
contexts. Exact-family checks are scoped to admitted transport forms.

Resource totals (primitive, RR, delayed, gate): trial counts above;
literal table entries 768, 2304, 2304, 1344; search CPU respectively
30.685, 26.081, 25.930, 28.116 s. Gate diagnostic CPU inclusive of
independent certificate replay and policy selection totals 0.048 s.
Gate saves 398 trials and 960 table entries against matched delayed
control (4.4%, 41.7%) but **CPU increases 8.4%**; independent lanes
have heterogeneous cost per trial. Pure primitive lower trial count
but mixed outcomes. No universal speedup, training/amortization,
or purchase optimality claim. Times descriptive, controlled exact
replays exclude timing fields.

## Resumable solve comparison

Primary frozen stress test: existing V144 progression sizes 30,36;
V143 larger_transfer's applicable progression 30 (duplicate problem
with independently saved certificate) and cover_residue 32.
All six prefixes match old one-shot result dictionaries exactly,
including masks, bounds, expanded, seen, open nodes and checked witness.

| Problem | Caps | Fresh expanded sum | Retained expanded sum | Final bounds |
|---|---|---:|---:|---|
| progression 30 | 300/1000/3000/12000/48000/100000 | 80694 | 32197 | 12..12 |
| progression 36 | same | 164300 | 100000 | 13..14 |
| V143 progression 30 (duplicate) | same | 80694 | 32197 | 12..12 |
| coverage 32 | same | 66 | 11 | 3..3 |

Size 30 retained CPU 0.897s vs fresh solve total 2.249s plus retained
verification/setup 0.052s. Size36 retained CPU 4.914s vs fresh 8.396s
plus retained verification/setup 0.068s. Fresh comparison already
uses the same checked certificate/context (i.e. no repeated proof
advantage credited to incremental nodes). Each resumed result checks
its witness and each fresh call does also. This is elimination of
restarted node work, not change of heuristic or improved bounds at the
same node budget. N36 unresolved at inherited 100000 cap.

Separate post-initial extension frozen before execution: all four V142
transfer certificates, caps 300/1000/3000, exact prefix replay.
C04 dim3 9..15 -> 9..14 -> 9..13; dim4 18..51 -> 18..50 -> 18..49.
C11 length4 exact 4 at all checkpoints; length6 9..14 -> 10..14 -> 10..14.
Fresh 4300 nodes vs retained 3000 for each of the three bounded
cases; six nodes per fresh checkpoint vs six retained for length4.
The C04 and C11 extensions test a different conflict family and
complement transport. No new primitive mathematical operations.

## Validation and reproduction

`PYTHONPATH=.:tests python -m unittest discover -s tests` (342 tests).
`PYTHONPATH=.:tests python tests/v145_experiment.py replay GROUP` for
each of the above six groups, `stress-replay`, and
`stress-extension-replay`. Random tiny conflict families compare
retained vs fresh exact statistics and exhaustive maximum truth,
test wall cutoff/resume, invalid masks/allowances, certificate tamper,
wrong context, unknown fallback and retained identities. All inherited
source modules unchanged; previous historical expensive run logs
included, not all rerun. Details and complete records in
runs/v145_development/. 

## Post-initial forced continuation: stopping policy matters

Separate `pause_extension_freeze.txt` frozen after seeing initial
hard-group outcomes but before running extensions. Resume the actual
primitive-only and proof-gated portfolios after reproducing their
original policy pause; force shared ceilings 2176,4096,8192.
No gate retuning. Check final projection/optimisation against literal
original at each phase. This is a diagnosis, not a new held-out cohort.

| Group | Mode | At pause | Cap 2176 | Cap 4096 | Cap 8192 |
|---|---|---|---|---|---|
| mixed_triple | primitive | 33/87/7 at 1408 | 13/27/10 | 13/27/10 | same, exhausted at 7159 |
| mixed_triple | gate | 13/27/10 at 2176 | 13/27/10 | 13/27/10 | same, cap reached |
| mixed_quad_gap | primitive | 10/20/9 at 2176 | 10/20/9 | 10/20/9 | same, exhausted at 7671 |
| mixed_quad_gap | gate | 10/20/10 at 2176 | 10/20/10 | 10/20/9 | same, cap reached |

This changes the interpretation of the initial trial: **mixed_triple
does not require naming**, since primitive-only reaches equal score
at the same 2176 shared trial allowance once premature stopping is
overridden. The gate also catches up in syntax cost on mixed_quad_gap
by 4096. Both long-run primitive-only lanes exhaust their actual
retained agendas before 8192, while gated portfolios reach the cap.
Neither control improves the final score beyond these shared early
ceilings. Proof-guided activation correctly detects a strict row
family opportunity, but does not identify whether naming, more
primitive search, or scheduling is best. This directly supports
the user's longer-search concern. Future priority: compare marginal
improvement per paid wall/CPU and operation/evaluation work, in
retained primitive/named search with proof-aware stopping and
fair continuation, not new specialized operations. The V145 gate
is not promoted to the default.

First checkpoint achieving the final score (not time-to-first-discovery
inside that 128-trial slice): mixed_triple primitive-only at total
1920, proof-gated at total 1152 (hierarchical lane, 384 of those trials).
Mixed_quad_gap primitive-only at total 1152; proof-gated at total 3200
(primitive lane, 1152 of those trials). Thus names/scheduling can help
or hinder latency to the same checked score, even when final quality
at matched caps is identical. This is 40% fewer allocated trials to
that checkpoint for mixed_triple but worse on mixed_quad_gap. It is
not a measured time-to-first CPU benefit. For V146, track first-hit
progress and charge actual evaluation work along the trajectory.

All four forced-continuation traces replayed exactly, including
initial policy-pause history, activation decisions, full paid later
steps, checks and final projected results. Source-tree 342 tests pass,
all 546 inherited run artifacts byte-identical and all 280 inherited
source/docs/fixture entries unchanged except the six project documents
updated for V145.
