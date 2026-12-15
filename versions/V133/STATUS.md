# V133 · Adaptive symbolic agenda strategy selection

15 December 2026. Standalone checkpoint derived from V132. Prior status in
runs/v133_development/V132_STATUS.md. Prior libraries, proof exports, and
ordinary symbolic capabilities are preserved. New strategy controller is opt-in.

## Implementation

- **Five checked strategy schedules** in `psolve/strategy.py`:
  `full` is the original V132-dispatched agenda; `lean` omits only a
  declared optional definition subset in a pilot; `leaf` uses original
  logical leaf rules (no ordinary/legacy definitions or direct checker);
  `direct` uses original enabled target-directed arithmetic but no
  definition, legacy or logical leaf enumeration; `macro` uses the
  original grammar but an action-count search heuristic (each completed
  definition call costs one heuristic unit, rather than primitive
  body length; established non-root facts cost one, roots zero).
  This changes priority only, never the primitive proof cost, proof
  optimizer, or logical rules. Ordinary agenda descriptors optionally
  encode `priority: actions`; primitive default omitted for compatibility.
- **First-witness staged fallback.** For any non-full preference allocate
  one quarter of trials, generated states, archive nodes and leaf trials
  (each at least one) to pilot; reserve the rest for original full grammar.
  If pilot fails, including a complete search within a restricted grammar,
  execute full fallback. Reclaim unused pilot capacity by subtracting
  observed trials/guard trials maximum, generated states, archive steps,
  and leaf trials from original envelope. This bounds each aggregate main
  and guard counter separately by the original trial cap, each other
  resource by its original cap. When any cap is too small to split, go
  straight to full. Depth and primitive checker limits per attempt remain
  unchanged; optimizer and indexing work are not wall-clock bounded by
  these counters. No pilot-derived assumptions or speculative bindings
  cross the boundary. Stop only on a checked proof or full attempt outcome.
  A budget-open or grammar-negative result is never a mathematical refutation.
- **Fit context routes.** Structural descriptors depend on target operator
  and immediate operand operators, available root tag sets, exact target
  visibility, and capped root count. No problem names, variable labels,
  coefficients, truth labels or transfer outcomes enter route lookup.
  Candidate feature maps: global, goal, roots, context and support. Fit
  a training-global mode, and separately the best empirical mode in each
  repeated feature bucket (at least two training tasks). Sparse/unseen
  buckets return the training-global mode. Store a canonical small route
  table with a fingerprint of the agenda-relevant grammar and bound
  optional definition identities. Unknown strategies, wrong grammar and
  malformed policy data reject; ablations strip stale policy.
- **Self-application through ordinary symbolic optimization.** Expose
  `dom_strategy_policies(descriptor)` as a finite ordinary domain. Fit
  five feature-map policies from all training counterfactuals; compare
  these with five fixed-mode schedules on validation. Rank results
  lexicographically: negative proof count (eligible must be zero),
  missed positives, budget-open negatives, checked proof work and
  information, conservative objective probes, completed expansion and
  completed index work, route complexity. Objective probes are actual
  agenda + guard + leaf probes for completed cases; unresolved cases
  are charged 2*original trial cap + original leaf cap rather than
  rewarded for running out of budget early. Actual counts also retained.
  Ordinary minimum and existential witness select the policy. Every
  evaluation stores descriptors, statuses, resource ledger, and full
  independently replayable proof archives.
- **Deployment.** Set `Grammar.adaptive_policy` to the canonical profile
  string, requiring context dispatch + agenda. The normal synthesis
  `plan` action invokes adaptive program construction and uses the
  original kernel and original-context proof bundle. Export complete
  `adaptive_grammar.json` plus small `adaptive_policy.json`; setting
  `PSOLVE_ADAPTIVE_GRAMMAR` to the complete grammar file takes precedence
  over other library/configuration environment variables. Explicit
  `strategy.run` supports single or joint target tuples and root
  availability. Ordinary A.select remains single-agenda inspection;
  adaptive policy is used by A.program or strategy.run. Deployed ordinary
  synthesis uses its inherited first-witness limits (512 trials, 128 states,
  96 leaf trials), different from the development 1024/256/128 envelope;
  no assertion that learned preferences are optimal at other limits.

## Exposed development experiment

