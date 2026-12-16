# V204 complete frozen checkpoint
Parent: V203 commit ad7150c041be6aa030e5b94f72c398b92081af05. Review branch only, main unchanged. Complete archive SHA256 11958d372a49be75ac47dcaad71164b1215a84f8557ebd79c51b1acc9541f3b1.
```sh
sha256sum -c v204_parts.sha256
cat v204_complete.tar.xz.part0[0-9] > v204_complete.tar.xz
sha256sum -c v204_complete.sha256
tar -xJf v204_complete.tar.xz
cd v204_development
sha256sum -c source_frozen.sha256 harness_frozen.sha256 library_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
```
Complete V204 inherited and new source, all 838 raw runs/certificates/deletion records, independent references, frozen scorer, unit tests, local freeze Git bundle, unsuccessful runs and sampled B continuation objects. Read v204_development/RESULTS.md, B_ARCHITECTURE.md, HANDOVER.md. Frozen gate passed: both arms 358/368, all 358 successful packed proof certificates identical, zero paired gains/losses. Secondary no-composition 11/34 vs permuted/mined-only 32/34. Work +13.87%, CPU +2.48%. No G2. Archive extracted and manifests verified locally. Parent V203 raw results retained on its branch.
