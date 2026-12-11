# V12 one-sided proof interface checkpoint

Start with `CONTINUE_FROM_V12.md`, unchanged `RESEARCH_STRATEGY_GUIDE.md`, `RESEARCH_REPORT.md`. `CLAIM_LEDGER.tsv` scopes all claims. Inherited V11 handover, report and ledger included. Full prior archives in continuation bundle.

Reproduce in Python 3.13.5 with requirements.txt (tested Linux, CPU only):

```
sha256sum -c SHA256SUMS.txt
python freeze.py
sha256sum -c PROTOCOL.sha256
OPENBLAS_NUM_THREADS=1 python experiment.py > run.log
python audit.py > audit.log
sha256sum -c DUAL_PROTOCOL.sha256 PORTFOLIO_PROTOCOL.sha256
OPENBLAS_NUM_THREADS=1 python dual.py > dual.log
OPENBLAS_NUM_THREADS=1 python portfolio.py > portfolio.log
python audit_extensions.py > extension_audit.log
```

Run in a copy if you want original raw data preserved. Timing/environment files will change on rerun, and LP solutions may vary by solver version; exact audits must pass for reported certificates. Extension audit asserts primary/dual complementarity for the observed protocol, not a claim about every numerical run. Requirements pin tested versions. Manual source encoding, source references and mathematical proofs in report. No external proof assistant, model inference or GPU. Stronger comparator and dual experiments frozen separately after primary results; not blind holdouts. Prior archives preserved in complete bundle. Original full N176 not included in supplied material.
