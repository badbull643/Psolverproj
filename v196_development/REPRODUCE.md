# Reproduce V196
Extract v196_complete.tar.xz into an empty directory and cd v196_development.
Python 3 with greenlet (runtime.txt records exact installed version).
Verify source_frozen.sha256, harness_frozen.sha256, inputs_frozen.sha256,
library_frozen.sha256 and results_frozen.sha256 with sha256sum -c.
Run PYTHONPATH=. python -m unittest discover -s tests -v.
For full primary rerun in a working copy, move results_v196 aside;
run PYTHONPATH=. python audit/run_v196.py; then python audit/reference_v196.py
and PYTHONPATH=. python audit/score_v196.py.
Cold workers use only frozen problem inputs and frozen libraries. Reference
answers stored in archive for replay/scoring, not copied into child.
Results contain raw answer/certificate (or absence), stdout, stderr,
process metrics, replay.json, detailed summary and CSV. Older raw
runs remain preserved in parent archive. Wall, CPU and RSS vary with
machine; paid is a heterogeneous operation count. Do not change the
frozen research archive during reproduction.
