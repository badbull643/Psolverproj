# V189 — frozen comparative results

**Experimental G1 branch; not a default promotion.** 504 isolated primary
runs: 164 general tasks × 3 arms plus 12 inherited design compatibility
tasks. All 107 tests passed before and after the source freeze; all
source/input/harness/learning/scoring hashes passed post-run checks.

| General cohort | V188 baseline | V189 empty | V189 learned |
|---|---:|---:|---:|
| Inherited (148) | 133 | 142 | 142 |
| New, post-source-freeze (16) | 6 | 13 | 13 |
| Total (164) | 139 (84.76%) | 155 (94.51%) | 155 (94.51%) |
| CPU seconds (sum) | 129.01 | 120.36 | 119.89 |
| Wall seconds (sum) | 130.69 | 122.16 | 121.84 |
| Paid units (sum) | 8,252,838 | 6,010,308 | 6,010,565 |
| Incorrect claims | 0 | 0 | 0 |
| Replay errors | 0 | 0 | 0 |
| Process failures/watchdogs | 0 | 0 | 0 |

The prior published V188 inherited result was 134/148; the cold rerun
here obtained 133/148. Use the matched rerun for comparisons. New
paid units are not exactly comparable to legacy units; nominal limits
are matched, but CPU time is the useful cross-version cost measure.

Eleven inherited gains (one previously solved but missed by the V188
cold rerun) and two inherited losses; seven fresh gains, no fresh losses:
net +16 on 164. All gains except
regression_fresh/D4 are composed (17/18). The two baseline-only rows
regression_fresh/H2 and S3 exhaust the remaining work allowance after
unsuccessful composition; the scheduler/fallback allocation is a real
regression, not a reference discrepancy. D4 is recovered by legacy fallback.

The untrained V189 arm produced 116 checked composed proofs (103 inherited,
13 new); 39 checks via existing routes. Program depth histogram for those
116: 1:26, 2:61, 3:25, 4:3, 5:1. Depth is explicit IR depth, not a measure
of all reasoning inside primitive payloads. Eight example certificates
are included. The learned arm applies two relative materialization patterns
25 times across 15 tasks, including 8 applications across 4 new tasks.
It solves no additional problems compared with the empty library.
Training on 48 exposed cases yielded 46 checks vs 43 in the earlier
V188 exposed result. No default library promotion is supported.

Still unresolved in both V189 arms:
- regression_exposed/C5, D5; regression_fresh/C4, D3, H2, S3 (paid cap).
- v189_breadth/11 (larger permutation), 16 (weighted sequence; paid cap),
  and 14 (intersection of quadratic disks, chart absent).

12 design compatibility cases were run using V188's existing route as a
separate control: 9 verified constructions. They are not a new V189 design
capability comparison and do not enter the general solve rate.

## Interpretation

The strongest evidence is increased coverage at reduced aggregate CPU and
successful novel combinations of projection, product, local fibre, sparse
network, nested aggregate, and chart constructions. It is not evidence
of mathematical completeness or autonomous discovery of proof laws.
V189 still uses supplied inference laws, trusted shared computation
kernels, and a manually structured proposal sequence. The fresh
suite was authored after source freeze by the same researcher, not a
genuinely independent blind benchmark. The inherited suite was exposed
during development. Certificate replay is separate from policy, but it
shares lowering/algebra and execution kernels. No claims of cold-suite
generalization beyond the observed tasks. See THEORY and RESEARCH_HANDOFF.

Source freeze: 9fa6874c785c33262fcca0604f1c9419a77012a4.
Input freeze: ad72375f695cd9ace2bdf5525c9ee3a4d5c2b79e.
Learning/scoring freeze: 86a1751d62ad9a5e5ac2c5ee9878e0e0fde9c075.

Per-row scores (including unresolved and baseline-only rows), reference
answers/methods, aggregates, source hashes, examples, protocol, and
reproduction harness are published; raw subprocess outputs are not
included in the Git delta.
