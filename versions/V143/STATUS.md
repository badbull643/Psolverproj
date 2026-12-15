# V143 · Hierarchical naming and symbolic budget allocation

15 December 2026. Standalone from V142; previous status preserved in
runs/v143_development/V142_STATUS.md. Opt-in research path. No change
to inherited implementation, ordinary term grammar, evaluator, proof
kernel, composition rules, proof transport, optimization backend or
default solver.

## Architecture

- `psolve/symbolic_control.py` mines connected slices of previously
  checked construction DAGs **after** compressing occurrences of a
  prior typed name. A repeated boundary expression is a single typed
  input. Prior names are matched by exact template unification; no
  literal source values or root identities are captured. The hierarchy
  checks content identity, type interface, earlier name links, shared
  holes, surface and expanded action count. Invalid/forward names
  rejected. Compiles to ordinary primitive templates for evaluation
  and requires V141 certificate + exact replay for verified goals.
- Recovered a common hierarchy from the two prior V141 checked
  programs: forall_family(previous_min_name(F,C), exists_element(E)).
  Three surface actions, five primitive action nodes. This is a
  factorization of the existing V142 terminal name, not a new
  semantic operation or a shorter one-call expanded proof. Both
  programs support it independently.
- Three independent live lanes: primitive, intermediate-only,
  hierarchical (lower + larger name). Lazy acquisition, retain
  accepted registers, observational quotients, frontier, proof
  ledger and cumulative trials across slices. Independent primitive
  fallback cannot be polluted by named observational deduplication.
  Pause or wall cutoff can resume with a larger cumulative allowance;
  an explicit force continuation bypasses policy pause. Retained
  register/queue/depth limits still prune; no impossibility result.
- Each allocation decision is an ordinary finite T.minimum over
  eligible lane rows and a pause action, with ordinary arithmetic,
  Boolean conditions, tuple scoring and quantification. The minimum
  and exact existential witness are preserved and replayed. State
  features include consumed trials, time since last slice (number
  of other slices, not elapsed seconds), recent checked improvement,
  and queue pressure bucket. Prioritize untried/starved lanes, then
  recent progress, then pressure and consumed work. Pause only with
  a checked incumbent, all available lanes tried, minimum consumed
  allowance and learned consecutive no-improvement threshold.
  Pausing does not certify that a better program cannot exist.
- This is finite symbolic self-application: decisions about the
  engine's own search are T problems. The controller grammar,
  typed adapters, slice size and features are still engineering
  choices, not unrestricted symbolic program synthesis. No
  integration into V130 proof agenda/default controller yet.
- Candidate winners are ranked by verified (rows,elements,fully
  expanded primitive DAG nodes), independently certifying every
  tried distinct improved program in that task (including explicit
  rejection). Cache within the exact task; no transfer of authority
  between parameter contexts. Final solve replays proof and checks
  ordinary projected value against literal small-domain answer.
  Optimizer may abstain even where the representation is certified.

## Frozen design and paid acquisition

Before code, froze fixture tests/fixtures/v143_symbolic_control.json,
five new encoding files, and prior name/program identities. Prior
V141 checked programs are the only source for hierarchical mining.
Actual calibration uses fresh pilot traces on V141 parameter groups,
not historical V142 trial data (historical traces motivate the test).
Two pilot groups x three 4096-trial lanes, 128-trial slices, paid
24576 candidate trials, 32 context checks and 105.26s measured CPU.
Separate observed checked-name mining CPU ~0.131s and symbolic
calibration ~0.172s. Earlier V141 search/name acquisition is not
included and is not free.

Six explicit candidate policies: patience 4/8/16 slices, fairness
2/4 lag, min trials 512. Simulate each policy over exact certified
pilot prefixes and use ordinary min/witness to choose, first
minimizing missing certified cases, then fixed prior-group
lexicographic quality, then total trial count. No held-out results
in calibration. Patience 4 policies stop with prior universal
score (12,24,5); patience 8 and 16 recover (8,14,10). The selected
policy is patience 8, fairness 2, minimum 512: 3840 total simulated
allocated trials across two pilot tasks, vs 5888 for patience16/
fairness2. All recover prior coverage score (7,14,7). These
simulation trial counts are not the paid pilot cost.

Held-out five new source encodings, each N5/N6, spanning independent
arity-three universal chain and all four ambient/selected
quantifier combinations; no reference support set or expected
goal supplied. Finite literal truth tables available for synthesis,
then independent transport and literal objective replay. Equal
global 4096 trial ceiling (across all active lanes), max retained
depth12, register2500/queue40000 per lane, wall60s per run. Static
controls primitive, V142 both flat names, hierarchical both names
all continue to cap or exhaustion. Adaptive can pause. Measured
CPU includes preparation/controller/verification during search,
then separately measured final solve. Baseline static controls also
use an ordinary forced one-lane allocation query per slice.
Concurrent wall observations are descriptive, not controlled
speed claims.

## Frozen held-out results

Quality = (retained rows, element occurrences, primitive DAG nodes).
All five adaptive results match the best final score seen among
the four modes. One named case is strictly worse than primitive on
expanded action count; all remaining quality scores equal.

| relation | best score | primitive full trials | flat full | hierarchical full | adaptive |
|---|---|---:|---:|---:|---:|
| triple_progression | (10,30,5) | 4096 | 4096 | 4096 | 1152 |
| cover_residue | (9,27,7) | 4096 | 4096 | 4096 | 1280 |
| avoid_fibers | (4,7,9) | 4096 | 4096 | 4096 | 2048 |
| choose_fiber | (4,6,9) | 4096 | 4096 | 4096 | 1792 |
| any_pair | (5,5,6) | 1130 | 1830 | 1830 | 1152 |

