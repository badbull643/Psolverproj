# PSolver CP70 — start here (17 December 2026)

**Publication status:** This branch was created from the last confirmed GitHub solver revision, CP54 commit b623d227644fed76efd6703d2c8452ac921e7127. CP55–70 were developed and tested locally. This note is a handover guide, NOT a claim that the CP70 source has already been pushed. The full source/evidence payload is in PSolver_CP70_handover.zip, provided separately in the originating chat. The connected GitHub API cannot directly transfer that local archive, and the local container cannot resolve GitHub. See upload instructions below.

## Objective
Autonomous structural discovery: discover useful mathematical representations, executable constructions and higher-order methods from elementary operations, not supplied domain-specific algorithms. Allow learned programs to accept and produce programs, and compose recursively. Do not perpetuate arbitrary fixed representation/depth/width limits; regulate discovery through computational budgets. Preserve exact proof verification, scope/type validity and honest work accounting. A bounded search is not a proof of impossibility.

## Current engine
CP70 is a standalone experimental route, not yet the legacy worker default. It extracts incidence hypergraphs from nested integer existentials and conjunctions of numeric equalities. Subgraphs become callable functions of their incident coordinates. Learned sections take callable ports and remaining variable values and construct candidate eliminated coordinates. Joint projectors synthesize reduced-support relations across constraint hyperedges. Original constraints are retained for derived-relation searches; the original root claim must be checked by the proof kernel. Observed invariance is empirical, not a general equivalence theorem.

Read the consolidated payload in this order:
1. psolver_cp70_handover/START_HERE.md
2. psolver_cp70_handover/full_engine/README.md
3. psolver_cp70_handover/full_engine/psolve/hypersection_discovery.py (CP70)
4. adaptive_collection.py (CP69), collection_discovery.py (CP68), relational_discovery.py (CP67), universal_discovery.py (CP66) in the same package.
5. base_objects.py, base_engine.py, scoped_proof.py, proof_rules.py, reasoning.py for the exact foundations.
6. psolver_cp70_handover/CP70_RESULTS.md and checkpoints/ for the recorded experiments.

## Evidence and status
CP66 introduced recursive local synthesis. CP67 acquired a higher-order affine method: eight learning-dependent fresh wins under matched tight budgets. CP68 acquired function-transforming programs for rational/factored equations. CP69 improved exploration allocation and recursive transformation discovery: 15/18 trained versus 10/18 seed-only at 45k operations; 16/18 versus 15/18 at 500k. CP70 extended discovery to coupled multi-variable constraints.

CP70 matched positive tasks (16), with two additional negative controls:
| Mode | 120k work | 2M work |
|---|---:|---:|
| Seed-only (CP69 inherited book) | 10/16 | 14/16 |
| Experienced | 14/16 | 14/16 |

Training certified 10/10 and acquired nine named sections and two joint projectors. Three targeted shared nonlinear/rational tasks: inherited projectors 3/3 at 120k, projectors removed 0/3 at 120k and 3/3 at 2M, joint discovery disabled 0/3 at both budgets. Across the 14 overlapping high-budget successes, training reduced evaluation cost by 67.2%, excluding training. The archived audit replayed 65 root proofs, zero false certifications, and byte-identical reproduction. Dense four-variable and harder nonlinear product systems remain bounded.

All current CP70 benchmark families are developer-generated synthetic numeric constraints. The graph extraction, grammar, probe selection, scheduling and section/substitution scaffolding remain supplied. Only original root proofs are formally certified, not universal validity of learned projections. No full legacy regression, production integration, independent cross-family validation or charter G2/Qwen comparison has been completed.

## Next direction
CP71 should pursue joint programs operating on coupled blocks of constraints and outputs, discover groupings of hyperedges and variables, compose sections/projectors as first-class callable objects, and synthesize nonlinear methods capable of returning multiple candidates. Do not hardcode elimination, factorization, root, or cancellation algorithms to pass a test. Diagnose expressibility versus search allocation and applicability, use the exact kernel, compare cold/trained/ablation arms at equivalent budgets, and report training cost. Avoid the former pattern of repeatedly adding and later removing hand-imposed structural restrictions. Optimize for autonomous discovery, not checkpoint counts.

## Complete payload and upload
PSolver_CP70_handover.zip contains a clean full_engine/ folder with all 94 source modules matching the frozen hashes, a quick-start with inherited CP69 prior, the CP70 report, 16 original CP55–70 checkpoint packages, and a SHA-256 manifest of all 54 available original archives. The local quick-start certified x=17,y=36 in 7,455 paid units. Large CP45–65 raw archives are separate (about 1.5 GB).

On a Git-enabled computer, clone this branch, unzip the payload and copy its psolver_cp70_handover/ folder into the repository root. Run python psolver_cp70_handover/verify_snapshot.py, then git add psolver_cp70_handover; git commit -m "Consolidate frozen CP70 engine and checkpoint packages"; git push origin psolver-cp70-handover. See PUBLISH.md in the payload for optional Git LFS archival instructions. Do not commit a combined >100 MB raw-evidence ZIP to ordinary Git. Preserve all existing branches. Reproduction instructions and the unchanged original CP70 archive are included.
