# V126 · Reusable parameterized reasoning procedures

15 December 2026. Standalone checkpoint based on V125. Prior status:
runs/v126_development/V125_STATUS.md. This version connects proof
optimization to portable executable procedure abstraction and synthesis
over existing procedure calls. No new trusted primitive inference.

## Implementation

- `psolve/procedures.py`: registered, bounded immutable procedure code
  with explicit input slots, prior-register references, linked sort evidence,
  typed numeric schemas and ordered result registers. Supports
  conjunct/unname/instantiate_one (using existing capture-safe rules),
  algebra and algebra_typed, equation, certified and explicit rewrite.
  Supports multiple outputs and whole selected joint dependency DAGs.
- `derive`, `from_program`, `from_bundle` independently replay verified
  sources, slice the union of target dependencies, remap root registers and
  abstract rule arguments. Numeric var/param atoms become consistently
  repeated holes local to each numeric instruction. Literals and operator
  structure remain fixed; each numeric certificate is rechecked in the
  hole calculus and instantiated only from actual premise patterns (and
  the selected site for a rewrite). Numeric holes must be bound by these
  inputs. No unbound fresh atoms or general binder substitution.
- Static direct-consumer input tags reduce binding domains; ordinary
  `dom_procedure_bindings` + `procedure_legal` set-of terms test exact
  applicability over reordered concrete assumptions. Explicit sort links
  must reference actual integer membership facts. A previously declaration-
  typed instruction still requires adequate declared sorts in a new
  context unless its procedure explicitly includes sort evidence.
  Missing sort, mismatching repeated hole, or wrong rewrite site rejects
  the binding, not the target proposition. Every concrete expansion checks
  actual primitive links with the unchanged kernel; final exported
  single-output and joint proofs replay without the procedure system.
- `compose` connects procedure results to later input slots and inlines
  only their checked primitive constructor definitions. `cse` merges
  identical instruction instances with identical mapped parents, guards
  and arguments. `prune` removes dead instructions. `optimize` uses the
  existing ordinary minimum and existential witness evaluation over
  five structural candidates (original, CSE, pruning and both orders).
  It minimizes instruction count among these candidates only. It keeps the
  root-slot interface; pruning can broaden applicability by dropping
  an irrelevant failed check, so equality is asserted only on original
  legal bindings. Not a general program equivalence or shortest-program
  theorem. Primitive work per instruction can differ; no elapsed-time
  inference from count.
- `synthesize_definition` builds an ordinary bounded proof-program goal
  using an existing procedure library as its only outer action family.
  The selected concrete source proof is replayed, abstracted, structurally
  optimized and checked again; the returned new procedure can re-enter
  the same library and be used in another synthesis. Unsupported
  abstractions are marked open even when the source proof succeeds.
- `Learner` stores caller-local successful proof sources, promotes
  definitions observed in two distinct source contexts through an ordinary
  maximum term. It does not promote from failed traces. This is a
  deliberately small evidence policy, not universal proof of applicability.
  The fixed example catalog contains explicitly selected checked
  definitions in addition to the independently promoted mixed definition.
- `Grammar(procedures=(...))` exposes each output as an ordinary
  synthesis action with a concrete binding. The action returns only the
  selected result's dependency slice. The other outputs and unrelated
  intermediate facts are not made visible. Scoped mode imports selected
  primitive steps with the existing stable register and isolation machinery.
  New grammar field omitted if empty to keep previous portable query
  formats compatible. `PSOLVE_PROCEDURE_LIBRARY` enables the optional
  catalog in ordinary reducer sessions; the previous learned-search
  allocation policy includes this new action family and has primitive
  fallback. Default mode unchanged.
- Explicit limits: at most 8 input slots, 32 instructions, 8 results,
  16 definitions per library, 16,384 candidate operand tuples per
  applicability query, existing 256-node conclusion cap and exact-ring
  limits. Budget exhaustion raises SearchIncomplete and is not falsity.
  No loops, branching inside a definition, recursion or general higher-order
  procedure interpretation yet. The procedure search and compilation are
  bounded, external to the kernel.

## Evidence

