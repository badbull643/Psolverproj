# V144 · Evidence-priced selective name acquisition and longer solve budgets

15 December 2026. Standalone from V143. Previous status:
runs/v144_development/V143_STATUS.md. Opt-in research path, original
term grammar/evaluator/kernel, existing typed construction actions,
certificate transport and generic solver unchanged. Inherited
V142 reusable evidence and V143 hierarchical naming retained.

## Architecture

- New psolve/name_acquisition.py poses portfolio purchase as ordinary
  finite T optimisation and existential witness. Candidate portfolios
  all retain an independent primitive lane: P; P+intermediate;
  P+terminal-only; P+hierarchical (both names); P+intermediate+
  hierarchical (V143 round-robin). Terminal-only exposes only the
  previous flat terminal name, whose expanded template is identical
  to the hierarchical alias; it does not schedule the lower name.
  No new mathematical operations or proof rules, and no new names
  learned from the held-out data.
- Structural features: root interface mode, quantified transport
  signature, arity, Boolean presence of a fixed list of ordinary
  terminal operators. No parameter values, encoding identifiers,
  expected goal or target supports. For mixed prior cohorts varying
  features aggregate as -1; differing quantified signatures
  disallowed. Ordinary forall compatibility with root mode/signature,
  finite total Hamming distance over optional extra features;
  minimum nearest distance and setof neighbor IDs are recorded.
  If no compatible prior, preserve wider primitive-containing
  round-robin fallback rather than make unsupported prediction.
- Score each measured prior portfolio by its ordinal quality rank
  within that case, allocated trial count and repeated literal
  table acquisition entries. Minimize predicted sum of rank,
  prior allocated trials plus optional fee per named lane,
  setup entries and lane count, deterministic stable tie. Fee is
  a heuristic trial-equivalent surcharge, not an exact physical
  cost. Predictions are not proof. Censored prefixes conservatively
  penalized; do not extrapolate beyond measured work.
- Select one portfolio at task entry; live round-robin retains each
  chosen lane and uses the same V143 checked-pause policy. Not yet
  continuously reselecting names based on live observations. Original
  proof admission, transport replay and exact task-local ledger used.
  Each opened lane pays independent literal truth-table setup.
  Purchase and calibration decisions fully replayable ordinary T
  min/witness, not unrestricted controller program synthesis.
- Matching baselines: primitive pause; flat both names pause;
  terminal-only pause; V143 three-lane round-robin; learned
  selected portfolio. Same global 4096 trial cap, quantum 128,
  wall75s, depth12, register2500 and queue40000 per retained lane.
  Same pause policy patience8/min512/fairness1 (round robin).
  Full trial bounds are not completeness judgments.

## Calibration and accounting

Before implementation froze six new encodings, fixture,
historical prior program hierarchy and source trace hashes.
Seven prior groups = two V143 pilot cohorts and five V143 previous
held-out groups. Those prior records are now calibration, not
held-out. For fair same 3072-trial pilot prefixes, reused already
replayed primitive/hierarchy traces, plus intermediate prefixes
from two V143 pilot cohorts. Collected the twelve missing
intermediate/terminal-only prefixes afresh with unchanged
certificate checking. 45,968 historical prefix trials reused;
33,680 new successful pilot trials, 1,152 literal-table entries,
42 context certificate/rejection checks, 139.53s observed CPU.
First implementation failed to handle mixed syntax features in
two prior cohorts after executing 6144 terminal pilot trials;
logs retained, rerun with consensus/-1 rule. Those 6144 are
additional real paid trials; unavailable exact CPU. Total newly
spent pilot candidate trials 39,824. Earlier discovery and
historical paid acquisition not free. Calibration CPU ~0.718s.

For each group replay round-robin on exact retained recorded
prefixes of all five candidate portfolios (no actual new search
for simulations); ordinal rank uses observed checked quality
(rows,elements,expanded primitive DAG), never supplied answer.
All measured simulated portfolio paths stopped before prefix
censoring in this experiment. Nine policies (coarse/arity/syntax
features x activation fee 0/128/512) assessed by leave-one-prior-
group-out, using exact finite min/witness over rank sum, work
and setup totals. Coarse signature matching and fee 0 selected
(rank loss 1, 10240 allocated simulation trials; positive fee
alternatives loss 1, 10496 trials). Other feature families tied
at fee0; coarse selected by stable order, no evidence to justify
complex syntax distance. For unique prior orientation folds,
unseen-signature fallback applies; sample small. Positive fee
not justified by these calibration data. Trial allocation
objective already pays named lane trials, with setup/name count
tie breaks. No general speedup/payback claim.

