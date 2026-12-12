# V38 reproduction

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V38.md and V38_RESEARCH_REPORT.md. Use a fresh unpacked copy with Python 3.12.16, Linux and SymPy 1.14 for the Olympiad geometry calculation. Keep assertions enabled. Check hashes before replay.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python finite.py
    python compact.py
    python pairing.py
    python marginal.py
    python affine.py
    python quotient.py
    python geometry.py

Scripts replace JSON and timings may change. Original logs are preserved. The plans and checksums record successive local freezes without external timestamp authority. pairing.py derives the matched comparator from the bundled compact.py source. Run only trusted copies.

all.json records truth integer, optimal depth, optimal first-coordinate mask, weighted degree and intersection mask. Bit x of the truth integer is the output on assignment x, with coordinate zero least significant. weighted.json adds n, case index, weights and counters. polys.json stores n, denominator and shuffled pairs of character mask and integer Walsh numerator for the sign function. trees.json and pair.json record status, depth, counters, time, tree and verification time. Trees contain [query bit mask, zero child, one child] or [character mask, signed numerator] at leaves. The latter represents an exact parity with possible sign flip and charges one query per set bit. A cap gives a null tree. marginal.py prints checks of low-order transcripts, promises and switches.

affine.json records n, legal input integers, output masks, offset, costs, relation flag and solver results. Flag zero requires the whole output, one allows any active bit and index three when zero. Solver results are cost, tree, seconds and counters. Internal nodes specify batch and children keyed by projected assignments. quotient.json holds latent dimension, ordered linear forms, offset, prices, truth table integer, optimum, optimal root mask, spectral lower bound, tie-aware mask and first-representative mask. attempts.md and geometry.py are the frozen public transfer record.
