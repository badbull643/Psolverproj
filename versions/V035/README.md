# V35 reproduction

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V35.md and V35_RESEARCH_REPORT.md. Use a fresh working copy under Linux, Python 3.12 and SymPy 1.14 for olympiad.py. Keep assertions enabled. Verify original files before replay. Freezes are local integrity records without external time stamps.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python generate.py
    python replay.py
    python large.py
    python audit.py
    python transfer.py
    python gate.py
    python hidden.py
    python matched.py
    python olympiad.py

The slow unfiltered reference in hidden.py takes about one minute here. Timing fields and resource use vary. run.py is the unchanged primary solver and driver. Running it directly intentionally reproduces the historical final assertion on the large identical case after writing 63 records. replay.py calls the same functions for the completed portion only. large.py runs the repair for both large cases. The original failure is in run.log. Replay changes JSON outputs and plan hashes referencing them. All scripts use bundled or generated inputs only.

Each equation is the integer 2a+b with mask a, RHS bit b. Query masks are unshifted. Bit zero corresponds to the first variable. Inputs give dimension and lists of equations. raw.jsonl gives fixed results, filtered and plain adaptive outputs. Fixed local and joint tuples contain rank, observation basis and row indices by obligation. Trees contain q, zero and one children. Lists at leaves give zero-based witness indices by obligation. A root count is the number of permitted first directions before joint recursion. audit.json rows give first fixed, best tied shortest fixed, best joint fixed, minimum depth, cost there, cost with one extra allowed level capped at n, and candidate count one below minimum depth. large.json stores root count, witness or null, seconds. transfer.json includes the 3+5 negative test and private-pair examples. gate.json rows contain equations, intended common direction, tree and time. hidden.json stores recoded tasks, original tasks, filtered root count, successful trees by root, filtered and reference trials, and both times. matched.json stores successful original-coordinate root masks, cached state count and seconds. Logs include diagnostics and timings. Olympiad files retain the prior selection and attempts, with separate subsequent verification.
