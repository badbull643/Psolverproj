# V51 · What changed when mathematics had the final say?

12 December 2026 · User's local Qwen2.5 7B run · Step 03

**Strict structural priority produced 11 complete drafts on 12 new problems, compared with 8 for weighted structural guidance and 7 for local guidance.** The structural engine alone also scored 11. The live run confirms the predicted behaviour of the controller. It gives no evidence that adding Qwen made the best mathematical method more accurate on this set.

A complete draft gives eight bits satisfying the five parity equations and disjoint odd equation sums proving the solution has as few ones as possible. We check those two obligations separately. The later repair procedure can change the assignment or strengthen the lower bound by splitting into cases. There were no free-text proofs in this upload.

## Locked comparison

| Method | Optimal assignments on new 12 | Tight bounds on new 12 | Complete before repair | Complete after repair | Repair visits |
|---|---:|---:|---:|---:|---:|
| C · Qwen with local weighting | 8 | 10 | 7/12 | 12/12 | 55 |
| D · Qwen with structural weighting | 10 | 10 | 8/12 | 12/12 | 31 |
| T · Structural priority, Qwen breaks ties | 12 | 11 | 11/12 | 12/12 | 6 |
| Local engine alone | 7 | 11 | 6/12 | 12/12 | 66 |
| Structural engine alone | 12 | 11 | 11/12 | 12/12 | 6 |

On the two separately selected controls S15 and S76 all five methods got both assignments right. All scored 0/2 complete before repair and 2/2 after six prefix visits per method. Exact linear algebra independently recovered the optimum on all 14. All 42 live attempts completed without cutoffs. Each method saw the same prompts and had one attempt per problem. A result of 42/42 after repair represents repeated methods on 14 problems.

T gained F05, F08 and F10 over D and lost none. D gained F06 over C and lost none. Under an illustrative independent fair-sign null, three discordances in the same direction give a two-sided exact sign-test p of 0.25. This is a small, same-generator development pilot. The controls were selected for a known proof limitation and excluded from the primary comparison.

## Three decisions explain the difference

At each first divergence, D and T had the same prefix and identical raw Qwen scores. The structural score favoured the opposite digit by 1.5. In D the raw preference was larger. T chose the mathematically preferred digit. Both resulting suffixes were actually generated.

| Problem | Digit in the 33-digit draft | Raw preference margin | D → T choice | Best continuation after each choice |
|---|---|---:|---|---|
| F05 | 11, third bit of first proof mask | 2.969 | 1 → 0 | Maximum disjoint proof bound 1 → 2 |
| F08 | 5, assignment | 2.035 | 1 → 0 | Minimum remaining attainable total cost 4 → 3 |
| F10 | 1, assignment | 5.119 | 0 → 1 | Minimum remaining attainable total cost 3 → 2 |

On F05, both methods found **01100000**. The difference was the proof. D's first mask, 10110, gave an odd support intersecting every available odd support. T used 10010 and 11001. Adding equations 1 and 4 forces an odd sum on {2,4,7,8}. Adding 1, 2 and 5 forces an odd sum on {1,3}. These disjoint groups require at least two ones. The assignment attains two. The repair engine recovered a tight bound for D in one visit.

On F08, D wrote 01001101 and T wrote 01000011. On F10, D wrote 00100101 and T wrote 10000001. In each case repair kept D's lower bound and replaced the assignment in 12 visits. This repeats the kind of failure seen in V50. F05 also shows how a token can prevent a proof even after an optimal assignment has been found.

## When did Qwen have a meaningful choice?

A retrospective enumeration checked both legal choices at each observed prefix. For assignment digits the comparison is the cheapest feasible completion. For proof digits it is the largest attainable disjoint bound. These are separate objectives. The answer key was used only for auditing.

| Across 14 problems | Forced digits | Two legal digits with equal heuristic scores | Two legal digits with different heuristic scores | Changes to raw preference, forced / discretionary |
|---|---:|---:|---:|---:|
| C | 338 | 20 | 104 | 118 / 33 |
| D | 353 | 67 | 42 | 146 / 14 |
| T | 354 | 66 | 42 | 149 / 15 |

Of T's 462 decisions, **42** had two feasible choices with unequal attainable objectives. Qwen's raw digit preference favoured the better continuation in 27. Strict priority corrected the other 15, giving 42/42. On all 66 ties, either choice preserved the same best objective. Qwen picked 1 on 20 ties and produced 12 drafts different from the zero-first engine, with no change in certificate accuracy. This agrees with the pre-run enumeration of all 630 allowed T drafts. Raw preference refers only to 0 versus 1 at the actual prefix. It cannot predict a full unassisted run.

For D the analogous counts were 25/42 raw and 39/42 selected. For C they were 25/39 and 34/39. Different methods visit different prefixes, so these are descriptive counts. On F09, Qwen's preference for 1 at assignment digit four overrode C's local preference for zero. It preserved a two-one solution where zero would have required at least three. This raised C from 6 to 7 complete drafts relative to its deterministic version. The effect of giving Qwen discretion depended on the quality of the guiding rule.

## Why the last three proofs needed repair

F02, S15 and S76 were the only initial T failures. All three had optimal assignments. The old proof format can certify at most two ones on each, even with perfect token selection. The true minima are four, three and three. Splitting on the first bit produced independently checkable bounds in both branches. T kept every assignment. F02 used six prefix visits because the runner stored the same tree for two successive thresholds. Each control used three. No additional model calls were needed.

## Cost and verification

| Live method | Forward tokens | Attempt time | Controller time | Search and check time |
|---|---:|---:|---:|---:|
| C | 6,427 | 26.636 s | 28.99 ms | 1.81 ms |
| D | 6,427 | 26.598 s | 34.43 ms | 1.63 ms |
| T | 6,427 | 26.563 s | 33.81 ms | 1.28 ms |

The 42 attempts took 79.797 seconds summed, including controller and verification. The one recorded startup took 23.793 seconds and 691 forward tokens, giving about 103.6 seconds of logged work. This excludes the separate live preflight command, export and unmeasured overhead. The 19,281 study forward tokens include prompts and separators, with 1,386 scored binary decisions. On the earlier offline machine, direct elimination and checking all eight feasible assignments per problem took 0.95 ms total across 14, versus 6.06 ms for the structural engine with repair. These are single measurements on different systems with different outputs. Direct algebra remains a strong, inexpensive baseline.

The submitted archive SHA-256 is 94f3d3124b1ce44b026e34f585eb920c184c740b3d0b2cdf52264e760b8dbd03. The manifest matches the locked model digest, plan and backend 0.3.4. It reports Python 3.12.10 and GPU setting −1. The startup prefix was 10101 and the recorded reset difference was zero. All 1,106 repeated raw digit scores at shared prompt-prefix pairs matched exactly. Replay reproduced the schedule, decisions, repairs, proof checks and submitted CSV. A separate enumeration checked legal branches, minima, proof ceilings and lost continuations. These are consistency checks on the submitted records. No independent neural inference or hardware attestation was performed.

## Next test

Step 04 uses 12 archived V50 questions and 51 distinct proof requests. It asks whether Qwen can convert working notes into correct, self-contained mathematics. Only three original and repaired prompts differ. Freeze blind grades before running step 05. A future discovery test should allow a choice among genuinely consequential mathematical representations and retain the symbolic and conventional baselines.
