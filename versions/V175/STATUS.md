# V175 — General reasoning and checked proof integration (G1 development)

**Disposition:** positive matched integration result. Adopt the entry-point design for further development on this opt-in research branch, not default promotion. Gains are from connecting existing mathematical machinery, a bounded exact-power grammar extension, and evidence arbitration; not a new general mathematical reasoning theorem.

Parent V174: `044254ed27c8385955223046c29e4e8c2e84afa6`. Engine/protocol freeze `d714a00b0df1d28fd768b7e6fbd6454d907906d8` verified 114 engine/protocol/test Git blob identities before fresh statement creation. Inputs frozen at `a7769430379a5b1aa6955a0eccd58a0b815b85e8`; 281 case/source/protocol identities matched before evaluation. 954 measured files checksummed unchanged before reference computations. No measured source, settings or cases changed after freeze. All 80 literal inputs parse. Original cases kept exposed only; 32 fresh cases include both analogous parameter variants and altered constraints, not blind external held-out problems. Assistant authored statements/transcriptions after freeze and independently computed/check-scored references after measured completion. Same author makes this a development audit. No Qwen/Ollama available, no G2, no cross-instance library transfer.

## Integration and proof boundaries

- `psolve.run.solve` now tries an admissible native route automatically and uses unchanged `_legacy_solve` as fallback (except removal of unused identity lookup that caused StopIteration after tuple reclassification). Eligibility is a literal max-cardinality subset term; no domain labels, problem names, answer or oracle. Existing projection checks exact integer parameters, admissible finite ground and universal-subset condition; complete traversal and replay required prior to using any conflict graph. Terminal static exact exponent 0..4 (no nested power in base) allowed, so squared distance predicates can be processed without translator rewriting. No claims for new domains or variable/unbounded powers.
- Native worker uses existing V173 controller/checker, with unchanged V163/V166 learned named policies packaged in `psolve/_policies`. Original bound witness is checked against original literal predicate; verified proof and projection stored in result. Work proxy 192000, 3000 search nodes, 131072 table entries and 128 ground; projection cap 600000 ordered assignments. New routing, projection/check and process overhead measured in total wall and CPU, not converted to the old work proxy.
- Native process receives at most two thirds of requested wall budget, including projection/replay and controller verifier; kill on timeout, only complete returned proof can authorize exact answer/interval. Legacy receives remaining requested time. Exact proof short-circuits general fallback; partial interval takes precedence over legacy guesses. Legacy may overrun the remaining request; outer matched 12s cap used. No hard common CPU or common mathematical-work accounting.
- Result `evidence_status`: certified_exact, certified_interval, legacy_exact_claim, tentative_pattern, unverified_candidate, no_result. Certified exact only on replay-checked native closure. Exact claims from old solver separate and not called independently certified; sampled assumptions indicated by inherited description (sample/assum/conjecture/heuristic/approximate) demoted. Other inherited exact claims may still have incomplete proofs; this text-based conservative classifier is not a general proof verifier. Search/partial values (without checked witness) and pattern values retained as candidates, not exact. Checked interval lower is a witnessed feasible value; legacy candidate is never used to strengthen interval even if numerically better. Contradiction with legacy claimed exact flagged, no such contradiction observed. Old trace line is labelled legacy claim and final result has explicit status.

## Frozen experiment and scoring

160 general CLI process executions: 48 exposed + 32 fresh (eight domains, 1 easy, 1 medium, 2 hard each), V173 vs V175. Fixed seed 17501, four concurrent jobs, one numerical library thread, fresh per-run library, 6-second requested solve budget and 12-second outer cap for each arm. CPU includes child processes reaped in the normal process lifetime, but killed child CPU may be undercounted and wall/CPU not identical; timing noise and overshoots reported. No external optimiser/reference in measured engine. Independent references for all 80: 48 frozen V174 values and 32 fresh exact references from independent enumeration, residue counts, algebraic roots, DP, constructive bounds and SciPy HiGHS ILP with optimum status, matched dual value and checked witness. No formal proof-assistant validation of general legacy outputs. Strict answer agreement on integer/rational/Boolean, algebraic exact string; approximate values not credited. Apply identical conservative legacy classification to V173 logs for fair exact-claim comparison. Raw value = returned exact answer if present, otherwise candidate/checked lower. A wrong raw value can be an honestly reported feasible incumbent rather than a false purported answer. All failures remain in denominator.