Predeclared family/task fixture hashed before implementation. Train:
20 cases (two variants each of 10 families), validation: 10 cases,
transfer: 25 cases (20 variants plus 5 different compositions). Families
cover raw arithmetic/equations, named formulas, chain proofs, scaled
chains, mixed sign guard, wrong middle, missing sorts, scoped quantified
leaf and conjunction. Extra compositions: long raw chain, nested named
chain, late guard, Boolean root, joint shared proofs. Certified library
is built from prior V130 scale, sign, transitivity, bridge and scoped
definition plus all three V131 mined additions (optional for lean).
Original V132 full combined library is retained separately; this is a
controlled eight-definition grammar, not a run on all historical
definitions simultaneously.

**Evaluation correction:** during exposed development, the first
fixed-split implementation rewarded shorter budget-open negative runs.
Final version reclaims unused pilot resources and penalizes unresolved
cases at the full charged-probe upper bound, dropping unresolved cases
from expansion/index tie-breaking. This correction was made after an
initial exposed experiment, not pre-registered blind testing. Task
partitions unchanged; routes still fit on train only and model choice
uses validation only. See objective_correction.txt. No independent
statistical or external benchmark claim.

Validation chose `fitted_support` (four nondefault contextual routes).
Default lean. Raw two-premise inequalities and equations => direct;
single named-root inequality => leaf; scoped member/named bound =>
macro. Other contexts use lean. The three mined additions remain in
fallback and macro modes, so no definition is deleted.

| Strategy | Positive transfer proofs | Positive charged probes | All 25 actual charged probes |
|---|---:|---:|---:|
| Full | 21/21 | 467 | 3963 |
| Lean | 21/21 | 284 | 3728 |
| Leaf | 21/21 | 467 | 3969 |
| Direct | 21/21 | 487 | 3981 |
| Macro | 21/21 | 432 | 4222 |
| Learned contextual | 21/21 | 270 | 3714 |

Positive-only saving versus full: 197 probes (42.2%); versus strongest
fixed first preference (lean), 14 probes (4.9%). Across all problems,
actual charged probes fall 3963 -> 3714 (6.3%). Conservative objective
score 9171 -> 8974; cost penalizes every unresolved case equally rather
than rewarding unfinished search. All six schedules prove the same 21
positives with identical total checked work (114) and information (42).
Four negative controls remain budget-open in every schedule, no proof
produced. Full fallback invoked on the four adaptive negative cases;
no naturally occurring positive rescue with the final selected policy
on these transfers. A separate intentional forced direct-only pilot on
a named-chain problem reports no plan, then full original grammar finds
and verifies the proof. This establishes fallback function, not more
natural positive coverage. The final model remains fixed, not online
reinforcement learning or action-level policy within the agenda.

## Verification

205 unit tests (194 inherited +11 new). V133 full replay: 10 candidate
policies, 150 training/validation strategy schedules, 150 transfer
schedules (including five fixed controls and adaptive each), one forced
fallback, 415 total agenda attempts, 247 checked positive bundles,
54 negative schedules without proof. Replay verifies policy inference,
minimum/witness, all proof archives and deterministic counters. Historical
V125–V132 archived proof exports replayed. Numerical replay results in
summary.json: 48 done, 10 timeout, 2 error, unchanged statuses and all
48 completed values agree with V132. One timed-out partial value changed.
The experimental library differs from V132; comparison is regression
compatibility, not an isolated runtime measurement.

Reproduce from extracted version directory:
```sh
PYTHONPATH=. python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/strategy_experiment.py
PYTHONPATH=.:tests python tests/replay_strategy_experiment.py runs/v133_development/strategy_experiment.json
PSOLVE_ADAPTIVE_GRAMMAR="$PWD/runs/v133_development/adaptive_grammar.json" PYTHONPATH=. python tests/small_regression.py > runs/v133_development/v133_small.json
PYTHONPATH=. python tests/summarize_strategy.py
```

## Next step

Move from one fixed inferred routing policy per problem to measured
decisions during proof construction: reusable context/action utility
records, prioritized definition and goal selection, bounded exploration
and fair interleaving or resumable fallback rather than restarting.
Use the same kernel, resource ledger and separate train/validation/test
partitions. Add varied workloads where genuinely learned definitions
improve full agenda proofs and expand scoped/multi-output learning.
Current strategy policy space, feature maps, curriculum and resource
objective are designed by the developer, not invented autonomously.
