# Reproduce V210
Place this directory beside the verified v205_development, v206_development, v207_development and v208_development archives (see their archive indices). From the V210 directory:
```sh
sha256sum -c frozen.sha256
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scalar_source python tests/test_foundation.py
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=literal_source python tests/test_foundation.py
sha256sum -c results.sha256
```
For a fresh run, retain the original results directory under a separate name, then:
```sh
PYTHONDONTWRITEBYTECODE=1 python audit/run.py > rerun.log
sha256sum -c frozen.sha256
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../v208_development/lean_source python audit/score.py > rescore.log
```
Check the recorded expected aggregates and per-case outcomes. Fresh timing/process hashes need not be identical. The primary experiment imports no scoring/reference files into worker directories. The original local freeze commit is in the bundled Git history. The supplemental archive review is not part of the frozen worker/test input.
