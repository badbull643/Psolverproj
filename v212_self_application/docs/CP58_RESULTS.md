# CP58 results — developer-exposed panel

Frozen source: d3b3d8144e901de5acb7e4471235e6df15ae4e15a3082dfba77ffcd03619e679.
G1 development only; G2 and independent unseen custody not evaluated; primary_discovery=false.

| Arm | Matched certified / 16 | Matched branch paid | Full paid | Independently replayed certificates |
|---|---:|---:|---:|---:|
| CP57 programs | 10 | 9,539,388 | 9,627,892 | 10 |
| CP58 generic closure | 9 | 10,689,189 | 10,784,826 | 9 |
| CP58 closure with learned subtree binding | 9 | 10,739,706 | 10,836,360 | 9 |

Generic composition raised full paid cost 12.02%, with one fewer certified branch. Subtree learning added 0.48% full paid versus generic closure alone, with no recovery. Preserve CP57 as performance default; CP58 is an experimental generality improvement. The mixed multiplication transfer (claim 5) was certified by CP57 candidate, bounded in both CP58 candidate arms, although each cold branch certified. Both negative bounded and nonlinear cases remained bounded.

| Original claim | Mode | CP57 outcome / paid | Closure outcome / paid | Learned outcome / paid |
|---:|---|---|---|---|
| 0 | train | certified / 212,371 | certified / 194,966 | certified / 194,966 |
| 1 | train | certified / 254,238 | certified / 288,709 | certified / 291,239 |
| 2 | cold | certified / 198,227 | certified / 177,580 | certified / 177,580 |
| 2 | candidate | certified / 138,827 | certified / 177,073 | certified / 182,584 |
| 3 | cold | bounded / 1,119,992 | bounded / 1,131,717 | bounded / 1,131,717 |
| 3 | candidate | certified / 159,281 | certified / 194,376 | certified / 198,653 |
| 4 | cold | bounded / 1,085,676 | bounded / 1,109,686 | bounded / 1,109,686 |
| 4 | candidate | certified / 164,209 | certified / 201,070 | certified / 204,294 |
| 5 | cold | certified / 1,006,131 | certified / 1,013,808 | certified / 1,013,808 |
| 5 | candidate | certified / 241,559 | bounded / 1,057,667 | bounded / 1,065,569 |
| 6 | cold | bounded / 1,074,171 | bounded / 1,107,506 | bounded / 1,107,506 |
| 6 | candidate | bounded / 1,094,118 | bounded / 1,152,668 | bounded / 1,164,534 |
| 7 | cold | bounded / 1,304,761 | bounded / 1,314,219 | bounded / 1,314,219 |
| 7 | candidate | bounded / 1,095,636 | bounded / 1,141,698 | bounded / 1,143,416 |
| 8 | cold | certified / 158,911 | certified / 167,436 | certified / 167,436 |
| 8 | candidate | certified / 231,280 | certified / 259,010 | certified / 272,499 |

Development-probe first winning AST (human-readable):
    gp/scalar(div,
      gp/fold(add, gp/reach((3,1,2))),
      gp/scalar(sub,
        gp/fold(add,gp/set(intersection,gp/incident(identity,(1,)),gp/reach((3,1)))),
        gp/fold(add,gp/set(difference,gp/incident(identity,(1,)),gp/reach((3,1))))))

A nested numeric operation is itself a scalar operand. The first training witness multiplies by 1/3. The same discovered AST bound on the second training task and further topologies. No full AST or inverse choice was in the supplied grammar. The specific pair scheduling rules, structural salience ranking, known primitive functions, root and nested occurrence anchors and caps are supplied and declared. The unit-fold nested anchor can be topology-sensitive; a fresh checked proof is required on every target.

54 prior regression controls and 3 new controls passed. Initial pre-freeze development pricing included history-dependent B costs, breaking exact frontier identity. CP58 uses only actual direct gp_* and elementary_step charges for deterministic quotes (all charges still enter the ledger). No frozen candidate edits or benchmark restarts.

All three event audits passed: 28 independently replayed ordinary certificates, 60,273 reconstructed occurrence steps (19,266, 20,515, 20,492).

CP57 counters: gp_consumed_compound=7, gp_consumed_programs=9, gp_generated_compound=102, gp_generated_programs=384, gp_program_only_reuses=2, gp_program_reuses=5, occurrence_step=19266.

CP58 closure counters: gc_deep_consumed=6, gc_deep_offers=109, gc_duplicate_results=636, gc_evaluation_quote=21976, gc_failed_trials=11, gc_owned_bindings=5, gc_pair_trials=9528, gc_scalar_trials=1140, gc_set_trials=485, gp_consumed_compound=6, gp_consumed_programs=8, gp_generated_compound=279, gp_generated_programs=384, gp_program_only_reuses=1, gp_program_reuses=4, occurrence_step=20515.

CP58 learned counters: gc_deep_consumed=6, gc_deep_offers=125, gc_duplicate_results=707, gc_evaluation_quote=22599, gc_failed_trials=19, gc_owned_bindings=53, gc_owned_nodes_consumed=40, gc_owned_subtrees=80, gc_pair_trials=9489, gc_scalar_trials=1184, gc_set_trials=509, gp_consumed_compound=6, gp_consumed_programs=8, gp_generated_compound=268, gp_generated_programs=384, gp_program_only_reuses=1, gp_program_reuses=4, occurrence_step=20492.

The learned arm had 53 successful source-program/subtree bindings (including 5 whole-program bindings comparable to closure-only) and 40 owned-node occurrences in consumed programs, but zero subtree-only winning constructions. No independent contribution to certification is established; the full-price ablation is negative.
