# PSolver | Comparing B objects and reusing proofs

Start with this report. COMPARISON_PROTOCOL.md records the primary controls. The follow-up and repair tests were designed after inspecting earlier results. No upstream changes or promotion. All tasks are synthetic variants of one theorem.

## Archive crosswalk

* [CP85 b_rebuild.py](https://github.com/badbull643/Psolverproj/blob/main/CP85/full_engine/psolve/b_rebuild.py), Git blob 0dd3ba6cb7d908cf1cc420e8da3ca21a2b41f09c. The included copy matches that blob. Its unify finds a common tree with a shared hole for each repeated pair of differing subtrees. fill reconstructs instances. selectors finds differing paths. Research.revise carries paths into new proposals. induction restricts the templates it proposes to one or two holes. splice and replace construct variations. We reused unify, fill and selectors directly. We bypassed the arithmetic proposal grammar and its hole limit.
* CP85 base_objects.Arena already interns shared B children and exports a directed acyclic graph. b_lift.mine shares ports in contexts. The latter is included for reference. These are separate from logical equivalence.
* [Earlier information_tasks.py](https://github.com/badbull643/Psolverproj/blob/main/v212_self_application/strict_source/psolve/information_tasks.py) uses evidence/inference and evidence/observed-graph. edge_parts associates multiple dependencies with a conclusion and a rule. This is a directed hyperedge in function. slice_graph traverses observed dependencies, not all mathematical proofs. The exact older implementation named hypergraph remains unidentified. The new experiment uses ordered B applications and shared children, not a reimplementation of that whole service.
* [Earlier representation_tasks.py](https://github.com/badbull643/Psolverproj/blob/main/v212_self_application/strict_source/psolve/representation_tasks.py) and [operation_algebra.py](https://github.com/badbull643/Psolverproj/blob/main/v212_self_application/strict_source/psolve/operation_algebra.py) include vectors, question_for, compose and checked_observation. The CP86 integrated runtime uses goal and receipt B applications and generates tasks from traces. These precedents informed the experiment. Their services are not enabled by importing the CP85 subset.

## Direct comparison

compare(a,x,y) produces a B application containing both originals, a common template, differing addresses with actual B subobjects and conflicts in the attempted one-to-one correspondence. Arity and kind are explicit. Paths count operator children and start at one as in CP85. Filling each side must reconstruct it. A comparison can itself be compared, serialized and restored. A conflict is structural evidence only. The operator uses ordered alignment. It does not decide arbitrary graph isomorphism, semantic equality, or order-independent record matching. The search separately varies the assignment of facts. B inputs belong to one arena.

We searched from scratch on D(a,b), D(b,c) ⇒ D(a,c), costing 2,331,586 whole submissions under the earlier grammar. One replay succeeded with the same operation and renamed relation and arguments. Comparing their problem interfaces yields a shared pattern R(x,y), R(y,z) ⇒ R(x,z). Repeated holes express the constraints, including the repeated predicate. The interface omits governing laws. The pattern proposes a conclusion, never establishes it.

## Hand trace of recursive reuse

Use the first two-link proof as a procedure. Where it uses a premise, insert another procedure's rewrites at that site. Replace the corresponding witness by the child's witness tree. Reverse step order and direction for reverse use. The implementation supplies this composition operation, the two-input interface, fresh witness convention and search schedule. The stored program supplies the actual rewrites and witness expression. No explicit three-factor witness, transitivity axiom or length-specific procedure was added.

For a|b, b|c, c|d the first ranked tree was (0,(1,2)). Under local witnesses x,y,z the checker replays

    d = c·z = (b·y)·z = b·(y·z) = (a·x)·(y·z) = a·(x·(y·z)).

Every accepted proof is expanded into individual equality rewrites and replayed with primitive.verify on the original statements, definitions and laws. The search uses only complete proof verdicts. Structural compatibility is computed from inputs and previous successes. No intermediate verifier verdict is read.

## Measured coverage

The prior blind control reproduced its three-link miss at 3,000,000 submissions. Its witness grammar excluded this solution. The following arms all use the same new recursive composer and 32 complete checks per problem. Only the first two were in the primary protocol.

| Links | Orders | Shorter first | Score all | Full length first | Incremental matching |
|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 2 | 2 | 2 | 2 |
| 3 | 6 | 6 | 6 | 6 | 6 |
| 4 | 24 | 0 | 24 | 24 | 24 |
| 5 | 120 | 0 | 120 | 32 | 120 |

The short-first control exhausted its allowance before reaching long proofs. Full length first tries one bracketing over all permutations before changing bracketing. Both comparison arms found proofs on the first complete submission in all 152 cases. This is a proof-query budget, not an equal CPU budget.

For the 120 five-link orders, full scoring considered 290,400 placements and counted 3,484,800 recursive alignment visits. The incremental method examined 10,980 ordered pairs, including overlaps, and counted 49,020 binding visits. These counters omit other costs such as materializing B objects, equality comparisons, memory and verification. The two visit counts measure different implementations. No runtime speedup is claimed. Full-length first made 3,344 proof submissions. One reverse-order chain each at lengths 6, 8 and 10 passed the incremental method. Ten links took 1,399 candidate pair inspections and 5,707 binding visits before the first complete check.

The incremental method combines disjoint fact sets when repeated slots agree, keeps one representative per output and input set, and prioritizes outputs matching the requested goal. Untried placements remain available in full-length order if the priority pass fails. Each fact can be used once per tree. Peak work is still combinatorial. This is an external search policy, not a learned policy.

## Failures and edits

* An irrelevant same-relation fact and a nested argument were handled. Broken links, reversed goal and replacing associativity with an identity yielded no accepted proof. The last example has identical task structure. Its failure is not a disproof of divisibility.
* Reversing the written equivalence broke the saved extraction path. A separate follow-up relocated its unchanged subtree by B identity and recovered the proof. This is narrower than general representation conversion.
* On the four arrangements of definition orientation and premise order, compare a rejected script with a successful script for the same task. Transfer the differing positions to a third known script with matching source values. Eight directed transfers to the fourth arrangement succeeded on the first edited submission. They reuse the same four arrangements and include four single-position and four four-position edits. Prior search costs and failed direct replays are separate. This is a supplied edit operator. The engine did not invent the comparison or recursion mechanism.

## Reproduction and retention

Python 3.12, standard library. Run python3 comparison_trial.py, python3 join_trial.py and python3 repair_compare.py in that order. They compare regenerated results with comparison.jsonl, join.jsonl and repair.json. The first row of comparison.jsonl contains both training cases and the portable B comparison. Earlier standalone suites remain verify.py, trial.py, menu.py, probe.py, retention.py, blind_trial.py and crossover.py. CP85's full test_cp85 suite was run separately in the archived workspace. This bundle contains only the runtime subset, not the full integrated project.

Next test the same comparison on unrelated proof structures with different arities, repeated facts and misleading near matches. Keep a comparison-free recursive control and measure total work including training. Preserve the stronger full-length control. The evidence here supports reuse on this family only.