| Cohort / metric | V173 | V175 |
|---|---:|---:|
| Exposed exact/legacy exact value agreement | 23/48 | 30/48 |
| Fresh exact/legacy exact value agreement | 10/32 | 14/32 |
| Combined exact/legacy exact agreement | 33/80 | 44/80 |
| Exposed raw value agreement | 27/48 | 34/48 |
| Fresh raw value agreement | 13/32 | 20/32 |
| Combined raw agreement | 40/80 | 54/80 |
| Combined wrong exact claims | 0 | 0 |
| Combined wrong raw candidate/value | 22 | 11 |
| No result | 16 | 15 |
| Process crashes | 2 | 0 |
| External 12s timeouts | 0 | 0 |
| Sum measured CPU s | 386.131 | 275.881 |
| Sum measured wall s | 284.422 | 220.421 |
| Processes wall >6s | 31 | 20 |

CPU -28.55%, sum wall -22.50%; fresh CPU 167.024→117.906s, wall 121.416→95.806s. Exposed CPU 219.107→157.974s, wall 163.006→124.615s. Native work is not comparable with general solver work: only V175 native paid 2,121,164 across 21 completed checked routes. Sum native checked worker wall 16.929s incl projection and checker (projection and replay 1.384s, controller 8.548s; rest includes serialization/startup/check), two timed-out worker shares 8.025s. CPU lower includes early exact short-circuits, not asymptotic speed claim.

| Tier (combined) | Count | V173 exact agreement | V175 exact agreement | V173 raw | V175 raw |
|---|---:|---:|---:|---:|---:|
| Easy | 24 | 24 | 24 | 24 | 24 |
| Medium | 24 | 9 | 14 | 12 | 20 |
| Hard | 32 | 0 | 6 | 4 | 10 |

| Domain (10 each) | V173 exact | V175 exact | V173 raw | V175 raw |
|---|---:|---:|---:|---:|
| Number theory | 6 | 6 | 8 | 8 |
| Algebra | 6 | 6 | 6 | 6 |
| Combinatorics | 3 | 5 | 3 | 5 |
| Geometry | 4 | 6 | 5 | 8 |
| Graph theory | 3 | 6 | 5 | 9 |
| Logic/constraints | 4 | 5 | 4 | 5 |
| Scheduling/resources | 4 | 6 | 4 | 8 |
| Discrete optimisation | 3 | 4 | 5 | 5 |

Exact gains with no lost correct exact claims: exposed C4,G6,H3,H5,L4,S5,D4 (L4 is timing-sensitive legacy completion, not native gain); fresh C2,G3,H3,S3 (all native). No raw match losses (some wrong incumbent values worsened). V175 status distribution 33 legacy exact claims, 11 independently replay-checked native exact, 10 checked non-singleton intervals, 8 unverified candidates, 3 tentative patterns, 15 no result. 80/80 references exact; all 44 returned exact claims agree. Of 10 additional matching raw values, eight native witnessed lower bounds equal reference but not proved optimal by engine, two modular-count pattern claims match but their claimed periodicity was checked on samples, not exact proof. V173 conservative score similarly excludes its sampled/search claims. No false exact claim in either conservative cohort; not evidence zero false exact in general.

## Native result details (from general entry point, not separate arm)

56 skipped by cheap literal shape; one native checker rejects non-universal subset capacity predicate; 21 checked returns (11 exact + 10 non-singleton intervals), 2 worker timeouts. All 21 intervals contain independent reference, all 21 projections and certificates independently replayed from saved files and original witnesses checked. No conditioning-route improvement claim: native controllers use preserved algorithms; admission is the change.

