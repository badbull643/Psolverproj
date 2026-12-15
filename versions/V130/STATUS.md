# V130 · Cost-ordered partial obligation agenda and plan distillation

15 December 2026. Standalone checkpoint derived from V129. Prior status:
runs/v130_development/V129_STATUS.md.

## Implementation

- **Partial obligation bindings** (psolve/agenda.py): match the requested
  result with a renamed output pattern from a certified definition. Each
  application uses branch-local, freshly namespaced numeric and display-label
  metavariables, exact first-order syntactic unification, kind checks, and
  an occurs check. Multiple pending input obligations share the branch's
  substitution. A missing intermediate can now be bound by a checked
  derived fact or by matching another definition's partially instantiated
  output, rather than only by original assumptions. The unifier cannot
  directly assert or evaluate a speculative hypothesis.
- **Cost-ordered explicit agenda**: bounded priority queue of pending goals,
  branch substitutions, and chosen proof recipes. Prefer more constrained
  pending goals; order branches by estimated additive proof cost and pending
  obligations, retaining alternatives subject to explicit limits. The ranking
  is a heuristic, not an admissible A* lower bound or a proof of global
  optimality; sharing can change actual joint cost. Exact repeated states
  are deduplicated; exact ancestor-goal cycles are rejected; deeper
  nonidentical recursive patterns are depth bounded. A shared bounded
  logical-elimination, legacy-procedure and scoped-root-call proof catalogue
  is generated once; ground exact-arithmetic requests are cached. The
  original roots and all checked derived facts are available as binding
  candidates. Only selected concrete calls are expanded, sorted links
  checked, and replayed in the original context. All archived edges are
  kernel-checked; exact proofopt recombination and joint cost selection
  remain separate from agenda ordering.
- **Ordinary term interface**: dom_agenda_proofs supports the existing steps,
  work, and support minimum/witness queries over the resulting checked
  frontier. Reports audit concrete definition-call links; verify_report uses
  the V129 independent archive/call and kernel verification. The normal
  plan action may use either V129 or V130. Grammar(planning=True,agenda=True)
  opts into V130; without('agenda') retains the V129 planner. Ordinary
  synthesis uses a bounded first-solution strategy (128 states, 512 trials,
  one completed candidate, 96 leaf trials), then minimizes in that recorded
  archive. This is deliberately not exhaustive. Standalone default: depth
  four, 2048 trials, 512 agenda states, 512 archived steps, eight solutions,
  256 leaf trials, and two logical catalogue expansion passes. Explicit
  resource/exploration limits are recorded; an open search does not
  establish a mathematical negative.
- **Plan distillation** (psolve/distill.py): take two to four distinct
  successfully replayed plans and their selected primitive proof DAGs,
  extract used source roots and reusable procedure skeletons with V126,
  explore root alignments, anti-unify their input and output patterns with
  V128, and directly re-certify a source procedure against the generalized
  contract. This is not fresh body synthesis. All source examples are
  independently replayed under the candidate contract before promotion.
  dom_distilled_definitions exposes ordinary finite cost/witness queries.
  Reports preserve source plans, candidate bodies, alignments, abstract
  certificates and concrete invocation witnesses. verify_record reconstructs
  the chosen candidate from its sources. Promotion is explicit, not
  automatic. Maximum 256 alignments and 32 distinct certified candidates.
- **Two-generation reuse**: the initial distilled three-step named-chain
  definition is exported, then used as a guarded operation inside another
  planning family alongside a previously certified bridge. Primitive
  elimination is disabled in that second planning grammar. These larger
  five-step plans are in turn distilled into another guarded definition.
  Both generations are transferred to untouched concrete contexts with
  fresh variables and labels; the new definitions execute by ordinary
  one-action synthesis with primitives disabled. The two exported bodies
  are in runs/v130_development/distilled_library.json.
- **Ordinary solver**: PSOLVE_AGENDA_PLANNING=1 enables the new strategy
  in the existing set reducer/procedure session. PSOLVE_BACKWARD_PLANNING=1
  alone retains V129. Prior grammar encodings are unchanged when the
  agenda flag is off. No new trusted inference rule introduced.

## Frozen exposed controls

tests/fixtures/v130_symbolic_agenda.json hashed before implementation.
V128/V129 certified definitions used as inputs; all source plan fitting
precedes generation of fresh distillation transfers.