- Nine pre-implementation frozen transfer controls: 6 successful cases
  (one case has two target results), 3 rejected bindings. Distinct training
  and exposed transfer contexts; not a blind evaluation. Exact numeric
  repeated bindings, typed guard failure, compound substitutions, operand
  reordering, new wrapper labels, rewrite sites and scopes are tested.
- Mixed logical/algebra proof (unname plus transitivity) transfers with
  two unchanged primitive steps in one outer call instead of two outer
  actions using the existing transitivity lemma. Numeric atom substitutions
  may be compound polynomial expressions.
- Quantified logical procedure transfers to a new named subset/binder and
  changed bound 7 -> 11. Three primitive steps, one outer action. Ordinary
  reducer with configured catalog proves the positive size-2 example and
  the negative size-12 example under the bound 11; independent finite
  subset enumeration confirms both; each trace records one procedure call.
- A verified V125 joint five-step DAG is abstracted and applied to fresh
  renamed premises with a distractor; both outputs share five kernel
  steps. Selecting a single output in grammar costs four sliced steps and
  only that conclusion becomes visible.
- Composition: existing two projection procedures and existing
  transitivity procedure, each independently derived from checked
  source proofs, are called by the ordinary synthesis engine in three
  outer actions on a separate source context. Raw expanded code has
  five instructions, including two identical unwraps. Ordinary minimum
  selects four instructions after CSE. New definition proves the
  equivalent target in a fresh context via one outer call, four kernel
  steps. Explicit composition produces the same 5 -> 4 reduction.
- 140 automated tests (129 inherited, 11 new), independent V125 replay.
  V126 independent evidence replay covers 24 concrete kernel programs,
  3 abstracted source programs, 1 promoted definition, 1 optimized joint
  source, 14 positive synthesis queries, 2 structural minima, 9
  applicability queries, 6 joint transfer DAGs, 8 bounded nonconstructions,
  3 rejected-binding cases, 4 bound certificates and 2 reducer controls.
- All 12 fixed V124 controls retain 8 proofs and 4 bounded
  nonconstructions; identical outer action counts, kernel lengths and
  generated states using V125 grammar plus V126 procedure library.
  The certified rewrite-only transfer baseline is primitive-only; it
  is not evidence that the inherited rewrite scheme family could not
  perform that rewrite.

## Reproduce

From extracted V126:
```sh
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=.:tests python tests/procedure_experiment.py
PYTHONPATH=. python tests/replay_procedure_experiment.py runs/v126_development/procedure_experiment.json
PYTHONPATH=. python tests/replay_proofopt_experiment.py runs/v125_development/proofopt_experiment.json
sha256sum -c runs/v126_development/evaluation_freeze.txt
sha256sum -c runs/v126_development/FROZEN_SHA256.txt
```

## Next milestone

Treat the space of procedure definitions (not only their concrete calls
and a fixed set of rewrites) as an explicit search domain with contracts,
cost/coverage obligations, guarded alternative bodies and verified
relational equivalence. Learn when to choose/combine alternative
procedures without expanding search exponentially. Separate abstract
optimization completeness and concrete proof validity. Keep evaluation
on predeclared transfer controls, then add independent unseen cases.

## Numerical regression

With the same V125 macro, lemma, rewrite and proof optimization
configuration plus the five V126 test procedures, the 60 nominal 2-second
requests yield 48 completed / 10 timeout / 2 error; V125 final scheduled
run had the same counts. All 48 jointly completed results agree. O07 cap4
remains timed out with a changed partial value (318978017281 ->
320615896065). C11 cap4 remains timed out, as in V125. No speed or general
solve-rate improvement is established. Exact results and comparison:
runs/v126_development/v126_small.json and regression_summary.json.

```sh
D="$PWD/runs/v125_development"
PSOLVE_SYMBOLIC_LIBRARY="$D/v119_promoted_library.json" \
PSOLVE_LEMMA_LIBRARY="$D/promoted_information_lemmas.json" \
PSOLVE_REWRITE_LIBRARY="$D/promoted_shared_rewrites.json" \
PSOLVE_PROOF_OPTIMIZATION=1 \
PSOLVE_PROCEDURE_LIBRARY="$PWD/runs/v126_development/procedure_library.json" \
PYTHONPATH=. python tests/small_regression.py
```
