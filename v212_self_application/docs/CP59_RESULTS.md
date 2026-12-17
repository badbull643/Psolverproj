# CP59 results — exposed development panel

Frozen source: 1139ca01b99f55c08169c681337b9125a29462ca40bfb866fd658de1263ee3fe.
G1 development only; G2 and independent unseen custody not evaluated; primary_discovery=false.

| Arm | Matched certified / 16 | Matched branch paid | Full paid | Independently replayed certificates |
|---|---:|---:|---:|---:|
| CP58 generic closure | 9 | 10,689,189 | 10,784,838 | 9 |
| CP59 widening | 10 | 9,558,466 | 9,638,314 | 10 |
| CP59 widening + feedback | 10 | 9,986,381 | 10,063,498 | 10 |

Widening reduced full paid by 10.63% vs the CP58 same-source control and restored mixed-operator candidate certification. Previous CP57 exact-panel full paid 9,627,892 and 10/16 (historical source, not rerun this checkpoint); CP59 widening is 0.108% higher. Feedback adds 4.41% full paid over widening, still 6.69% below CP58 control. Feedback substantially lowers occurrence-search lane paid but additional work elsewhere outweighs this. No claim of global feedback economics benefit.

| Original claim | Mode | CP58 outcome / paid | Widening outcome / paid | Feedback outcome / paid |
|---:|---|---|---|---|
| 0 | train | certified / 194,966 | certified / 143,608 | certified / 122,281 |
| 1 | train | certified / 288,709 | certified / 215,299 | certified / 263,361 |
| 2 | cold | certified / 177,580 | certified / 144,207 | certified / 108,023 |
| 2 | candidate | certified / 177,073 | certified / 91,934 | certified / 92,036 |
| 3 | cold | bounded / 1,131,717 | bounded / 1,189,358 | bounded / 1,295,785 |
| 3 | candidate | certified / 194,376 | certified / 114,293 | certified / 125,058 |
| 4 | cold | bounded / 1,109,686 | bounded / 1,154,043 | bounded / 1,289,195 |
| 4 | candidate | certified / 201,070 | certified / 117,680 | certified / 130,388 |
| 5 | cold | certified / 1,013,808 | certified / 999,601 | certified / 682,535 |
| 5 | candidate | bounded / 1,057,667 | certified / 215,150 | certified / 133,867 |
| 6 | cold | bounded / 1,107,506 | bounded / 1,126,111 | bounded / 1,242,262 |
| 6 | candidate | bounded / 1,152,668 | bounded / 1,170,670 | bounded / 1,262,262 |
| 7 | cold | bounded / 1,314,219 | bounded / 1,393,602 | bounded / 1,536,137 |
| 7 | candidate | bounded / 1,141,698 | bounded / 1,196,479 | bounded / 1,495,312 |
| 8 | cold | certified / 167,436 | certified / 115,612 | certified / 76,336 |
| 8 | candidate | certified / 259,010 | certified / 170,819 | certified / 131,543 |

The stage-1 first cold program synthesizes a scalar subtraction between checked regional folds, without invoking CP57 paired skeleton. Later mixed transfer certifies from existing owned program (widening: ((84 / 2) + 0), feedback: ((84 / 2) - 0)); this is a checked construction, not discovery of a general multiplication solver. Stage 2 was purchased in seven branches in each CP59 arm, and each offered 48 deep scalar programs; no deep program was consumed by a winning proof on this panel. Retention of the full grammar is demonstrated; deep certificate benefit not demonstrated.

All three postrun audits passed: 29 certificates and 45,623 exact occurrence steps (20,515, 18,468, 6,640). 57 prior and 3 new engineering tests passed.

CP58 generic closure: gc_deep_consumed=6, gc_deep_offers=109, gp_consumed_compound=6, gp_consumed_programs=8, occurrence_execution_paid=3604739, occurrence_step=20515.
CP59 widening: ec_completed_trials=1611, ec_launches=1616, ec_purchases=8, ec_stage_0_offered=6, ec_stage_1_offered=11, ec_stage_2_offered=7, ec_trial_quote=112353, ec_trials_checked=9, ec_trials_refused=1602, ec_winner_stage_0=5, ec_winner_stage_1=4, gc_deep_offers=48, gp_consumed_compound=7, gp_consumed_programs=9, occurrence_execution_paid=3781142, occurrence_step=18468.
CP59 widening + feedback: ec_alias_skips=1694, ec_completed_trials=514, ec_launches=514, ec_normal_refusals=23, ec_purchases=8, ec_stage_0_offered=6, ec_stage_1_offered=11, ec_stage_2_offered=7, ec_trial_quote=26725, ec_trials_checked=9, ec_trials_refused=505, ec_winner_stage_0=5, ec_winner_stage_1=4, gc_deep_offers=48, gp_consumed_compound=7, gp_consumed_programs=9, occurrence_execution_paid=1991011, occurrence_step=6640.

Feedback: 514 launches vs 1,616; 1,694 actual numeric alias skips, 23 invalid closed-normalization refusals. Occurrence-search paid 1,991,011 vs 3,781,142 in widening (47.34% reduction). Other full-ledger work grew, so this local saving is not global improvement. Stage-0 winners = 5, stage-1 = 4 in each; one further certificate outside the occurrence lane. The normalized alias suppression is bounded heuristic based on refused search (not refutation); all proof witnesses remain original constructions. Quotes are direct observed evaluator/proof work; full ledger includes all B/cache and other work. Cross-task source quotes are reused from exact checked receipts; rejected history remains root-local.
