# Reproduction
Requires the verified original V205 through V208 archives adjacent to this directory (see prior archive indices); baseline source is V208 unchanged. The exact 416 input hashes, original reference values, job parameters and unchanged 25-rule catalogue are frozen locally; no reference data is present in workers.
```sh
sha256sum -c frozen.sha256 results.sha256
```
Use a disposable extraction and move the original results aside. Re-run `PYTHONPATH=../v208_development/lean_source python audit/run.py`, followed by `PYTHONPATH=../v208_development/lean_source python audit/score.py`. Original V208 reference values already underwent the V208 audit; this run uses fresh B replay and frozen reference comparisons, rather than repeating the external literal-verifier subprocess for every baseline success. Matching zero output is not itself sufficient: every ablation process and host registry check must pass. The primary source and protocol are frozen before execution; diagnostics are separate and run afterward.
```sh
PYTHONPATH=strict_source python diagnostics/catalogue_audit.py
PYTHONPATH=strict_source python diagnostics/leaf_probe.py diagnostics/strict_leaf_probes.json
PYTHONPATH=host_off_source python diagnostics/leaf_probe.py diagnostics/host_off_leaf_probes.json
```
Do not rerun these scripts over the original archive if preserving exact hashes. See freeze_commit.txt and local_freeze.bundle for frozen local history.
