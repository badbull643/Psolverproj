# V207 compact denotation acquisition
Review branch only; parent V206 421f47d63f04c5988887951fbf85f302377dbdbe. Source and inputs frozen locally before primary; remote publication after scoring. See v207_development/RESULTS.md, THEORY.md, PROTOCOL.md and HANDOVER.md.
All prospective gates passed; 152/404 vs V206 113/404; 39 gains and no losses; 78.89% paid reduction on matched 30 compact successes. Archive includes all 840 processes, fresh B replay evidence, source traces, acquisition diagnostics, manifests, original V207 development checkpoint and freeze git bundle. Rejoin and verify:
```sh
sha256sum -c v207_parts.sha256
cat v207_complete.tar.xz.part* > v207_complete.tar.xz
sha256sum -c v207_complete.sha256
tar -xf v207_complete.tar.xz
cd v207_development
sha256sum -c source_frozen.sha256 acquisition_frozen.sha256 inputs_frozen.sha256 results_frozen.sha256
```
Archive independently extracted and checked locally. Parent V205 and V206 archives required for offline reproduction; main remains unchanged.
