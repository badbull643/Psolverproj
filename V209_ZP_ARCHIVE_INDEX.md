# V209-ZP complete negative diagnostic archive
Review branch, exact V208 parent `f83c5ef6f7ec8fa7caa939b49e030ca7aad20807`. 1,248 cold runs, 416 problems in each arm: exact V208 248, host-off 0, strict zero supplied mathematical primitives 0, zero wrong and zero integrity/process errors. See v209_zero_primitives/RESULTS.md, PROTOCOL.md and HANDOVER.md. This is a dependency audit, not a promoted solver.
Reassemble:
```sh
sha256sum -c v209_zp_parts.sha256
cat v209_zp_complete.tar.xz.part* > v209_zp_complete.tar.xz
sha256sum -c v209_zp_complete.sha256
tar -xf v209_zp_complete.tar.xz
cd v209_zero_primitives
sha256sum -c frozen.sha256 results.sha256
```
Archive includes all primary process records, certificates, score/replay records, strict and host-off worker sources, unchanged catalogue and inputs/reference manifests, dependency census, five leaf probes, freeze git bundle and all reports. Requires verified V205–V208 archives for offline rerun. Main and V208 unchanged.
