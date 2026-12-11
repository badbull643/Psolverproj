# V29 reproducibility
Read RESEARCH_STRATEGY_GUIDE.md and V29_RESEARCH_REPORT.md. Python 3.12, SymPy 1.14.0, SciPy 1.17.0, NumPy. Linux resource module. Use a copy to preserve logs. First verify the hashes, then reproduce in order.

    sha256sum -c SHA256SUMS.txt
    for p in *.sha256; do sha256sum -c "$p" || exit 1; done
    python run.py
    python rank.py
    python audit.py

initial_audit.py is the superseded failing checker, retained for history. inputs.json entries give name, dimension and outputs. Each output has lower and upper lists of [slope,constant]. raw.json has answer and three timings in ns per method. Bit i means coordinate i is observed. linear stores three rank and row choices. rank.json stores status, orientations and seconds. A yes vector starts with v, then blocks of t and 2n absolute values. A no vector lists dual multipliers in system row order. Each scale row comes first, then negative and positive inequalities per absolute value, then the sum bound. Projection constraints for already constant pairs need no rows. Hashes are local records. See FOLLOWUP.md for the post-primary change.