## Frozen held-out acquisition comparison (six unseen encodings)

Each new encoding tested at two small parameters, including
arity-four independent universal chain and all quantified fiber
orientations. Prior outcome profiles and policy fixed before
opening these results. All modes reach the same checked quality
per task. Core results (candidate trials):

| task | checked score | primitive pause | flat pause | terminal pause | round-robin | selected | selected name |
|---|---|---:|---:|---:|---:|---:|---|
| pair_shell | (5,10,5) | 1152 | 1280 | 1280 | 1152 | 1152 | terminal |
| quad_balance | (4,16,5) | 1152 | 1280 | 1280 | 1152 | 1152 | terminal |
| cover_cycle | (11,22,4) | 922 | 1152 | 1152 | 1152 | 1152 | intermediate |
| avoid_windows | (5,10,6) | 1152 | 1152 | 1152 | 1152 | 1152 | intermediate |
| choose_exclusion | (7,14,6) | 984 | 1152 | 1152 | 1152 | 1152 | terminal |
| exists_relation | (2,2,4) | 338 | 692 | 686 | 1066 | 338 | none |
| total | quality equal | 5700 | 6708 | 6702 | 6826 | 6098 | |

Selective opens 11 vs round-robin 18 independent lanes; 960 vs
1584 literal truth-table entries (~39.4% reduction), versus
primitive 6 lanes / 528 entries. 728 fewer trials than RR
(~10.7%), but 398 more than primitive (~7.0%). All tasks first
attain common best by the first 128-trial primitive slice.
Thus model overbuys on easy cases. For each mode 12 successful
context certificate checks, 6 explicit context rejections,
no invalid candidate promoted. All 12 literal values replay
and result records preserved; optimization abstention remains
on unsupported quantifier orientations. Descriptive search CPU
sum primitive 14.90s, flat 22.50s, terminal 21.49s, RR 11.71s,
selected 11.39s, excluding historical discovery/paid calibration.
No controlled timing claim nor amortized payback demonstrated.
Do not promote this policy as default.

## Frozen progression-avoidance stress, unchanged generic optimizer

Transfer V143 checked arity-three program; independently reconstruct
certificate, check source and candidate families identical and
ordinary quantified obligation that each conflict itself violates
the original relation and every proper subset satisfies it. This
proves necessity of each individual row *within the same explicit
forbidden-support family form*: any equivalent such family must
include a forbidden subset of that violating row, and none of its
proper subsets can be forbidden. It is not a lower bound on the
size of all possible symbolic representations.

| N | explicit irreducible rows | node cap | bounds | expanded |
|---:|---:|---:|---|---:|
| 30 | 210 | 3000 | 11..14 | 3000 |
| 30 | 210 | 12000 | 11..13 | 12000 |
| 30 | 210 | 48000 | **12..12** | 32197 |
| 36 | 306 | 12000 | 13..16 | 12000 |
| 36 | 306 | 100000 (exploratory continuation) | 13..14 | 100000 |

All certificates, witnesses and generic branch-and-bound summaries
replay exactly. N30 optimum exact under unchanged solver; N36
still bounded unresolved. Each budget runs the inherited solver
fresh, not a resumed branch-and-bound heap. V142 CheckedStore
reuses exact context-bound certificate evidence, but optimizing
again still pays repeated search work. This is a genuine example
where representation was already adequate and a larger optimizer
budget closes the question, with no problem-specific algorithm.

## Secondary hard transfer batch (post-first-comparison, separately frozen)

The easy tasks all reach best early; to stress a construction
rather than reward tiny examples, freeze two further redundant
relation encodings after the first held-out run and before executing
them, hash the already fixed model, no training or policy
adjustment. Mixed singleton/quadruple universal conflicts and
nested covering fibers on larger small domains. Compare all same
pause modes using unchanged model and caps. See hard_freeze.txt.