| Cohort/case | Old raw | V175 checked interval | Actual optimum |
|---|---:|---|---:|
| exposed C4 | crash | [16,16] | 16 |
| exposed G4 | 8 | [8,9] | 8 |
| exposed G6 | 30 | [32,32] | 32 |
| exposed H1 | 4 | [4,4] | 4 |
| exposed H3 | 15 | [18,18] | 18 |
| exposed H5 | 39 | [45,45] | 45 |
| exposed H6 | 9 | [9,39] | 9 |
| exposed S4 | 9 | [10,13] | 10 |
| exposed S5 | 41 | [48,48] | 48 |
| exposed D4 | 6 | [6,6] | 6 |
| exposed D5 | 36 | [47,57] | 50 |
| fresh C2 | crash | [21,21] | 21 |
| fresh G2 | 9 | [10,13] | 10 |
| fresh G3 | 43 | [50,50] | 50 |
| fresh H2 | 16 | [18,19] | 18 |
| fresh H3 | 41 | [55,55] | 55 |
| fresh H4 | 11 | [11,55] | 11 |
| fresh S2 | 8 | [10,17] | 10 |
| fresh S3 | 40 | [52,52] | 52 |
| fresh D2 | 8 | [8,22] | 8 |
| fresh D3 | 30 | [37,62] | 43 |

G6 and fresh G3 are squared-distance grid cases; V174 grammar rejected exponentiation and now checks them without reformulating inputs. Both exact. Fresh H3 (110 vertices) and S3 (110 meetings) exact 55 and 52. Native interval on fresh D3 at 128 vertices: [37,62], reference 43, old incumbent 30. Still large gap for residue-clique H4 [11,55]. Exposed C6 triple sum-free and fresh C3 triple sum-free both hit native worker 4s share (no persisted in-progress proof; exact phase responsible not isolatable from saved timeout record). Fallback candidates deteriorate 26→22 against 28 and 28→20 against 31. This is a real negative result even though neither old answer was correct. Need progressive paid projection/check or cheap cost admission and retained valid evidence rather than discarding all work on timeout.

## Verification

30 scoped unit tests passed (8 dedicated V175, 22 inherited conditional/proof tests; dedicated tests include bounded exponent, rejection, tampered descriptor, short circuit, fail-open and conservative arbitration). Three historical modules couldn't load absent historical fixture helpers in local checkout, and initial harness used wrong import/path; retain three failing harness logs rather than implying full suite. Full historical repository verifier not run. Post-run legacy-only exposed C4 diagnostic first failed to run spawned workers from stdin (retained), then actual module driver returned 16 with old engine's exact-structure label, no StopIteration; not scored as independent test result. 21/21 native certificate replays and literal witness checks passed; all 80 reference values; 954 measured files unchanged and all frozen input/engine hashes retained. Complete raw archive published by explicit user approval. 

## Next work

V176 should pursue a generic certified counting/state-factorisation path rather than domain-specific puzzle methods (the hard counting, large finite assignment and permutation cases remain unresolved). Consider two independent components: bounded, verified dependency/local state extraction from literal quantified predicates, with small checked counting DP recurrence or product composition and replay; and incremental/adaptive admission for expensive native projections so timeouts preserve verified progress or skip unaffordable work. Keep right-to-abstain and exact vs candidate semantics. Exact real-valued symbolic bounds, weighted optimization, and stronger general clique/packing covers remain open. Evaluate fresh varied structures, including externally selected problems when available; avoid using exposed problems to claim new generality. A sequential blank-vs-learned library transfer and weak-reasoner G2 study are separate tests.

## NOT IMPLEMENTED / limitations

No counting/weighted/real-valued proof backend added; no adaptive or learned routing, no general proof certificate for legacy exact claims, no persistently learned cross-domain transfer or autonomous translation, no G2/blind externally sourced benchmark, no fixed hard common CPU budget, no general complexity/scaling claim. 32 fresh synthetic cases (partly analogous shapes) and coarse 6-second budget limit confidence. All currently certified routes still one narrow finite cardinality-max mathematical shape despite useful cross-domain appearances. No merge or default promotion.

Post-run source hygiene: the legacy-only diagnostic process regenerated the PID-named cache `psolve/_plans/plan_15.py` after the measured-end source hash check had passed. The regenerated cache is archived separately as `generated_plans/V175/plan_15_post_run_diagnostic.py`; the original frozen file was restored from the identical V173 snapshot and all engine/input/measurement hashes rechecked. No measured result or frozen Git source changed.
