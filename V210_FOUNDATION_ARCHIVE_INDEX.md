# V210 complete foundation audit archive
Review branch based on V209-ZP exact parent 2f4c5eb1b4463fcdf8ec60e3fc74ae6344e566a5. 1,248 cold attempts, 416 original problems per arm, scalar 0, literal foundation 53, exact V208 baseline 248, no wrong or integrity/process errors, complete fresh replay of certificates. This is an exposed fixed-catalogue dependency diagnostic, not new acquisition.
See v210_foundation_audit/RESULTS.md, FOUNDATION.md, HARDCODED.md and HANDOVER.md. Complete worker sources, original archive census, additional verified remote source samples, all process/answer/replay records, logs, freeze git bundle and reproducibility manifests included.
```sh
sha256sum -c v210_parts.sha256
cat v210_complete.tar.xz.part* > v210_complete.tar.xz
sha256sum -c v210_complete.sha256
tar -xf v210_complete.tar.xz
cd v210_foundation_audit
sha256sum -c frozen.sha256 results.sha256
```
Offline rerun requires the earlier verified V205–V208 archives as described in REPRODUCE.md.