Adaptive total 7424 vs primitive full 17514 and named full 18214.
All five adaptive pauses are heuristic, not exhaustion. First common
best checkpoint totals primitive/flat/adaptive respectively:
128/256/128, 384/128/256, 1024/512/1024, 1152/256/768,
128/not attained/128. Thus naming was useful on some held-out
families, but adaptive is not consistently fastest to discover best.
For any_pair flat/hierarchy return (5,5,7) even after retained
agenda exhaustion, while primitive and adaptive certify (5,5,6).
This demonstrates search ordering/quotient effects. Two context
rejections in each static any_pair case; four in adaptive, all
explicit, never promoted. Other context checks certified. Across
adaptive arms 20 successful context checks, 4 rejections, 63
symbolic decision queries; final results checked on all ten
instances. Rest of count ledger in summary.json.

CPU sum of descriptive held-out runs primitive ~68.18s, flat
~93.97s, hierarchy ~93.26s, adaptive ~13.64s, *excluding paid
calibration*, including cold search and proof acquisition. Do
not infer general speedup from full-budget vs early pause alone;
matched early-pause controls below are exploratory.

## Matched-pause controls (exploratory, after frozen evaluation)

To separate search allocation from the advantage of simply stopping
early, apply exactly the calibrated pause rule to a primitive-only
lane, a flat-named-only lane, and a three-lane round-robin control
(fairness=1, ignore recent gain and pressure; same symbolic min
and pause). This comparison was added after inspecting frozen results,
not used to train or adjust the policy. All these runs also replayed.

| relation | pause primitive | pause flat | round-robin pause | adaptive |
|---|---:|---:|---:|---:|
| triple_progression | 1152 | 1280 | 1152 | 1152 |
| cover_residue | 1408 | 1152 | 1280 | 1280 |
| avoid_fibers | 2048 | 1536 | 2048 | 2048 |
| choose_fiber | 2176 | 1280 | 1792 | 1792 |
| any_pair | 1130 | 1152 | 1152 | 1152 |
| total | 7914 | 6400 | 7424 | 7424 |

Every mode here matches the best observed checked quality except
pause_flat on any_pair, which retains an extra primitive action
(5,5,7 rather than 5,5,6). Hence:
- Adaptive matches round-robin **exactly in trial totals and
  checked final quality** on all five cases. The adaptive policy
  does not earn promotion over the simpler allocator.
- Adaptive beats pause primitive by 490 trials (~6.2%) overall
  with equal quality, but loses by 22 trials on any_pair. Flat
  pause is cheaper on this corpus if one accepts its weaker
  any_pair construction. No uniformly winning scheduler.
- Most apparent full-budget speedup is due to early pause;
  maintaining independent lanes protects observed quality at a
  cost. No overall cost break-even claim after paid acquisition.
- Queue pressure/progress priority features not demonstrated
  beneficial beyond the round-robin control. The next target is
  selecting whether buying a name/lane is worthwhile at all,
  using prior evidence and paid probe costs, with explicit
  primitive fallback. Retain round-robin/pause as strong baseline
  and do not tune to these held-out cases.

Descriptive CPU sum of matched pause primitive ~21.79s, flat
~18.76s, round-robin ~13.21s, adaptive ~13.64s, excluding pilot
cost; not a controlled timing benchmark.

## Larger exploratory transfer

No new search, no policy fit, no expected support set. Execute and
independently certify the adaptive-selected ordinary programs on
larger parameter instances of the new held-out encodings, then
use unchanged optimizer where supported. Literal exhaustive
subset evaluation not attempted at these sizes.

| encoding | N | verified retained rows | source visits | optimizer |
|---|---:|---:|---:|---|
| triple_progression | 30 | 210 | 27000 | bounded 11..14 |
| cover_residue | 32 | 32 | 1024 | exact 3 |
| avoid_fibers | 20 | 2 | 360 | abstain |
| choose_fiber | 20 | 2 | 380 | abstain |
| any_pair | 20 | 17 | 360 | abstain |

All five certificate replays pass and the ordinary representations
transfer. Optimizer abstention for the three other quantifier
orientations is inherited, not solved by naming. Triple
progression N30 remains unresolved by the bounded solver.

## Reproduction and validation

From version root:
- PYTHONPATH=.:tests python -m unittest discover -s tests
- PYTHONPATH=.:tests python tests/symbolic_control_experiment.py pilot prior_universal
- repeat for prior_coverage, then `calibrate`
- PYTHONPATH=.:tests python tests/symbolic_control_experiment.py heldout GROUP
- repeat for five group identifiers in fixture
- PYTHONPATH=.:tests python tests/summarize_v143.py
- PYTHONPATH=.:tests python tests/replay_v143_experiment.py
- PYTHONPATH=.:tests python tests/v143_pause_controls.py GROUP (exploratory, includes replay)
- PYTHONPATH=.:tests python tests/summarize_v143_pause.py
- PYTHONPATH=.:tests python tests/v143_larger_transfer.py (exploratory)
- same with --replay checks larger transfer.

322 tests pass (10 new). All six pilot prefixes and twenty frozen
held-out searches replay exactly, including symbolic calibration
and decisions, proof evidence and final solve results. All fifteen
matched-pause exploratory runs replay exactly; all five larger
transfers replay. 618 inherited files byte-identical excluding
six top-level documentation changes. Inherited V142 full live
experiment was not rerun in this version; its original evidence
and replay code remain included. No new ordinary primitive.
