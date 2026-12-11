# V28 checkpoint

Read V28_RESEARCH_REPORT.md and the unchanged RESEARCH_STRATEGY_GUIDE.md. The continuation includes the byte-for-byte V27 continuation with earlier history. Use Python 3.12 or later. No additional packages needed. Reproduce in a copy because logs and timings will change.

    sha256sum -c SHA256SUMS.txt
    sha256sum -c FREEZE.sha256
    sha256sum -c FOLLOWUP.sha256
    python experiment.py
    python repair.py
    python baseline.py
    python audit.py

raw.json has records [name, source, bad, results]. Proof atoms are [left index, right index, sign, comparison]. A witness is an index into bad. repair.json has [name, result, elapsed ns]. A clause rejects when signature AND mask equals value. Source and bad observations are sets for Boolean repair. FREEZE and FOLLOWUP mark successive stages.
