# V208 exact symbolic compression acquired capabilities
Review-only research branch, parent V207 `9d6e5020cca75dea8da11a07ac45233e48b9687a`. All frozen gates passed: 248/416 vs 152/416; 96 gains, no losses, zero incorrect verified claims or integrity/process errors; new common proof interiors 60.25% paid reduction but all-cohort paid work increased 3.40%. Source/catalogue/protocol frozen locally before same-author fresh cases and references; publication retrospective.
Archive includes all 864 cold runs, raw B certificates, replay evidence, scoring/ledger/process records, original source traces and both acquisition checkpoints, source, manifests and local freeze git bundle. Review RESULTS.md and THEORY.md, HANDOVER.md for V209.
Rejoin and validate:
```sh
sha256sum -c v208_parts.sha256
cat v208_complete.tar.xz.part* > v208_complete.tar.xz
sha256sum -c v208_complete.sha256
tar -xf v208_complete.tar.xz
cd v208_development
sha256sum -c source_frozen.sha256 inputs_frozen.sha256 acquisition_frozen.sha256 results_frozen.sha256
```
Adjacent prior archives V205/V206/V207 required for offline reproduction. Main and V207 unchanged.
