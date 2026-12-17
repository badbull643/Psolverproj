# CP56 — incidence hypergraphs and checked multi-site returns

Locally frozen before launch. CP55 remote branch remained absent on read check; no remote CP56 commit or branch claimed. CP54-to-CP56 and CP55-to-CP56 patches were verified against their corresponding local source snapshots, reproducing all 80 strict source files.
Strict source SHA-256: `e6ee99866943b00a0ffdcb1794b97b42c2896fe3ee06843461f68a572c800b0a`. All three source images identical. The original proof_rules.py, scoped_proof.py, elementary.py and cold_runtime.py remain byte-identical to CP55. Same exposed CP55 panel and branch limits, not an independent unseen evaluation.

## Matched original claims

| Arm | Certified | Matched branch paid | Matched total branch paid | Full session paid | Ticks |
|---|---:|---:|---:|---:|---:|
| cp56-cp55 | 10/16 | 10,345,693 | 10,398,691 | 10,408,545 | 36,847 |
| cp56-hyper-serial | 10/16 | 10,837,677 | 10,896,361 | 10,908,256 | 40,427 |
| cp56-hyper-batch | 12/16 | 7,950,165 | 7,998,344 | 8,010,496 | 28,239 |

Full CP56 matched branch paid reduction vs CP55: 23.15%; vs hypergraph serial: 26.64%. Serial structural discovery without direct count costs 4.76% more than the count adapter control, with equal certifications. CP55 original branch paid and outcomes reproduce CP55 exactly; 12 extra outer ledger units arise from the additional config fields. No extra practice branches in these three sessions. Paid is deterministic metered work, not wall time.

| Original claim | Mode | CP55 paid/status | Hyper-serial paid/status | Hyper-batch paid/status |
|---|---|---:|---:|---:|
| exists(x, integers(0, 100), x+x==74) | train | 29,722 / certified | 116,931 / certified | 94,476 / certified |
| exists(x, integers(0, 100), (x+5)+(x+9)==108) | train | 143,467 / certified | 170,281 / certified | 152,344 / certified |
| exists(x, integers(0, 100), 165==(x+x)+x) | cold | 21,408 / certified | 72,491 / certified | 62,321 / certified |
| exists(x, integers(0, 100), 165==(x+x)+x) | candidate | 49,515 / certified | 68,335 / certified | 63,294 / certified |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | cold | 85,518 / certified | 618,481 / certified | 446,153 / certified |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | candidate | 90,825 / certified | 111,538 / certified | 102,808 / certified |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | cold | 45,894 / certified | 106,676 / certified | 89,546 / certified |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | candidate | 74,079 / certified | 76,567 / certified | 70,079 / certified |
| exists(x, integers(0, 10), x+x+x==165) | cold | 1,397,825 / bounded | 1,364,957 / bounded | 1,378,949 / bounded |
| exists(x, integers(0, 10), x+x+x==165) | candidate | 1,572,402 / bounded | 1,477,061 / bounded | 1,491,905 / bounded |
| exists(x, integers(), (x+2)*(x+2)==49) | cold | 1,907,429 / bounded | 1,828,287 / bounded | 1,801,183 / bounded |
| exists(x, integers(), (x+2)*(x+2)==49) | candidate | 1,864,569 / bounded | 1,831,737 / bounded | 1,773,260 / bounded |
| exists(x, integers(0, 100), ((x+4)+(x+11))+x==159) | cold | 1,518,157 / bounded | 1,446,412 / bounded | 228,876 / certified |
| exists(x, integers(0, 100), ((x+4)+(x+11))+x==159) | candidate | 1,477,050 / bounded | 1,470,773 / bounded | 120,279 / certified |
| exists(x, integers(0, 100), x-17==35) | cold | 17,568 / certified | 17,656 / certified | 17,656 / certified |
| exists(x, integers(0, 100), x-17==35) | candidate | 50,265 / certified | 59,494 / certified | 57,036 / certified |

## Actual consumed programs and hyperedges

Both hypergraph arms had the CP55 count flag false and did not call its direct count source. They first acquire an identity-incidence fold using the existing add head from an empty catalogue. The candidate program is selected among typed reducers and identity/dependency selectors, not supplied as a cardinality result. The first training certificate uses (74/2). The second training certificate uses ((108-(5+9))/2); its whole recipe is new (no full-recipe origin), but its structural fold leaf explicitly retains the actual earlier consumed origin. This independent source-program reuse is verified. Two occurrence origins are published per arm. The exact hypergraph construction and all candidate fold reductions are reconstructed in the audit.

