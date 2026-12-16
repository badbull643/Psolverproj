# V206 cross-domain acquisition research checkpoint
Review branch only; parent main 770532fcd20a3b6da17049749bfb6271e125c123. Source and inputs frozen locally before primary; remote publication after scoring. See v206_development/RESULTS.md and HANDOVER.md.
Archive includes 816 cold executions, actual proof DAGs, independent replay, source traces, manifests and local freeze git bundle. Rejoin and verify:
```sh
sha256sum -c v206_parts.sha256
cat v206_complete.tar.xz.part* > v206_complete.tar.xz
sha256sum -c v206_complete.sha256
tar -xf v206_complete.tar.xz
cd v206_development
sha256sum -c source_frozen.sha256 acquisition_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
```
Archive verified by separate clean extraction locally. Parent V205 archive required for external reproduction.
