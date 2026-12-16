# Reproduce V195
Extract v195_complete.tar.xz into an empty directory and cd v195_development.
Python 3 with greenlet installed (same runtime as V190-V194). Verify
source_frozen.sha256, harness_frozen.sha256, inputs_frozen.sha256,
library_frozen.sha256 and results_frozen.sha256 with sha256sum -c.
Run PYTHONPATH=. python -m unittest discover -s tests -v.
The archived results are immutable evidence. To reproduce primary in a
working copy, move results_v195 aside; run PYTHONPATH=. python audit/run_v195.py.
Then run python audit/reference_v195.py and PYTHONPATH=. python audit/score_v195.py.
Wall/CPU/RSS are empirical, not deterministic. All jobs are cold subprocesses,
with only the frozen inputs and libraries copied into each working directory.
The primary results include each answer JSON (or its absence), stdout,
stderr, process limits/outcome, and separate replay.json. Score output,
per-case CSV and the detailed summary are also included. Parent V194 raw
records are preserved in its separate complete archive on the parent branch.
