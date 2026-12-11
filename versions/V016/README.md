# V16 executable checkpoint

Start with CONTINUE_FROM_V16.md, unchanged RESEARCH_STRATEGY_GUIDE.md, RESEARCH_REPORT.md and CLAIM_LEDGER.tsv. Python 3.10+ (int.bit_count), standard library only. Run from extracted directory:

```
sha256sum -c SHA256SUMS.txt
sha256sum -c PROTOCOL.sha256
sha256sum -c WITNESS_PROTOCOL.sha256
python experiment.py
python audit.py
python witness_cover.py
python witness_audit.py
```

Runs rewrite results/timings, so original manifest describes the archived snapshot; deterministic non-timing data should agree. `AUDIT_NOTE.md` explains a corrected independent-audit assumption; primary data unchanged. `mask_certificates.json`, `transport_certificates.json`, `samples.json`, `results.json`, `witness_results.json` and audit outputs contain executable evidence. Timings are single-run diagnostics, not benchmark confidence intervals. Historical notes and V15 report/claim ledger carried unchanged. Previous complete bundle embedded in V16 continuation archive. Original N176 remains separately absent. No general reasoning amplification claim.
