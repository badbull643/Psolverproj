# V11 standalone checkpoint

Read `CONTINUE_FROM_V11.md`, `RESEARCH_STRATEGY_GUIDE.md` and `RESEARCH_REPORT.md`. All code and raw measurements included; the original N176 complete archive is not available here. Full continuation bundle nests verified V10 archive and this checkpoint. Exact polynomial arithmetic; Python 3.13 and SymPy 1.14.0 in measured environment (see environment.json). Linux signal timer used; on Windows use WSL or adapt timer (do not silently remove caps). No GPU, external API or network required to reproduce computation. Public problem source links in report; no network used by scripts.

From extracted checkpoint root:

```
sha256sum -c SHA256SUMS.txt
python freeze.py
sha256sum -c PROTOCOL.sha256
sha256sum -c TRANSFER_PROTOCOL.sha256
sha256sum -c WORKLOAD_PROTOCOL.sha256
python experiment.py 3
python audit.py
python transfer.py
python workload.py
```

Use a copy when rerunning because outputs and timing logs will differ from archived originals. Capture stdout if logs desired. Frozen protocol reproducible; result timings are machine-dependent. Verify integrity before any modification. Source and raw result files separate; `audit.py` checks exact symbolic identities and independent Fraction trajectories; same SymPy backend is not a separate formal proof checker. `transfer.py` verifies parts of manually supplied IMO proofs and finite DP; not an automatic theorem prover. `workload.py` is an exploratory matched-common-success test, not independent evaluation. See claim ledger for scope.
