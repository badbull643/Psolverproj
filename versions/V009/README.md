# V9 checkpoint
Start with `CONTINUE_FROM_V9.md`, `RESEARCH_STRATEGY_GUIDE.md`, `RESEARCH_REPORT.md`. `CLAIM_LEDGER.tsv` separates proof, test and limitations. This is a compact standard-library Python checkpoint. Full inherited history is in the accompanying continuation bundle (original N176 not included in V9 inputs).

Reproduce in an extracted working copy (Python 3.10+ recommended; tested 3.13.5). First verify `SHA256SUMS.txt` and `PROTOCOL.sha256` using sha256sum or PowerShell Get-FileHash. Then:

```
python benchmark.py > benchmark.log
python verify.py > verification.log
python profile_queries.py > query_profiles.log
python separator.py > separator.log
python dynamic.py > dynamic.log
```

`freeze.py` optionally regenerates the frozen protocol; do not run before inspecting the supplied protocol/hash. Regenerated timings vary and archives' hashes no longer match after rerun; compare counts, widths, work counters and audit checks, not hashes of timing fields. `benchmark.py` checks protocol hash before execution. Raw `results.jsonl` has all 110 records including capped outcomes and exact quotient graph data. Verification reference uses independent algorithms. Secondary experiments are exploratory; no additional LLM inference. No installs/GPU needed. VE caps are requested-cell batches, not executed work for rejected batches. Input size/parse, solver timings and cost limitations in report. Original upload hashes in `archive_provenance.json`.
