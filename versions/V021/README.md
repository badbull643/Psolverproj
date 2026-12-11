# V21 representation routing checkpoint
Start with CONTINUE_FROM_V21.md and unchanged RESEARCH_STRATEGY_GUIDE.md. Full report RESEARCH_REPORT.md. All inherited work remains in previous complete bundle. Python 3.13, SymPy 1.14.0. CPU only. The original results are saved; rerun in a copy to preserve integrity hashes. Commands:
```
sha256sum -c SHA256SUMS.txt
sha256sum -c PROTOCOL.sha256
sha256sum -c COMPOSITION_PROTOCOL.sha256
python experiment.py
python audit.py
python composition.py
```
`freeze.py` regenerates protocol and references from the named installed public test fixtures; source hashes recorded. Do not overwrite frozen results unless intentionally rerunning. Timings vary. Raw data results.json, audit_results.json, composition_results.json and logs. Exact proof derivations in report, claims and limitations in CLAIM_LEDGER.tsv. No new inference or blind proof evaluation. Integrity hashes check file consistency, not mathematical validity.
