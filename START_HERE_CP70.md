# PSolver — start here (CP70)

Latest cumulative research checkpoint: v212 CP70, multi-variable hypergraph discovery. The preceding public checkpoint was CP54. This branch preserves earlier versions and brings CP55–70 forward.

## Objective, not a rigid methodology

The central goal is autonomous structural discovery: start with generic executable primitives and the task representation, discover reusable structures/programs from experience, apply and compose them on new tasks, and improve the efficiency of that search. Do not require a developer-supplied structural adapter specific to the problem family. Treat historical methodology and artificial search restrictions as revisable design decisions, not as goals or reasons to postpone useful engineering. Keep exact root-proof replay, transparent resource accounting, and honest empirical comparisons so real progress can be distinguished from leakage or overclaiming.

## Where to start

1. [Full engine and run instructions](full_engine/README.md) — the exact CP70 source snapshot and learned book, separated from the historical repository.
2. [CP70 results and limitations](v212_self_application/docs/CP70_RESULTS.md) and [CP69 results](v212_self_application/docs/CP69_RESULTS.md).
3. [CP66](v212_self_application/docs/CP66_RESULTS.md), [CP67](v212_self_application/docs/CP67_RESULTS.md), [CP68](v212_self_application/docs/CP68_RESULTS.md) — the transition to reusable executable structural discovery.
4. [Canonical package](v212_self_application/strict_source/psolve), [experiment scripts](v212_self_application/engineering), [readable checkpoint evidence](checkpoints), [checkpoint archive inventory](checkpoint_archives/README.md). Older reports are in v212_self_application/docs.
5. Earlier historical charter/strategy explains the project origins, but the immediate goal above takes precedence over historical research procedure.

Run the new handoff demo: `python full_engine/run.py`. This is a small runner, not a new algorithm. It imports the trained book, solves a coupled integer system and replays the original root proof.

## State of the engine

CP55–65 extended the earlier structural self-application system through occurrence-level binding, hyperedges, interface programs, closure, feedback, frontier scheduling, compositional bindings, proof transfer, and a cold-view external challenge. Read each CP's result document for exact claims. CP66–70 built a separate experimental executable-discovery line on the strict package. Do not conflate gains in this line with a production-wide benchmark.

| Checkpoint | Main development |
|---|---|
| CP66 | Recursive executable discovery |
| CP67 | Higher-order discovery |
| CP68 | Collection-level discovery and reusable projections |
| CP69 | Metered adaptive search, learned callable methods and structural transformers |
| CP70 | True multi-variable constraint hyperedges, reusable section programs, joint cross-hyperedge projectors and witness reconstruction |

CP69's experienced solver scored 15/18 at 45k paid units and 16/18 at 500k versus CP68's 7/18 and 12/18. CP70 trained on 10/10 tasks, retaining nine distinct named section programs and two joint projectors. On its separate 16-positive synthetic evaluation it moved from 10/16 seed-only to 14/16 trained at 120k; both modes achieved 14/16 at 2M. Matched high-budget positive cases cost 67.2% less after training. A three-case cross-projector ablation scored 3/3 trained, 0/3 with learned cross projectors removed, and 0/3 cross discovery disabled at tight budget. At high budget, removal rediscovered all three, while disabled solved none. CP70 independently audited 65 original-task certificates and byte-identical reproduction. These metrics are from frozen, fresh, developer-authored synthetic families, not an external benchmark.

The current book is full_engine/learned_book.json. It incorporates CP69 main and method-isolation training (no evaluation-derived method) plus CP70 training. Preserve it; avoid accidentally resetting discovery history. Seed-only means the CP69 prior, not a blank engine.

## Recommended next step (CP71 or a larger implementation jump)

1. Generalize sections/projectors to jointly coupled blocks: variable sets, constraint sets, multiple outputs, and potentially multiple candidate solutions. Support arbitrary discovered arity rather than adding another task-family adapter.
2. Build a shared, cost-aware frontier over executable higher-order programs, partitions, hypergraph rewrites, and derived relations. Let utility and opportunity cost guide grouping and reuse. Preserve productive off-sample alternatives and exact root proof.
3. Attack the two unresolved CP70 cases: dense four-variable incidence and nonlinear product/linear coupling. A scalar-only single-output inverse architecture is the likely bottleneck; do not assume it is the only solution.
4. Test transfer to substantially different sourced constraint structures, then external problems, and recombine with the wider proof/discovery engine. Compare trained/seed-only/ablated modes where informative, but do not let repetitive procedural gates stop implementation.

Limits: extraction grammar, generic composition operators, probe schedule, empirical aliasing and proof checker are engineer-designed; higher-order methods and joint projections can be learned and reused, but joint multi-output solver induction is not yet demonstrated. Synthetic experiments cover at most four variables in CP70. Bounded is not impossible. No full legacy regression, Qwen run or general solver performance claim. Retain exact certificates and report the actual boundary.
