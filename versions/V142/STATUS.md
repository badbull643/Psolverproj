# V142 · Budget-aware composition and checked names

15 December 2026. Standalone from V141. Previous status:
runs/v142_development/V141_STATUS.md. Opt-in research module; original
evaluator, term grammar, proof kernel, V141 typed primitive catalogue,
verifier and default solver unchanged. The V140 local-dependency route
remains inherited.

## Motivation

A valid representable construction can have a long shortest reachable
path; a negative finite search must not be mistaken for a lack of
representability. Naming was introduced to preserve previously found
compositions and use them as building blocks. V142 separates the
search-level path length, fully expanded primitive DAG size, trial
budget, elapsed time and downstream proof/solve cost. It is not a
claim to complete search or to a smaller foundational operation set.

## Implementation

- `psolve/budget_naming.py`: resumable in-process typed agenda,
  retaining terms, observations, queued expressions and matching
  candidates. Advance at depth ceilings, cumulative trial limits,
  or monotonic wall deadlines. At the originally retained ceiling
  omitted expressions are not recovered; wall check occurs between
  trials. No false impossibility on cutoff. Observational quotient
  and register/agenda caps still limit reachability.
- Mine connected backwards slices of checked primitive DAGs. A slice
  can have repeated shared boundary expressions; these become one
  typed input, not independent holes. No source root names or data
  captured. Exact canonical fragment identity and primitive typed
  template checked. A repeated name is a search-level action of cost
  one, expanded primitive cost remains explicitly measured.
- Require distinct previously checked program identities. Mine only
  from two V141 selected programs (one universal one coverage).
  Rank repeated 3–5-node fragments (max 3 inputs, support>=2) by
  saved action occurrences and arity; reserve a slot for an
  intermediate name, cap 2. This is a heuristic library policy.
  The named goal is **not** trusted: expand to full V141 ordinary
  program, run the unchanged certificate and replay for each context.
- Exact in-process certificate cache: source, parameters, program
  content and verifier identity as canonical full key. Misses
  reconstruct context, construct proof and fully replay. Hit returns
  copy of immutable cached record. Mutable returned dictionaries
  cannot alter stored evidence. Optimize rebuilds clean context.
  No unverified import, persistent trust or context-generalized proof.

## Frozen comparison

Fixture tests/fixtures/v142_budget_naming.json frozen before engine
implementation. Search on fresh parameter instances of prior classes:
universal N7/N6/N6 and coverage N6/N6. This is parameter transfer,
not a test of entirely unseen classes. Same literal targets and
interface for both primitive and named variants. Cost ceilings
2,4,6,8,10,12; cumulative trial milestones 100,500,1500,5000,12000.
Per run max 12000 trials, 2500 registers, 40000 queue, 90 seconds.
Select by (rows, elements, expanded primitive DAG cost, discovery
trial), not named syntactic size. Verify every distinct selected
checkpoint winner on each context separately. Timing of concurrent
live runs is descriptive, not a controlled CPU-speed comparison.

## Search results

Both variants recovered **the identical expanded primitive program**
on each family. V142 universal training rows/elements 11/19; fiber
9/19. Score tuples below are (rows,elements,surface steps). Dash means
no eligible matching goal reached, not a proof of absence.

| depth | universal primitive | universal named | fiber primitive | fiber named |
|---:|---|---|---|---|
| 2 | — | — | — | — |
| 4 | — | — | 12,27,4 | 9,19,3 |
| 6 | 16,32,5 | 11,19,6 | 12,27,4 | 9,19,3 |
| 8 | 16,29,7 | 11,19,6 | 9,19,7 | 9,19,3 |
| 10 | 11,19,10 | 11,19,6 | 9,19,7 | 9,19,3 |
| 12 attempted | 11,19,10 | 11,19,6 | 9,19,7 | 9,19,3 |

| family | primitive first attaining final score | named first attaining final score | first checkpoint time primitive/named | primitive final | named final |
|---|---:|---:|---|---|---|
| universal | 3171 | 394 | 19.31s / 1.48s | 12000 trials, 77.58s | 11259 trials, 90.02s |
| fiber | 276 | 26 | 1.28s / 0.05s | 12000 trials, 85.85s | 10039 trials, 90.02s |

