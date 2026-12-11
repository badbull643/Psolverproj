# V10 standalone research checkpoint
Read `RESEARCH_STRATEGY_GUIDE.md` and `CONTINUE_FROM_V10.md` first. `RESEARCH_REPORT.md` is the complete current report, `CLAIM_LEDGER.tsv` states scope/negative results. V9 documents are preserved. Original N176 archive is not included.

## Replay (Python 3.13.5 tested, Python standard library except SymPy 1.14.0)
Run in extracted checkpoint directory. First check manifest (`sha256sum -c SHA256SUMS.txt` on Linux; Windows PowerShell can use Get-FileHash). Use a copy for replay because results/logs include machine-dependent timings. Install `sympy==1.14.0` if needed. `python freeze.py` regenerates frozen input deterministically; verify `PROTOCOL.sha256`. Or use archived protocol directly.

```
python walsh.py
python polynomial.py
python audit.py
python proof_extract.py
python repeat.py
```

`walsh_results.json`, `walsh_certificates.json`, `polynomial_results.json`, `audit_results.json`, `proof_certificates.json`, `repeated_timings.json` contain raw results and certificate data. Scripts assert agreement, verify certificate derivations/closure, and check exact induction identities. Logs preserve original runs; environment and read/parse timings recorded. Numeric timing values differ across machines. No GPU, model inference, or network needed after SymPy install. Caps are logical bounds, not hard memory/time caps. Input syntax and grammars supplied; no broad solver-performance claim.