| Batched inherited target | Actual witness | Original focus incidences | New focus incidences | Serial / batch branch paid |
|---|---|---:|---:|---:|
| exists(x, integers(0, 100), 165==(x+x)+x) | `165/3` | 2 | 3 | 68,335 / 63,294 |
| exists(x, integers(0, 100), (x+7)+(x+7)==112) | `(112-(7+7))/2` | 2 | 2 | 111,538 / 102,808 |
| exists(x, integers(0, 100), (x+x)+(x+x)==148) | `148/4` | 2 | 4 | 76,567 / 70,079 |
| exists(x, integers(0, 100), ((x+4)+(x+11))+x==159) | `(159-(4+11))/3` | 2 | 3 | 1,470,773 / 120,279 |

The previously bounded triple-offset claim now certifies in both cold and inherited batched branches, with the ordinary original root and unchanged proof checker. The serial hypergraph arm can propose the same witness but still hits the older local bound. The batched candidate uses 55 total occurrence worklet slices (includes earlier refused candidate), 4 fan-out batches, 8 additional checked placements and 4 register hits. No adaptive continuation extensions were purchased in the frozen benchmark; the gain is from shared checking/batched execution rather than the additional ceiling. Neither negative bound nor nonlinear multiplication is certified. Bounded is not proof of falsity.

## Replay and measured work

All 51 selected controls passed. All 32 certified branches independently replayed from the frozen source. Exact event audit regenerated offers, per-slice costs and observations, checked original root consumption, source program lineage, every placement and proof return, and independently re-admitted origins. A first reporting invocation shadowed the result dictionary variable inside the new audit edge loop; corrected audit-only code and reran on unchanged frozen outputs, no candidate change.

| Metric (all attempts, not winners only) | CP55 | Hyper-serial | Hyper-batch |
|---|---:|---:|---:|
| Occurrence slices | 10,326 | 16,118 | 10,505 |
| Occurrence lane winning uses | 8 | 8 | 10 |
| Inherited whole recipe uses | 3 | 3 | 4 |
| Structural fold reuses | 0 | 4 | 5 |
| Independent source-only reuse | 0 | 1 | 1 |
| Candidate measurement programs | 0 | 152 | 152 |
| Multiway incidence edges | 0 | 8 | 8 |
| Multi-site batches | 0 | 0 | 1,582 |
| Additional checked placements | 0 | 0 | 1,618 |
| Exact shared return hits | 0 | 0 | 1,215 |
| Multi-premise edges | 0 | 0 | 395 |
| Local continuation purchases | 0 | 0 | 0 |
| Occurrence execution paid | 1,930,002 | 2,775,535 | 1,786,090 |

Audit reconstructed 36,949 occurrence slices. Hypergraph arms each offer 152 measured fold programs across this panel, and all consumed fold calls select add. No direct count instruction consumed. The adapter still supplies exact identity incidence and unit tokens, and the reducer/selector search is bounded; an arbitrary feature language is not autonomously invented. Cache is per candidate in empty scope; every placement and final root is checked, no approximate equality or new axiom. Cold discovery overhead remains especially high for shared-offset problems compared with CP55. Claim-specific training transfer overhead remains visible.

## Raw evidence inventory

| Archive | SHA-256 | Bytes |
|---|---|---:|
| PSolver_CP56_cp55_control_raw_evidence.tar.gz | `b31fed37960ecfdadbae75cde94c2b3dbd5e94eddf07ec7d89220e4a383b992d` | 28599335 |
| PSolver_CP56_hyper_serial_raw_evidence.tar.gz | `1c3f698208a69bb4e1263cfc147e7c4a8e6b3c89b3e6392867822a170c25c318` | 29909013 |
| PSolver_CP56_hyper_batch_raw_evidence.tar.gz | `d0c9a6eae663f24070e8cef8088b44f1e5d5048c945de2fd1fac199e430acfb8` | 22024571 |

## Research boundary and CP57

CP56 demonstrates acquisition and transfer of a structural measurement program over multiway incidence with the direct count adapter off, plus improved checked proof execution. It does not demonstrate unconstrained autonomous structural discovery. Supplied hypergraph builder, unit token, role alignment, bounded grammar and supplied batching/purchase policy remain. No nested/nonempty scopes, general nonlinear solver, arbitrary feature-generation language, learned resource prices or independent unseen custody. Next: induce combined hyperedge programs, reusable checked partial-return interfaces and learned allocation with feature templates off (CP56_NEXT.md).