| task | mode | checked score | allocated trials | literal entries | first common-best checkpoint |
|---|---|---|---:|---:|---:|
| mixed_quad | primitive_pause | (22, 82, 7) | 1536 | 192 | None |
| mixed_quad | named_pause | (9, 30, 10) | 1408 | 192 | 384 |
| mixed_quad | terminal_pause | (9, 30, 10) | 1408 | 192 | 384 |
| mixed_quad | round_robin | (9, 30, 10) | 2176 | 576 | 1152 |
| mixed_quad | selected | (9, 30, 10) | 1792 | 384 | 768 |
| cover_nested | primitive_pause | (8, 15, 7) | 1408 | 384 | 384 |
| cover_nested | named_pause | (8, 15, 7) | 1152 | 384 | 128 |
| cover_nested | terminal_pause | (8, 15, 7) | 1152 | 384 | 128 |
| cover_nested | round_robin | (8, 15, 7) | 1280 | 1152 | 256 |
| cover_nested | selected | (8, 15, 7) | 1280 | 768 | 256 |

Totals (two harder cases):
- primitive_pause: 2944 trials, 2 opened lanes, 576 literal entries, 1/2 matches best observed quality.
- named_pause: 2560 trials, 2 opened lanes, 576 literal entries, 2/2 matches best observed quality.
- terminal_pause: 2560 trials, 2 opened lanes, 576 literal entries, 2/2 matches best observed quality.
- round_robin: 3456 trials, 6 opened lanes, 1728 literal entries, 2/2 matches best observed quality.
- selected: 3072 trials, 4 opened lanes, 1152 literal entries, 2/2 matches best observed quality.

## Post-fit extremal frontier diagnostic

Use the first checked primitive candidate in each of the eight
groups. On each source certificate construct an ordinary setof over
source rows excluding strict inclusion-dominated rows, selecting
minimal/maximal direction from outer/inner quantifiers (hardest
row for outer forall, easiest for outer exists). Check existing
bidirectional transport obligations between source and extremal
family. No new inference rule, no use in the V144 policy.

All 12 core instances already equal their extremal source family
at first 128-trial checkpoint. Mixed_quad first checked primitive
checkpoint 256: retained row counts 8 and 14 versus extremal
3 and 6. Cover_nested first checkpoint 128: 4 and 5 versus
extremal 4 and 4. Diagnostic exactly replays. This suggests
stronger future activation signal: after a paid primitive probe,
test whether actual checked row family is already irreducible in
its proof-transport form, and activate names when there is remaining
representational slack, while accounting for primitive DAG cost and
proof/solve work. This is not yet a prospective policy test; do
not tune V144 post hoc on these results. Any claim of irreducibility
restricted to the admitted family form / inclusion transport.

## Next direction

- Keep primitive fallback and pause/round-robin controls. Test
  evidence-driven name activation using live independently checked
  extremal-row slack rather than historical feature prediction alone,
  with complete paid probe/verification accounting.
- Separate 'representation sufficient' from 'optimizer still open'.
  Implement resumable generic optimization agenda so extending node
  budget continues the actual retained frontier rather than paying
  overlapping branch-and-bound prefixes. Symbolically allocate
  budget between representation, proof, and solve phases.
- Hold out new problems where representation family is already
  minimal, where it is not, and where a different symbolic
  representation (not merely inclusion filtering) might help.
  No arbitrary new mega-operation.
- No default promotion of predictor; core tests overbuy and paid
  acquisition is large. Hard test is a separate exploratory batch,
  not retrospective evidence for general predictive performance.

## Validation and reproduction

From version root:
- PYTHONPATH=.:tests python -m unittest discover -s tests
- PYTHONPATH=.:tests python tests/acquisition_experiment.py pilot TAG
  (seven prior tags from fixture), then calibrate
- PYTHONPATH=.:tests python tests/acquisition_experiment.py heldout TAG
  (six held-out tags)
- PYTHONPATH=.:tests python tests/replay_v144_experiment.py
- PYTHONPATH=.:tests python tests/v144_hard_transfer.py TAG
  (mixed_quad and cover_nested, separately frozen, includes replay)
- PYTHONPATH=.:tests python tests/v144_progression_stress.py
  and --replay; tests/v144_progression_extension.py (exploratory)
- PYTHONPATH=.:tests python tests/v144_frontier_diagnostic.py
  and --replay; tests/summarize_v144.py --hard

332 tests pass (10 new). All twelve successful new prior prefixes
replay exactly; historical prefixes hash-checked against already
replayed V143 records; exact calibration, symbolic decisions,
thirty frozen held-out runs and ten secondary hard runs replay
including certificates and final solve records. Frozen stress
and exploratory 100k-node extension replay. Extremal diagnostic
replay passed. 705 inherited files byte-identical excluding six
top-level documentation changes. Full historical V143 live
experiment not rerun, preserved source, records and replay.