| Control | Result |
|---|---|
| Hidden middle | V129 no plan; V130 derives a matching intermediate from named facts, 3 steps |
| Recursive hidden middle | V129 no plan; V130 binds an open intermediate via another definition, 5 steps |
| Joint shared guard | 3 shared steps vs 4 separate steps |
| Wrong middle, missing sort | No proof, no assumed intermediate or typing |
| Cyclic identity | Cycle rejected, no proof |
| Trial budget | unresolved_budget |
| Scoped root application | 3-step certificate, new domain/name |
| Distillation generation 1 | 2 source plans, 3-step certified reusable definition |
| Distillation generation 2 | 2 larger plans explicitly using generation 1, 5-step certified definition |
| New transfer | Both generations prove fresh targets in one ordinary guarded definition action |
| Ordinary set reducer | Bound 19 via planned action; size 2 feasible, size 20 infeasible; oracle agreement |

Fast first-witness agenda: hidden middle 9 trials / 4 expanded states;
recursive hidden middle 55 trials / 12 expanded states. Full bounded
agenda: 1310 trials / 374 expanded states for hidden middle and 2048
trials (budget-limited) for recursive hidden middle. Same selected step
counts in these exposed examples, not a general minimum guarantee.

176 unit tests (167 inherited, 9 new), all pass. Independent replay of
16 agenda minimum queries, 2 V129 ablation minima, 17 definition-call
audits, 12 kernel DAGs, 8 ordinary synthesis queries, 3 scoped snapshots,
2 distilled definitions, 4 source invocations, 2 fresh transfers and
2 ordinary reducer certificates. V125-V129 original experimental exports
replayed unchanged.

## Limitations

This is a bounded exposed development suite, not an unseen broad benchmark.
Metavariable unification currently supports only binder-free exact-ring
numeric holes and display labels in certified definitions. No semantic
unification, quantifier introduction, general existential witness
invention, or automatic induction of arbitrary rules. Substitution has a
2048-node visit cap. Scoped contracts are handled by checked original-root
calls and ordinary logical catalogue elimination rather than partial
binder unification; V129 and existing forward grammar remain selectable.
Legacy procedures are original-root calls. Direct arithmetic uses original
available facts and is not rerun for a ground goal already in the checked
catalogue. This can omit alternative cheaper-information proofs. Agenda
ranking and first-solution policy are heuristic. Exact minima are in the
recorded archive; no claim of globally optimal or complete search.
Distillation requires 2-4 distinct positive plans with a representable
abstract body and compatible used roots. It does not automatically learn
from failed cases or promote without an explicit request. V129's
scope/guard/typing boundaries remain.

## Next step: V131

Extend the self-application loop into a proof-carrying learning curriculum:
select recurring sub-DAGs and intermediate obligations from a set of
verified plans; generate candidate contract families and optimize their
portfolio by coverage, total proof work and information requirements.
Use fresh transfers, negative controls and ablation before promotion.
Feed the certified portfolio into a cost-aware agenda and track
generation-by-generation performance. Expand partial scope/domain
bindings only with explicit binder and typing checks.

## Reproduction

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/agenda_experiment.py > runs/v130_development/agenda_experiment.json
    PYTHONPATH=. python tests/replay_agenda_experiment.py runs/v130_development/agenda_experiment.json
    PYTHONPATH=. python tests/agenda_inherited.py > runs/v130_development/inherited_controls.json
    sha256sum -c runs/v130_development/FROZEN_SHA256.txt

For numerical regression use the same V125 macro/lemma/rewrite libraries,
V126 procedure and V128 combined definition library, PSOLVE_PROOF_OPTIMIZATION=1,
PSOLVE_AGENDA_PLANNING=1 and tests/small_regression.py. The regression does
not include the newly distilled library; its separate fresh transfer
controls demonstrate reuse. See runs/v130_development/regression_summary.json.

## Regression result

V128: 49 done, 9 timeouts, 2 errors. V129: 48 done, 10 timeouts,
2 errors. V130 first run: 49 done, 9 timeouts, 2 errors; final run:
48 done, 10 timeouts, 2 errors. All 48 jointly completed values in the
final run agree with each baseline. C11 cap 4 is time-sensitive and no
consistent completion-count speedup is established. The inherited
12 symbolic controls retain all eight positive proofs, including
named_equivalent_sign reduced from four primitive steps to two.
Three negative controls remain budget-exhausted and one depth-bounded
negative; strictness_not_inferred is now depth-bounded while missing_sign
became budget-exhausted. No new positive on these controls. Agenda
remains opt-in.
