# CP70 — multi-variable hypergraph sections and joint projections

## Implementation
CP70 adds a standalone hypersection_discovery module. It reads nested integer existentials and conjunctions of numeric equalities, extracts variable/constructor/identity incidence directly from source syntax, and gives each constraint a hyperedge over every dependent binder. Numeric subgraphs are executable functions of their locally incident coordinates. A discovered section is a content-addressed program receiving a collection of these functions and the remaining coordinate values, partially binding the port functions and applying previously acquired projection and solving programs. A generic callable substitution composes the resulting named section into other constraints and into the reconstruction of the original witness tuple. No Gaussian elimination, coefficient extraction, polynomial solver, supplied cancellation formula, domain scan or external solver is used.

CP70 also generates joint projectors by composing generic projections across pairs of hyperedges. It evaluates joint counterfactual equalizations of both incident pairs and searches for output invariance as one coordinate varies across several parameter contexts. A successful candidate adds a new reduced-support relation, without dropping the original constraints. The named projector may itself be reused on other source hyperedges. A shared-subgraph identity count prioritizes cross-hyperedge search; generic syntax-size estimates stagger new option admissions, and an exact task-local memo shares executable evaluation. All search is metered. Observational aliases are empirical, and only exact replay of the original nested existential claim certifies success.

## Frozen fresh evaluation
The starting book merges CP69's main training snapshot with the single higher-order method acquired in the CP69 method-isolation training snapshot (no evaluation-derived method). Source, generator, runner and prior hashes were frozen before a new random draw. All labels and oracle answers were separate from solver input. Ten synthetic training tasks and eighteen evaluation tasks (16 positive, 2 negative) include two-, three- and four-variable coupled linear constraints, both-sided equality, sparse and dense incidence, shared nonlinear or rational terms, and products. These are developer-authored synthetic families. Every test mode starts from a separate isolated clone; no learning between test records.

| Mode | 120k paid units /16 | 2M paid units /16 |
|---|---:|---:|
| CP70 seed-only (CP69 prior, no new training) | 10 | 14 |
| CP70 experienced | 14 | 14 |

Training solved 10/10 in 855,531 combined paid units, learning nine named section programs and two named joint projectors. All 14 experienced successes use inherited sections; four also use inherited joint projectors. The trained mode retained all seed-only successes at both budgets. Across the 14 overlapping high-budget successes, seed-only paid 1,019,987 and trained paid 334,999 (67.2% reduction). This excludes bounded cases. At tight budget, the 10 matched successes cost 200,091 vs 189,626 (5.2% reduction); training additionally brought four previously bounded cases within that budget.

Both sparse four-variable test cycles were solved in 23,496 and 23,548 paid units by composing four inherited sections. The dense four-variable case and the nonlinear product/linear case remained bounded even at 2M units. No false certification.

## Joint-projector transfer
The training engine discovered pairwise compositions of a previously acquired difference projection, with both addition and subtraction as generic arithmetic heads. The subtraction-based composition was acquired on the first shared-square training problem. It transferred to fresh square and rational shared-structure examples. This is evidence of learned cross-constraint elimination-like behavior, not a universal symbolic equivalence theorem.

The experiment preselected three positive shared-structure test cases plus one negative for targeted ablations. Cross-removed preserves all trained sections, drops learned joint projectors and their utility stats, but still allows novel joint projection discovery during the test. Cross-disabled preserves the trained book but disables joint projection exploration (ordinary section search remains).

| Mode | 120k /3 | 2M /3 |
|---|---:|---:|
| Experienced | 3 | 3 |
| Cross projectors removed | 0 | 3 |
| Cross discovery disabled | 0 | 0 |

| Fresh case | Cross-removed, rediscovered | Experienced |
|---|---:|---:|
| Shared square 1 | 210,989 | 29,101 |
| Shared square 2 | 240,761 | 29,104 |
| Shared rational | 185,734 | 38,948 |

The new joint projector is reused in each experienced case. Both original input constraints remain present after generating the derived relation. The trained mode also solves a fresh dense three-variable system using an inherited joint projector and three inherited sections at 48,220 units (seed-only 197,558). Exact root proof replay verifies the original multi-variable claim rather than the transformed claim alone.

## Audit
Five development controls pass. The complete result file reproduced byte-for-byte. The independent audit recomputes finite exact Fraction oracles, reconstructs original graph incidence and every logged reduction, re-executes all recorded observation and binding evidence in an independent exact closure evaluator, verifies naming and dependency hashes/lineage, reconstructs complete witness tuples and independently replays 65 certified original proof trees. Counts across training and isolated test runs include 180,425 port observations, 147,469 counterfactual checks, 34,092 method checks, 3,182 section bindings, 47 joint bindings and 555 construction-state transitions. There were zero false certifications; bounded negative controls do not prove impossibility. The 732 section and 20 cross definition events across all forks are not distinct persistent learned structures; the shared training book contains nine and two respectively.

## Limits and next direction
The grammar, equality/conjunction extraction, generic section substitution and pairwise cross-projection generator, probe order/batches, empirical invariance criteria, and resource scheduling remain engineer-designed. Sections currently use earlier acquired scalar-callable methods; CP70 does not learn a wholly new generic higher-order solver from a multi-variable task. The cross lane can compose derived relations with other edges but starts with pairs, and the learned programs produce one coordinate or one derived relation at a time. No universal elimination theorem is claimed; context validity is sampled, not proved globally, and aliases can suppress productive off-sample alternatives. Tests cover at most four variables and synthetic numeric equalities. No external benchmark, full legacy regression, Qwen run, production integration or remote repository update.

Next: move from sequential scalar sections to programs operating on jointly coupled blocks, allowing several constraints and output variables per discovered object. Learn variable/constraint grouping and applicability estimates from proof utility. Improve search economics and memoization for dense incidence, and synthesize nonlinear solving methods capable of branching into multiple candidate values instead of assuming a single inverse. Test new constraint families and independent external benchmarks.
