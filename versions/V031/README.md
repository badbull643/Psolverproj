# Shape of a Problem · V31 checkpoint

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V31.md and V31_RESEARCH_REPORT.md. Tested on Linux with Python 3.12, SymPy 1.14, NumPy 2.3.5 and SciPy 1.17. Use a fresh copy. Original times are retained in logs and raw.json. Reruns change timing fields.

    sha256sum -c SHA256SUMS.txt
    python cases.py
    sha256sum -c FREEZE.sha256
    sha256sum -c JOINT.sha256
    sha256sum -c RECODE.sha256
    OPENBLAS_NUM_THREADS=1 python run.py
    python audit.py
    python joint.py
    python joint_audit.py

inputs.json contains [name,A,B]. raw.json records each method's answer and three elapsed times in seconds, plus simple ranks. Negative one indicates infeasibility. C is the intermediate form, M the measurement matrix and weights the diagonal decoder. trace stores eliminated directions. Empty M denotes no measurements. spectral contains the rank and two minimum eigenvalues or null when skipped. coordinates stores size, zero-based subset and trials. joint.json contains direction representatives and tuples [first name,second name,admissible direction indices,reuse first,reuse second,grid indices]. Grid order is (1,0),(0,1),(1,1),(1,-1) for invisible directions. Symbolic strings are trusted local expressions. Each stage's hash file is an internal record. See JOINT.md and RECODE.md for exploratory changes.
