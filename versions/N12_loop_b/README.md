# Loop B certified template growth — additive checkpoint
Read RESEARCH_REPORT.md first. This is not N224 and contains no model inference. Previous checkpoint files copied as dependencies. Python 3, SymPy (prior engine dependency). No network or generated code execution required.

- Verify `sha256sum -c SHA256SUMS.txt`.
- `python verify_run.py` replays saved labels, conservation proofs and negative span certificates.
- `python loop_b.py` reruns primary experiment using locked split; writes candidate, library, ledger and results JSON. Back up original timings before rerunning. `python posthoc.py` reruns the separately labelled retrospective ablation. `freeze_loop.py` generates the authored split (do not regenerate before reproducing frozen run).
- `PROTOCOL.sha256`, `SPLIT.sha256`, `BENCHMARK.sha256` and `LIBRARY.sha256` record locked inputs/library. `run.log` and `posthoc.log` are original outputs. `verification.log` records independent replay. `candidates.json` preserves the unpromoted template and training failure certificates. All earlier archives unchanged.
