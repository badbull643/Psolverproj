# V161 reproducibility

From the version root:
    export PYTHONPATH=.:tests
    sha256sum -c runs/v161_development/source_sha256.txt
    python tests/v161_experiment.py
    python tests/v161_controls.py
    python -m unittest discover -s tests -p 'test_*.py'

The primary script cold-starts on independently checked V156 d4 projection
and then reuses that live proof catalog on source-restricted d5. No archived
local proof imported, no global d5 projection or optimizer. It records
actual symbolic decision term task IDs, raw offers, outcomes, paid work,
proof dependency DAGs, original source witness, and fresh independent
validation. Added bounded cold-source exploration and reran primary script
after the initial runs (experiment_final.log). Sensitivity and cold-source
controls in controls.log, pilot_sensitivity.json and cold_source_control.json.
Old test seed and new random seed tested at matched direct proxy/branch
budget; recursive V160 comparison historical with branch-only budget.
Control with pilot length altered after observing initial outcome, not a
prospectively frozen blind benchmark. All proxy weights explicit in code
and each result, measured wall time separately. See STATUS.md for caveats.
