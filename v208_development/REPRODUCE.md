# Reproduce V208
Requires verified adjacent v205_development, v206_development, v207_development archives (see prior version archive indices). The source and inputs were frozen in separate local commits before the primary; the local git bundle preserves their order. GitHub publication follows scoring.
```sh
sha256sum -c source_frozen.sha256 inputs_frozen.sha256 acquisition_frozen.sha256 results_frozen.sha256
PYTHONPATH=lean_source python tests/test_symbolic.py
```
Use a disposable extraction. The archived V207 inventory census is copied unchanged as the starting curriculum evidence. Move original diagnostics/recovered and diagnostics/acquisition aside before reconstructing. Run `PYTHONPATH=../v205_development python audit/recover_traces.py`; then `PYTHONPATH=lean_source python audit/acquire.py`. The original archival runtime is only in this offline teacher step. Use exact archived parent source/library. Move original results aside before re-running `PYTHONPATH=lean_source python audit/run.py`; independent references are generated with `python cases/reference.py` and must be frozen before the run. Score with `PYTHONPATH=lean_source python audit/score.py`. Preserve originals and negatives. Resource timings vary by machine; exact answers, binding, ledger and gate comparisons matter.
