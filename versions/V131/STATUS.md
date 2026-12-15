# V131 · Proof-fragment mining and validation-selected learning curriculum

15 December 2026. Standalone checkpoint derived from V130. Prior status:
runs/v131_development/V130_STATUS.md.

## Implementation

psolve/curriculum.py automates a bounded learning round from raw
mathematical task contexts, not hand-selected successful proof fragments.

1. **Training proof construction.** Each training task is solved through
   the V130 checked agenda using a fixed bounded first-witness descriptor.
   Only successful selected primitive proof DAGs may be mined. Every source
   records its original context, target, descriptor, call audit and bundle.
2. **Sub-DAG mining.** Enumerate connected single-result backward cuts
   within each selected proof, including interior conclusions, not only
   whole final proofs. A cut's explicit boundary is every premise outside
   the included steps, including any derived intermediate and sort link.
   Reindex exact operations into a conditional local program; replay from
   the boundary. Keep the exact source cut and boundary registers and
   verify the original proof DAG, so these are not invented assumptions.
   Mine cuts of 2-5 primitive steps by default; max 256 cut trials.
3. **Recurring family and certification.** Group by coarse structural
   features (primitive operation multiset, boundary tags, output tag,
   length); pair only fragments from distinct original training contexts.
   Explore boundary permutations, anti-unify jointly via V128, directly
   abstract and certify the chosen source body's procedure (V126/V130),
   project and invoke on both observations. The grouping is only a proposal
   mechanism; the certified contract and concrete kernel remain authoritative.
   Retain evidence of recurrence, abstract certificates and concrete source
   invocations. Count distinct source contexts, not duplicate fragments
   from the same context. Default max 512 alignment probes, 16 retained
   candidates; exclude definitions already in active library.
4. **Validation-selected portfolio.** Enumerate compatible subsets of
   candidate definitions (including empty addition), default capacity 2 and
   at most 128 portfolios. Evaluate the fixed validation goals with the
   ordinary bounded FORWARD synthesis grammar, planning disabled, depth 1
   and 128 states. Maximize positive coverage first, then minimize total
   primitive proof work, used root information, synthesis actions, added
   definition count, and added library work (lexicographic objective).
   A proved negative control OR a negative control unresolved by the
   resource budget makes a portfolio ineligible. A bounded negative is not
   a proof of mathematical impossibility. A portfolio with no eligible row
   promotes nothing. Record all measurements, queries, cost/witness and
   selected definitions. dom_curriculum_portfolios exposes an ordinary
   minimum and existential witness over these finite measurements.
5. **Transfer and repeated learning.** Hold out explicit disjoint goal/
   context partitions from mining and portfolio fitting. After selection,
   evaluate fresh forward depth-one, deeper baseline, and original/promoted
   agenda paths. No test result feeds back into promotion in this experiment.
   Verify every positive result and audit the selected library. Use the
   complete selected portfolio in a second learning round, extracting
   larger fragments from newly constructed proofs. Verification reconstructs
   cuts, conditional proof, candidate certificate/invocations, distinct
   source counts, forward proof paths, cost and portfolio selection. Query
   re-evaluation separately reproduces bounded search statuses.
6. **Compatibility.** New learning module sits above the unchanged kernel,
   V130 agenda, and existing synthesis grammar. Export
   curriculum_library.json and combined_definition_library.json; the latter
   adds three selected definitions to the V128 combined library. Use
   PSOLVE_DEFINITION_LIBRARY pointing to either file and optionally
   PSOLVE_AGENDA_PLANNING=1. All previous descriptors remain portable.

## Predeclared exposed evaluation

Fixture tests/fixtures/v131_learning_curriculum.json hashed before
implementation. Raw training, validation, and transfer partition names
were predeclared. Tasks are explicit synthetic development controls, not
unseen statistical benchmark. Training tasks and validation goals are
provided by the caller; the miner does not choose an autonomous curriculum.

