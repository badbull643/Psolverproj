# V32 reproducibility
Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V32.md and V32_RESEARCH_REPORT.md. Python 3.12, SymPy 1.14, Linux. Run on a fresh copy. Timings change. Plan files are internal freezes at successive stages.

    sha256sum -c SHA256SUMS.txt
    python freeze.py
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python run.py
    python jet.py
    python transport.py
    python audit.py
    python lift.py
    python lift_audit.py
    python group.py
    python slack.py
    python geom.py

The main run took about 82 seconds here. The geometry script prints the K ordinate followed by the determinant, expected zero. The historical attempts primitive.py and sparse.py were interrupted during high_mix. Their partial logs, code and plans are retained. The completed transport.py method and audit.py check the flows via Lie derivatives. Use the trusted bundled data for symbolic parsing.

inputs.json stores name, expanded expressions and linear recoding. raw.jsonl contains name and arm results plus three seconds values. history entries give degree, coefficient matrix dimensions, kernel dimension and generic rank. Each returned field is paired with a finite time map or null. The audit counter labelled primitive refers to the completed transport run. jet.json contains affine anchor tests. lift.json records expanded nonlinear input and answers by degree cap including anchor, maps and rejected real regular images. group.json lists composition tables, identity and minimum generating indices starting at zero. bounds.json and bounds_raw.json are the V31 inputs and results. slack.json records endpoint kernel dimension and basis for translations preserving the selected answer.