The first checkpoint times are upper bounds for time to discovery,
not exact times of the winning trial. Historical name acquisition
(V141 search CPU 16.30s and 10.37s) is not charged to those times;
separately measured verification and mining CPU ~0.186s in one run.
Named search gains discovery depth and trial count but increases
later branching: at depth 10 universal 7360 vs 4482 trials, fiber
9605 vs 2819. Named fiber also hits 40000 queue cap, so drops
candidates. Primitive runs hit trial ceiling; named runs wall
ceiling. All remain unresolved regarding exhaustive representability.
No improvement above depth 10 in these runs. All 18 distinct
winner/context checks (9+3 universal, 4+2 coverage) certified,
zero rejection. No candidate evaluation errors at final checkpoints.

Learned intermediate has typed input (family, comparison), output
family, template collect_family(F,not_row_filter(exists_other(F,C))):
3 actions, reused family input. Learned terminal suffix has typed
input (family, comparison, element_test), output goal, template
forall_family(collect_family(F,not_row_filter(exists_other(F,C))),
exists_element(E)), 5 actions. Both appeared in two distinct V141
programs. Named calls use ordinary construction functions; no new
kernel inference. The pure-naming ablation after the frozen runs
(exploratory, not a frozen test) obtains the same quality with
intermediate only: universal 8 surface actions at trial 1158 and
fiber 5 surface actions at trial 82. Terminal only: 6 actions at
trial 339 and 3 actions at trial 24. These are finite sample
results, not globally optimal shortcuts or guaranteed speedups.

## Transferred solve and exact evidence reuse

For the final named program, verify separately on C04 dim3/dim4 and
C11 L4/L6. With node budgets 300,1000,3000 run fresh construction +
verification + optimization versus one new CheckedStore reused over
the three requests. Both receive same expanded program and limits.
All 12 result records including searches and witnesses match exactly.
Cold store preparation is included. No search discovery costs included
in either repeated-solve arm; compare within a context with known
program. Source visits count explicit literal enumerations in
certificate construction and replay (not all evaluator operations).

| case | rows | node cap 300 | 1000 | 3000 | fresh vs reused source visits | fresh vs reused CPU, seconds |
|---|---:|---|---|---|---|---|
| C04 dim3 | 117 | 9..15 | 9..14 | 9..13 | 118098 / 39366 | 0.938 / 0.442 |
| C04 dim4 | 1080 | 18..51 | 18..50 | 18..49 | 3188646 / 1062882 | 24.418 / 10.525 |
| C11 L4 | 16 | 4..4 | 4..4 | 4..4 | 1536 / 512 | 0.044 / 0.022 |
| C11 L6 | 64 | 9..14 | 10..14 | 10..14 | 24576 / 8192 | 0.753 / 0.580 |

All four have one paid miss, two exact hits, one full verifier call
versus three fresh verifier calls; visits reduced by two thirds.
CPU is descriptive from one run, not a statistical speed claim.
C04 dimension four and C11 length six remain bounded unresolved,
not solved exactly by naming; C11 L4 remains exact. All output
semantics inherited. Cache savings are not proof transfer across
parameters or time; a change of context incurs a new proof.

## Interpretation and next step

Evidence supports longer search as an explanation of some misses,
and typed naming as a way to move existing useful compositions
earlier in the agenda. It does not establish that arbitrarily long
search becomes complete, nor that larger libraries improve full
search. Full named branching was worse, including a queue-cap hit.
The next step is to represent and evaluate budget allocation and
name activation/retirement as symbolic choices in the existing
engine, with a frozen unexpected-transfer corpus (including cases
where names are unhelpful), explicit discovery/proof/solve cost
ledger, and a primitive fallback. Do not add a specific operation
merely because a bounded run did not find a composition. The
current named route is opt-in and not yet connected to the V130
proof agenda or learned controller.

## Reproduction

From version root:
- PYTHONPATH=.:tests python -m unittest discover -s tests
- PYTHONPATH=.:tests python tests/budget_naming_experiment.py universal primitive
- repeat with universal named, fiber primitive, fiber named
- PYTHONPATH=.:tests python tests/summarize_v142.py
- PYTHONPATH=.:tests python tests/replay_v142_experiment.py
- PYTHONPATH=.:tests python tests/replay_v141_experiment.py
- PYTHONPATH=.:tests python tests/ablate_v142_names.py (exploratory)

The live study uses actual clock cutoffs, so replay takes recorded
consumed trial counts and checks all deterministic checkpoint
fields, exact matches, program evidence and transfer solves.
Historical timing is not a deterministic output.

Validation: 312 unit tests passed; inherited V141 exact replay passed.
V142 all four deterministic search replays passed (including named
wall cutoffs reconstructed at identical consumed trial counts),
including all saved checkpoint witnesses and named transfer results.
The original source files remain byte-identical. Experimental raw
records, replay commands, frozen fixture and hashes are included.