| Metric | Round 1 | Round 2 |
|---|---:|---:|
| Training proofs | 2 | 2 |
| Extracted fragment cuts | 14 | 24 |
| Certified candidates | 7 | 11 |
| Measured portfolios (incl empty) | 29 | 67 |
| Selected definitions | 2 | 1 |
| Validation positive coverage at depth 1, baseline vs promoted | 0/2 -> 2/2 | 0/1 -> 1/1 |
| Fresh positive coverage at depth 1, baseline vs promoted | 0/2 -> 2/2 | 0/1 -> 1/1 |
| Fresh negative controls producing proof | 0/3 | 0/1 |

A round-one selected three-step contract was an *interior* subproof
of both four-step scaled training proofs, discovered by enumeration
rather than supplied as a selected fragment. Round two uses the full
round-one library plus a prior certified mixed bridge; primitive leaves
are disabled as a deliberate ablation to test dependency on prior promotion.
Both second-round training proofs call the first-round definition.
Removing the first-round library in this restricted grammar leaves both
training cases unproved. The newly mined five-step procedure transfers to
a fresh three-edge named chain. Three certified definitions exported.

The deeper forward baseline can already establish all three fresh positive
goals: action counts 3,4,2 respectively; after promotion 1,1,1. Primitive
proof steps remain 3,4,5. This is demonstrated *action compression*
and bounded depth coverage, not discovery of previously unprovable
mathematical theorems. In the agenda strategy, the extra definitions
actually increase trials (positive controls 12->18, 30->42, 24->27);
some round-one negative controls become budget-limited. No claim of
agenda or overall speedup. This is a concrete cost to be addressed.
The promotion objective was forward coverage and primitive cost, not
agenda search overhead. Results in regression_summary.json.

184 unit tests (176 inherited, 8 new), all pass. Independent replay:
2 learning rounds, 38 fragment proofs, 18 certified candidate definitions,
80 source invocations, 96 portfolios, 279 validation evaluations (25
positive proofs), 20 agenda queries, 10 selected kernel DAGs, 3 deeper
forward controls, 3 fresh positives and 4 fresh negative controls,
2 prior-library ablations. Original V125-V130 experimental exports replayed.

Numerical small capped regression using the combined V131 library with
agenda enabled: V130 final 48 done / 10 timeouts / 2 errors, V131
48 done / 10 timeouts / 2 errors. All 48 jointly completed values agree.
No numerical runtime or coverage improvement established.

## Limits and next step

Single-output connected cuts from selected proof DAGs, max five internal
steps by default; boundary can be derived but must have exact proof
provenance. Two-example recurrent contract families, fixed bounded cut/
alignment/portfolio enumeration. Generalization limited to V128's
structural/scoped contract fragment and V126 representable proof bodies;
no arbitrary theorem induction or unbounded autonomous learning. Selection
uses lexicographic validation measurements under a fixed shallow
forward depth, not general mathematical utility. The fixed partitions
are explicitly provided and intentionally small. Negative gate rejects
inconclusive budget-limited forward validation, but does not prove
universal non-applicability. Agenda transfer budget failures remain
unresolved, not false.

**V132 priority: resource-aware portfolio and agenda scheduling.**
Use observed agenda search effort as a separate validation metric and
learn context-dependent definition dispatch. Index applicability and
target-pattern matches before spending search budget; prioritize fewer
relevant operations, measure guarded applicability/failed calls and
negative-case resource use. Select portfolios for both action compression
and agenda effort, with explicit transfer and budget controls. Then
extend mining to joint-result fragments and richer partially bound
scoped contracts.

## Reproduction

    PYTHONPATH=. python -m unittest discover -s tests
    PYTHONPATH=. python tests/curriculum_experiment.py > runs/v131_development/curriculum_experiment.json
    PYTHONPATH=. python tests/replay_curriculum_experiment.py runs/v131_development/curriculum_experiment.json
    sha256sum -c runs/v131_development/FROZEN_SHA256.txt

For capped numerical regression set the V125 macro/lemma/rewrite,
V126 procedure and V131 combined definition libraries,
PSOLVE_PROOF_OPTIMIZATION=1, PSOLVE_AGENDA_PLANNING=1,
and run tests/small_regression.py.
