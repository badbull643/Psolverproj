# V211-F3 — prospective isolated discovery results
Date: 2026-12-16 UTC. Independent assessment after all primary runs terminated.

## Freeze, custody, and reproducibility
- Source publication commit: 894a66c234c8484bab2731cea057e6b0c18affad
- Frozen source SHA-256: e492db8c63f846484743036f0d2a84ddc03db51d287b856cba4929e0dcbd2067
- Prospective protocol freeze: efb776d28def24e3b8d5616bc280eac4e2d45b70
- Independent cohort commit: 0825626b833a93db78dffc0876c0f01eef6fa0be
- Engineering run: https://github.com/badbull643/Psolverproj/actions/runs/49730881947
- Primary run: https://github.com/badbull643/Psolverproj/actions/runs/49731310175
- Sealed reference digest: 3ab805df974378921045328273ccd58b12b1ed6f9055488145709552b8ef985e (verified after terminal results)
- All 10 first-seal and terminal ZIPs matched published artifact SHA-256; see hosted-artifacts.json. All five independent custody audits passed; see custody-audit.json. Raw ZIPs and sealed reference are not published to the Git branch.
- Source was frozen before problem selection; reference sealed before worker access. Curator, literal translator and reference assessor used separate blinded model contexts. No cases replaced or rerun. All workers independently cold, original literal inputs only, no inherited mathematical library, no network, read-only source/input, no answer/reference mount.
- Same per-case limits: 15 million paid units, 180 sec cumulative search, syntax cost 4, 30,000 syntax terms, 64 proof-stack, 20,000 retained obligations, 128 programs, 24 named definitions, 1 GiB memory, 1 CPU. Artifact upload and external sealing between first 128 expansions and restart. Exact continuation verified in engineering. External replay metered separately.

## Engineering
35/35 exposed checks and all 15 hosted isolation probes passed. Use actual V210 literal B-object and finite-map basis, restored dispatch, V208 trace induction, V197 checked connected-cut program learning, historical executable grammar naming and growth, proof dependencies, contextual proof search, validation portfolio, in-session transfer and exact checkpoint continuation. See ../../docs/RECOVERY.md and ../../docs/BOUNDARY.md. Exposed fixture: 1,670,951 paid units, 57 acquired programs, 550 checked reuses, 24 learned definitions, 384 grammar invocations. All corresponding origin and replay records checked. Exposed fixture is engineering evidence only. Architecture adapts recovered generic components under strict discovery boundary; not byte-identical to prior full mathematical solver.

## Primary results
All cases admitted, no false certificates. One accepted Level 1 constructive discovery (1/5 overall; 1/4 positives).
| Case | Literal original claim | Reference | Outcome | Paid | Solver seconds | Acquired programs | Checked program reuses | Rejected program reuse | New grammar definitions | Macro invocations |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| P01 | exists(x,integers(3,26),7*x+5==110) | true | certified | 80,387 | 0.824 | 7 | 36 | 123 | 0 | 0 |
| P02 | exists(x,integers(2,31),x*x-19==150) | true | unresolved wall | 4,293,490 | 180.36 | 85 | 232 | 16,556 | 24 | 916 |
| P03 | exists(x,integers(4,43),x*x+4*x<390 and 5*x-9>75 and (x-4)*(x+3)>240) | true | unresolved wall | 6,547,779 | 180.91 | 128 | 441 | 7,589 | 24 | 613 |
| P04 | exists(x,integers(0,36),x*x+6==120) | false | unresolved wall | 4,526,894 | 181.03 | 63 | 1,226 | 18,717 | 24 | 838 |
| P05 | exists(x,integers(5,46),(2*x+3)*(x-5)==799 and (x*x-9>470 or 4*x+6==98)) | true | unresolved wall | 4,188,387 | 180.57 | 90 | 326 | 11,208 | 24 | 662 |

P01 root exists-intro uses actual admitted expression 3*5, not supplied 15. The certificate reduces 3*5 to 15, proves integer membership through 3<=15 and 15<=26, substitutes into 7*(3*5)+5==110, reduces through 7*15+5==110 and 105+5==110 to equality 110==110 and truth. Independently replayed certificate cost 896. Literal witness value 15 absent from the input and structural constants 0 and 1. Origin audit verifies exact candidate and certificate; all successful program replays, prior source proof origins, named grammar definitions and macro invocation records checked. 
   
Independent reference assessor verdict, after all cases terminal: P01 pass Level 1, P02/P03/P04/P05 no credit; one qualifying result of five admitted (20%). P01 independently certified domain and substitution, nonliteral value absent from basis/input and candidate admitted before proof. No Level 2/3 method or transfer established; no human mathematical novelty demonstrated; unresolved P04 is not a falsity proof. Separate model contexts are not independent human research institutions.

## Interpretation and limitations
- First qualifying constructive witness in these strict trials; narrow evidence, not general mathematical solving. No evidence of general recursive mathematical algorithm invention or broad arbitrary universal proof search.
- P01 completed before named grammar growth, so this result cannot be attributed causally to the new grammar mechanism. The other four did create and invoke new names, but did not solve their original claims.
- All four misses reached the wall cap, not the paid cap. They generated 24 definitions each (the configured limit) and remained at grammar layer 2. Across five independent workers: 373 acquired programs, 2,261 checked program reuses, 54,193 rejected reuse attempts, 96 new grammar definitions and 3,029 grammar macro invocations. 54,193/(54,193+2,261) = 96.0% rejected. Counts are not unique global mathematical concepts. Structural overhead and reuse selectivity are priorities; no causal conclusion about why individual witnesses were missed without further logs-based postmortem.
- S3 and F3 used different prospectively selected cohorts and budgets; not a controlled measure of speed or accuracy improvement. No rerunning/tuning on this cohort after results.
- The prior mathematical library remains empty. Recommend further isolated replication and a stronger Level 2 protocol before restoring existing mathematical knowledge. Do not add domain scanning or mathematical helper algorithms.
