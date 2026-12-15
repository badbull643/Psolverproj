# V132 · Context-sensitive agenda dispatch and resource-aware activation

15 December 2026. Standalone checkpoint derived from V131. Prior status:
runs/v132_development/V131_STATUS.md. V131's learned definitions, complete
forward curriculum and certified proof artifacts are preserved.

## Implementation

- **Opt-in dispatch:** `Grammar(context_dispatch=True, agenda=True,
  planning=True)` activates `psolve/dispatch.py` in the V130 agenda.
  Old descriptors do not acquire new fields; the default search and kernel
  are unchanged. Normal synthesis plan actions use the same checked path.
  For configured synthesis set both `PSOLVE_AGENDA_PLANNING=1` and
  `PSOLVE_CONTEXT_DISPATCH=1`. The full V131 library remains exportable
  via `PSOLVE_DEFINITION_LIBRARY=runs/v131_development/combined_definition_library.json`.
- **Rigid path index:** inverted bitsets over exact operator, arity and
  type-preserving literal tokens, to depth 4, for established facts and
  definition outputs. Holes and absent paths impose no condition; only
  definite rigid mismatches are rejected. Repeated variables, typed holes,
  sort guards and real unification remain the authority. Preserve original
  survivor order. Add checked facts to the index when appended to the archive.
- **Context closure:** after the unchanged logical/legacy/scoped leaf
  catalogue, compute a finite overapproximation of reachable statement
  tags from available facts, possible direct arithmetic outputs and
  certified definitions whose required input tags are reachable. Include
  **all symbolic trace statements** that can be imported, including internal
  proof steps, not only advertised outputs. An inactive contract cannot
  introduce the first missing input tag by self-support. This is a search
  dispatch condition, not a theorem of mathematical impossibility.
- **Static terminal filtering:** for tags that cannot be added by any
  reachable ordinary definition or direct checker, the checked leaf
  inventory is fixed. Remove an action if any such mandatory input is
  rigidly incompatible with every available established fact. This
  removes irrelevant contracts before repeated goal-specific unification.
- **Branch-local support:** after output matching, perform a bounded joint
  existence check on terminal premises using indexed candidate facts and
  the actual V130 sorted unifier. Preserve repeated holes across goals.
  Cache exact outcomes in alpha-normalized branch-local namespaces; do
  not import speculative bindings or facts. A guard may use at most 32
  unifications per query and at most the agenda trial limit in total.
  An exhausted or interrupted guard is UNKNOWN and passes through to
  ordinary search. Only a conclusive failure removes the action.
- **Portfolio assessment:** `psolve/agenda_curriculum.py` exposes
  `dom_agenda_portfolios` as an ordinary finite symbolic domain, with
  minimum and existential witness. Reuse V131's certified training-mined
  candidate pool, select subsets on its validation partition under fixed
  first-witness full agenda limits with dispatch. Reject portfolios with
  any proof or budget-open negative control; prioritize positive coverage,
  checked primitive proof work and information, then charged probes
  (agenda + leaf + guard), expanded states, index/closure counts, size and
  library work. Record every candidate subset, full query, proof archive,
  checks and deterministic costs. Proof and arithmetic verification can
  run without rescheduling; full reproduction re-runs all agenda and
  minimum queries, including status and resource counts.
