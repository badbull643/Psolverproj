# CP25 — goal-directed structural program construction

Baseline: CP24 `2b7f31fb1b733f6ce029a6d63366db9f7badc2ca`.
This advances CP23 remaining work package 2 (B08, G03–G07), connects it
to CP24 typed names and heterogeneous tasks, and does not claim completion.
V210 immutable B architecture, scoped proof kernel, information,
representation, equivalence, recursive calls, selective economics and
meta-policy machinery remain in place. The mathematical library starts
empty. No mathematical helper/evaluator, finite-carrier enumeration,
mathematical algorithm, trained oracle or reference solution is added.

## Actual execution path

* `task/synthesize(anchor, input-types, input-values, output-pattern)` asks
  for a structural definition and a checked instance, not a supplied body.
  Patterns describe types, shared typed holes, exact-request receipt guards,
  tuples, tagged objects and exact dependent names. A repeated hole is one
  syntax binding and one checked B value; a name binds the exact prior
  checked receipt. Unknown types, reserved tags and wrong scope fail closed.
* Goal-first bounded syntax search links admitted typed input/projection
  leaves, generated tuple/record expressions, checked requests, names,
  typed callable composition, and checked payloads. Increasing syntax depth
  creates distinct executable candidates using the existing service-template
  language. Exact repeated request expressions share one register (not a
  semantic equality quotient). An exact request mentioned only in the
  target type is a guard, not a terminal or supplied answer. The implicit
  anchor is an available request, not a fact.
* Previously checked synthesized definitions and re-derived CP24 trace
  names expand the available signature grammar from a frozen memo prefix.
  No previous concrete output is imported as a value. Both fresh calls
  and whole generated programs go through the ordinary B task graph.
  Names remain usable as data; no new native host registry.
* The worklet attempts candidates sequentially, with checked guard
  failures or bounded unresolved/cycle/depth outcomes. The latter are
  telemetry, not logical exclusions. It retains alternatives and accepts
  the first checked matching result, not necessarily the cheapest.
  `evidence/synthesis` binds the original demand, bounded candidate
  provenance and actual service receipt; replay re-derives the candidate
  vector, checks register execution and output guards. Structural root
  result is `evidence_candidate`, never a proof of its anchor.
* `build/synthesize` permits a service to construct a nested synthesis
  demand from runtime operands. CP25 can compose multi-step programs
  and nest construction and execution; generation of arbitrary loops,
  recursion schemes, mutual recursion and conditional proof programs
  is not established. Existing CP15 and CP21 controlled recursion remains.
* For the actual dependent-return worklet, `construction_search: true`
  offers the exact lift/name receipt relation as a construction goal,
  opens the generated service, then uses the existing scoped return
  constructor. The legacy return route remains a fallback. Default false
  preserves the historical regression arm; do not claim universal benefit.

## Archive provenance

Targeted source re-review (see `audit/TRANCHE25_ORIGINS.json`): V130
planning/agenda and distillation, V129 exact proof-register CSE, V118
synthesis, V179 goal search, V198 repair, V192 B naming, V204 dispatch,
V208 induction, plus V128 contracts and V178 naming. These are recovered
structural design ideas, not transplanted mathematical implementations.
Old math candidate generation, finite masks, polynomial sorts and
computational/equivalence helpers stay excluded. This is not an exhaustive
new audit of every archived version.

## Bounds and limits

The current search is deliberately incomplete: syntax depth 4, 32 pattern
nodes, 12 alternatives per type/vector, 16 candidate definitions, four
acquired names in the most recent 24 eligible memo items, 4096 planner
syntax tickets per pass, and existing service, dependency, wall, memory
and paid bounds. Plans are materialized within a worklet at admission,
not fine-grained interruptible syntax enumeration; exact scheduling/checkpoint
replay applies at ordinary worklet boundaries. Limited projection depth and
static callable leaves mean higher-order output-callable closure is incomplete.
Candidate generation and repeated provenance replay incur paid overhead.
No acquisition catalogue persistence beyond the existing task/memo scope
is claimed for newly synthesized programs. No full proof search, proof
discovery, universal minimality, semantic equivalence, mathematical
generalization or cross-mission synthesis benefit is established.

## Acceptance

Engineering controls check shared holes, actual failed exact-identity
alternatives (even with equal result values), two-call typed composition
and exact CSE, reuse of a prior synthesized program and a trace-induced
program on distinct fresh inputs, nested synthesis from a service,
actual successful scoped return, and refusal to extract a target request
from a guard. Checkpoint continuation includes exact state, ledger and
event equality. Standalone control uses the exposed historical closed
failed-return wiring, not a discovery mission: both arms unresolved,
one checked synthesized definition and generated return, 56 versus 41
expansions, 6077 versus 9012 paid units in the observed control. The
construction arm is more expensive; no economy claim. Empty initial
catalogue and one existing proof-local host preserved.

See the CP25 control, regression and worker result files. Static inventory
is not an independent proof of isolation. Independent custody/freeze
gates are still pending. No primary mathematical experiment conducted.
