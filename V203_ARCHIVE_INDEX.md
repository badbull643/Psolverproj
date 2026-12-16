# V203 complete frozen checkpoint
Parent: V202 commit 5df79916163af4f9787a691af8d4aa65e8ae0f31. Review branch only, main unchanged. Complete archive SHA256 a21358cb0f8270096cc608621e8232d09e25e97aa08bd11481fcdad38c442098.
```sh
sha256sum -c v203_parts.sha256
cat v203_complete.tar.xz.part0[0-5] > v203_complete.tar.xz
sha256sum -c v203_complete.sha256
tar -xJf v203_complete.tar.xz
cd v203_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 development_fixtures.sha256 inputs_frozen.sha256 results_frozen.sha256
```
All 756 raw runs, exact packed certificates, independent references, original scorer + corrected post-primary audit, local source/input freeze git bundle, unit tests, proof fragment acquisition and negative results are inside. Read v203_development/RESULTS.md, B_ARCHITECTURE.md, HANDOVER.md and diagnostics_v203/SCORER_CORRECTION.md. The original frozen audit gate technically failed; correction counts task-bound proofs rather than interned bodies, reran replay without solver changes. Corrected 347/356 vs 339/356, fresh 11/12 vs 4/12, mined-only 21/22 vs no-recursion 5/22. No G2 claim. Archive extracted and every manifest verified locally.