- **Strategy-specific policy:** the chosen portfolio is additional agenda
  activation, not deletion or invalidation of learned knowledge. Retain
  the separate V131 forward library, and export each round's evaluated
  winning complete grammar in `agenda_selected_grammars.json`. Round two's
  original grammar already includes the two prior round-one definitions
  (V131's deliberate dependency-ablation setting), so selecting no *new*
  definitions in round two does not mean disabling that original library.

## Exposed frozen development experiment

`tests/fixtures/v132_context_dispatch.json` was hashed before implementation.
Reuses exact V131 candidate, validation and transfer partitions; those were
already exposed development controls. No claim of blind generalization.
The scope is V130's first-order syntactic partial-hole agenda, not arbitrary
symbolic semantics. Test each original and promoted grammar with and without
dispatch, holding limits fixed. The agenda selection runs before transfer
evaluation. Fixed-label stress cases vary the distractor count (0,4,8,16,24).

| Learned-library transfer case | V131 charged probes | V132 charged probes | V131 status | V132 status |
|---|---:|---:|---|---|
| Named chain | 20 | 15 | proof | proof |
| Scaled chain | 44 | 26 | proof | proof |
| Wrong middle | 878 | 105 | budget open | no plan |
| Missing guard | 1026 | 555 | budget open | budget open |
| Missing sort | 1026 | 444 | budget open | budget open |
| Triple chain | 27 | 23 | proof | proof |
| Wrong triple | 64 | 27 | no plan | no plan |
| **Total** | **3085** | **1195** | | |

Charged = ordinary agenda probes + initial leaf probes + additional
terminal-guard unifications. With all V131 selected additions active, this
is a 61.3% reduction on these seven controls. Main agenda probes alone
3075 -> 1132; expanded states 698 -> 607. Three positive primitive proof
costs remain 3,4,5 steps. No negative control produces a proof; two of the
negative searches still exhaust a resource budget. Index work is not free:
3765 rigid path lookups, 286 indexed features and 32 closure checks are
recorded separately; bitset operations and kernel/certificate costs are
not modeled as elapsed time. Five alternating cold-agenda timing samples
per problem are exploratory only: sum of per-problem medians ~370ms ->
294ms on the seven learned cases; several small or budget-open cases slow
down. Not a general runtime improvement or a statistical benchmark.

Stress with 24 irrelevant certified definitions: positive charged probes
27 -> 3, negative 75 -> 1, all 24 statically filtered. Positive proof cost
unchanged, no false proof. Library initialization still scales with library
size, including certificate decoding and feature indexing. The charged
probe count is not a runtime proxy independent of those costs.

| Agenda portfolio round | Subsets | Eligible | Added definitions | Positive coverage |
|---|---:|---:|---:|---:|
| One | 29 | 1 | 0 | 2/2 |
| Two | 67 | 41 | 0 | 1/1 |

The empty **addition** wins on both validation partitions. Round one all
nonempty additions encounter at least one budget-open negative control;
round two the certified additions fail to beat baseline's measured
lexicographic rank. This is useful evidence against indiscriminate
promotion: the original V131 forward portfolios still deliver 3,4,2 ->
1,1,1 forward actions and should not be discarded. Under the selected
agenda grammars, fresh charged probes total 587, all 3 positive cases
have proofs and all 4 negative cases finish without a plan in the
bounded grammar (not mathematical refutations). The same original
grammar without dispatch costs 1998 probes; full learned-library
legacy agenda costs 3085 probes. These are distinct ablations.
No statistical inference or transfer-dependent tuning was used.

## Verification and reproduction

194 unit tests passed (184 inherited + 10 new). V125-V131 stored proof
exports replayed. V132 replay checked 96 candidate portfolios
(279 validation evaluations), 71 additional paired/selected reports,
33 positive bundles in those reports and 30 negative-control runs with
no proof. The experiment records two ordinary portfolio minima. Numerical capped regression with V131 combined
library and dispatch enabled: 48 done, 10 timeout, 2 error; identical
statuses and all 48 completed results agree with V131. An unresolved
timeout's partial numerical value differs; no claim of equality for
timed-out partial data. Existing timeouts/errors are unresolved.

From the version directory:
```sh
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/dispatch_experiment.py
PYTHONPATH=.:tests python tests/replay_dispatch_experiment.py runs/v132_development/dispatch_experiment.json
PYTHONPATH=. python tests/dispatch_timing.py
PYTHONPATH=. python tests/summarize_dispatch.py
```
The separate numerical regression command is:
```sh
PSOLVE_DEFINITION_LIBRARY="$PWD/runs/v131_development/combined_definition_library.json" PSOLVE_AGENDA_PLANNING=1 PSOLVE_CONTEXT_DISPATCH=1 PYTHONPATH=. python tests/small_regression.py > runs/v132_development/v132_small.json
```

## Next step

Move from necessary-condition dispatch and global validation portfolios
to context-dependent, proof-producing strategy selection: alternative
cost models, adaptive action/definition scheduling and controlled
fair fallback for budget-limited goals. Evaluate learned macros with
relative support and reuse across diverse problem families, including
cases where a learned library actually improves full agenda performance.
The present selector is not a learned per-instance ranking model and
does not yet optimize arbitrary scoped/multi-output proof fragments;
the task curriculum is still caller-supplied. A negative bounded search
is never a mathematical impossibility proof.
