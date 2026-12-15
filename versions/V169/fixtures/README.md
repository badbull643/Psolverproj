# V162 checked regression and challenge fixtures

The gzipped data archive contains the exact 141 recorded result files opened
by the 473-test regression suite, plus the full V161 end-to-end and V162
joint-evidence-allocation experiment folders (210 distinct files after
deduplication). It excludes the other large historical raw outputs, retained
in the original versioned ZIP archives. Files and their original SHA-256 are
listed in regression_manifest.json. No derived result is substituted.

Run from versions/V162:

    python fixtures/restore_regression_data.py
    PYTHONPATH=.:tests python -m unittest discover -s tests -p 'test_*.py'
    PYTHONPATH=.:tests python tests/v162_verify.py

On Windows PowerShell set `$env:PYTHONPATH=".;tests"` before the unittest
and replay commands instead. The restore script refuses to overwrite a
different file unless explicitly requested, and checks every archive member
against its manifest. To check the archive without restoring data, use
`--verify-only`. The full archives remain necessary to reproduce historical
experiments outside this subset.
