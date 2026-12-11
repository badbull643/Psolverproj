# V33 reproducibility

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V33.md and V33_RESEARCH_REPORT.md. Python 3.12.16 on Linux with SymPy 1.14, NumPy and SciPy (the last two imported by the copied V31 solver). Use an unpacked working copy. Before replay run

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done

Then run these in order. Logs in the archive are the original stdout. Replay overwrites JSON with new timings. Plan hashes are local records of successive decisions, without external time stamps.

    python real.py
    python finite.py
    python challenge.py
    python bridge.py
    python audit.py
    python adapt.py

bounds.json and conventional.py are the V31 inputs and solver. directions.json records hidden columns and seconds before reconstruction. real.json stores M and W, ranks, bit counts and comparator. Empty matrices may need dimensions restored as in audit.py. Rational strings use exact arithmetic. audit.py uses characteristic polynomials to check inertia, paired block positivity, ranks and answer inequalities.

tables.json lists permissible answer bit masks in integer input order. Bit zero is coordinate zero. Mixed versions apply 5n invertible additions, random seed 33. spans.json records pre-decoder results, finite.json adds observations and decoder. Basis elements and observation rows are integers denoting bit vectors. counts are safe subspaces by dimension. full is exhaustive time, fast recursive time, gt greedy, pt periods and ct coordinate and pair filters. direct.json stores rank, observation rows, trials and seconds. methods.py is the reusable prefix of finite.py. challenge.json contains shared directions, weighted records and random tables. bridge.json rows contain weights, number safe, recursive trials, total subspaces and three times in report order. adapt.json gives parity, coordinate and comparison arms, each containing depth, calls, seconds and tree. Nodes contain query mask and zero and one children. A leaf is a one-bit answer mask. Null depth denotes no solution. Scripts use assertions, so keep Python optimisation off.
