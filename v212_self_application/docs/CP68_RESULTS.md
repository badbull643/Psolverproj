# CP68: callable collection transformers

## Implementation
The experimental collection VM supports tuple-valued collections of functions, indexing, partial binding, and callable-valued outputs. The search extracts every distinct numeric subgraph from the original equality's syntax graph, evaluates shared observations, and synthesizes scalar relations from generic arithmetic primitives and prior learned definitions. It tests counterfactual equalization of the equality's first two ports, then lifts invariant, nonconstant projections to callable-valued programs. The already acquired CP67 higher-order method must fit at least four non-anchor observations before a transformer may be named. Inheritance rebinds arbitrary ordered distinct extra ports. Existing named transformers can be invoked inside a new transformer. Final success still requires an exact proof of the original untransformed claim. No cancellation/denominator-specific recognition rule is supplied, and no oracle enumeration runs in the solver.

## Frozen experiment
All arms start with the same audited CP67 training book. Twelve synthetic training tasks and sixteen evaluation tasks were drawn after freezing source, generator, runner and prior hashes. Fourteen evaluation tasks are positive; two are negative. Each evaluation starts from its own isolated book clone; outcomes do not leak between tasks. Budget is paid deterministic operation-meter units, not wall time. The ablation drops only collection definitions and statistics while retaining the newly trained CP67/legacy book. Test cases are developer-authored synthetic families, not independent external benchmarks.

| Arm | Train proofs (/12) | At 45k (/14) | At 500k (/14) |
|---|---:|---:|---:|
| CP67 (same prior and training) | 3 | 0 | 3 |
| CP68 seed-only (same prior) | — | 1 | 11 |
| CP68 experienced | 8 | 4 | 9 |
| CP68 transformers removed | — | 1 | not run |

Training acquired two collection transformers using the prior learned difference projection: multiply by a selected callable, and divide by a selected callable. All four tight-budget experienced winners used inherited collection transformers. Three factored test successes disappear with ablation. Eight of nine high-budget experienced winners are inherited collection winners. The ninth is a legacy residual witness. The larger-budget seed-only arm solves two additional distinct-denominator problems, which the experienced arm misses. Training costs 2,630,513 vs 4,536,910 metered operations, but inherited-transformer scheduling reduces exploration on harder tasks. Future work should fix that opportunity-cost problem, not manually supply rational structures.

A standalone development control proves recursive transformer composition can solve a two-denominator rational equation. A fresh, bounded test (test-08, experienced at 500k) acquired a new transformer calling the learned division transformer; the resulting candidate was not a certified root. Thus recursive acquisition is demonstrated in fresh search, but fresh recursive solving is not yet established.

Both arms were rerun byte-for-byte. Independent Fraction-based oracle and exact replay audit passed for 40 root proofs (all train/test arms combined), including 29 collection winners (15 inherited). The audit also verifies 19 collection definition events (across isolated forks, not 19 distinct shared learned structures), 45 binding events, 14,116 source-subgraph observations and 1,362 scalar counterfactual observations. Zero false certification in this draw. Five development controls passed. A bounded negative is not a proof of impossibility.

## Limits and next step
The first two ports, equality diagonal criterion, syntax-graph extraction, scalar grammar and prior CP67 method are still supplied scaffolding. Counterfactual invariance is empirical rather than a universal equivalence proof. Only the original root is logically certified. Novel functions are learned through an existing acquired higher-order method, not arbitrary self-invented solvers on all possible domains. CP68 remains an isolated experimental runner, not integrated into the production engine; no full legacy regression or Qwen run performed. No remote repository update.

Next: combine inherited and novel discovery in a cost-fair portfolio, validate applicability using available graph evidence, factor out duplicate computations, and reward actual proof-producing utility instead of successful observation fits alone. Preserve a fresh synthesis reserve and benchmark under a shared budget. Then generalize acquisition of higher-order solving methods over transformed callable collections, rather than depending on the existing CP67 scalar method.
