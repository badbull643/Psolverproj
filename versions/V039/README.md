# V39 reproduction

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V39.md and V39_RESEARCH_REPORT.md. Python 3.12.16, standard library only. Use a fresh copy with assertions enabled. Verify before replay.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python gen.py
    python run.py
    python retry.py
    python second.py
    python audit.py
    python transfer.py

Scripts overwrite JSON, including timing fields. Original logs are preserved. Plans and hashes record successive decisions locally, without external time stamps. missing.log records the initial audit import error. The corrected audit is audit.py. diagram.py implements compilation and restriction. spectrum.py implements the two-sided basis algorithm. No full expansion is required by run.py. The small reference checks use full tables.

Circuit records contain input count, topological gate list, output index and weight vector. Inputs start at zero and gate indices continue after inputs. Operators are ! for NOT, & for AND, | for OR and ^ for XOR. Case names beginning s are small and t indicates structured selection. results.jsonl lists name, simplifier mask, simplifier seconds, DFS order seconds, DFS run and numeric run. retry.json gives order time, spectral run and comparator. second.json lists the same triples for small-support-first and grouped orders. transfer.json stores input circuits and follow-up outcomes. Audit logs and audit.json give aggregate counts and per-order direct depth, spectral result or stop, and time. Totals may vary.

Bit masks encode coordinate sets by bit position. In cert, degree is the largest weight, witness a corresponding mask and forced the common maximum support. Each exclude row gives coordinate, maximum weight without it, and a witness. A weight of −1 means no term survives omission, with a placeholder zero mask. The width is the maximum live diagram layer size. Vectors counts generated candidates in both passes. Bits refers to normalised retained and pivot entries. Trees use test, parity mask and two children or leaf, input support mask and diagram node ID. Recompile using the matching order before reading node IDs. verify in run.py reconstructs the function. Timed spectral discovery uses unit costs on structured cases. audit.py performs independent direct evaluations and signed-count checks.
