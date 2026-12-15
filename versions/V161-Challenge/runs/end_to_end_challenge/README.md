# Replay the challenge

From archive version root:

    export PYTHONPATH=.:tests
    sha256sum -c runs/end_to_end_challenge/protocol_source_sha256.txt
    sha256sum -c runs/end_to_end_challenge/followup_source_sha256.txt
    sha256sum -c runs/end_to_end_challenge/verification_source_sha256.txt
    python tests/v161_end_to_end_challenge.py
    python tests/v161_end_to_end_followup.py grid6 interval29 cap3
    python tests/v161_end_to_end_stretch.py
    python tests/v161_end_to_end_diagnose.py grid6 cap3 grid7
    python tests/v161_end_to_end_verify.py
    python -m unittest discover -s tests -p 'test_*.py'

Primary experiment fixed before execution. Stretch grid7 and extended
incumbent run were added afterward and explicitly separated. Extended
incumbent skips cases already exact. The original primary result JSON
retains initial interval, and extended_incumbent JSON retains new verified
witness. All results include representation certificate, independent
projection crosscheck, local DAG, actual task population events, action
selection rows, performance and baseline after completion. Reports never
use reference optima during search. Cover-only diagnosis is post-hoc,
not part of original acquisition. The full proof chain is rechecked by
v161_end_to_end_verify.py, which accepts optional case labels.
