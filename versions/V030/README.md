# V30 executable checkpoint
Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V30.md and V30_RESEARCH_REPORT.md. Python 3.12 and SymPy 1.14.0 on Linux. Use a copy for reruns. Timing fields change.

    sha256sum -c SHA256SUMS.txt
    python freeze.py
    sha256sum -c FREEZE.sha256
    sha256sum -c FOLLOWUP.sha256
    python run.py
    python follow.py
    python audit.py

inputs.json stores name, matrix and expanded right sides. raw.json contains preprocessing times, W and per-arm results with three timing values in seconds. Decoder keys are integer exponents stored as text. Trace records trial degrees and candidate basis counts or a degree obstruction. A null candidate in root search counts as one attempted extraction. follow.json stores matrix, right sides, answers and time. Use only the bundled trusted expressions with the symbolic parser. The original run logs and frozen protocol hashes are included.
