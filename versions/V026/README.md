# V26 executable checkpoint
Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V26.md and V26_RESEARCH_REPORT.md. Tested on Python 3.12.16 with SymPy 1.14.0. No GPU, network or private data needed once dependencies are installed. Run in a fresh copy. Re-execution replaces JSON files and changes timings. The study used three primary runs in one process, approximately 96 seconds here. Wait for engine.py to finish before auditing.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python engine.py
    python roots.py
    python audit.py
    python orbit.py
    python orbit_audit.py
    python signs.py

For Windows use Python with the same dependencies in WSL because resource records process memory. Verify the original manifest before reruns. Protocol hashes cover the plans and solver inputs or generators, not mutable results. No post-run protocol edits. The raw logs and independent audit logs remain the reference. The premature audit log records a timing mistake, not a mathematical mismatch. Do not treat attempts.md as corrected solutions.

inputs.json contains [name, maps, start, query] in homogeneous coordinates. In raw.json each input has four arms. log contains a record per degree, proof is a list of [monomial, rational coefficient], zero-based repeated indices, last variable 1. Empty proof means failure at this degree. Guided dual triples are [move index, output monomial, multiplier], with empty list also representing the zero functional when g=0. trace lists independent product and pivot choices. Stats are partial work counters defined in the report. Times are seconds, summary ms. orbit.json contains degree logs with spanning states and separating relations. roots.json uses root index words, empty word is 1. signs.json records dimension, generators, predicted weight per query and both rank results (missing keys mean no separation). signs.log ends with the conventional BFS test. The checks are internal and exact, with shared software dependencies.
