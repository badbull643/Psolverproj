# V36 reproduction

Read RESEARCH_STRATEGY_GUIDE.md, CONTINUE_FROM_V36.md and V36_RESEARCH_REPORT.md. Python 3.12.16 on Linux, standard library only. Use a fresh copy with assertions enabled. Verify before replay. Local hashes record successive choices, without external time stamps.

    sha256sum -c SHA256SUMS.txt
    for f in *.sha256; do sha256sum -c "$f" || exit 1; done
    python gen.py
    python small.py
    python check.py
    python strong.py
    python large.py
    python extra.py
    python limits.py

Replay rewrites JSON and may change timings. Logs are from original runs. Allow about half a minute or more. strong.py and extra.py derive matched comparator code from the bundled Python sources at runtime. Run only trusted copies. initial.py and extra_initial.py are historical failed variants. extra_missing.log and extra_collision.log are diagnostics during correction. The primary raw decision stream includes cold searches, completed plans and timings. old.json and targets.json are V35 inputs and audit quantities. Old costs are only checked after discovery. Old depths set the test budget.

Equations use integer 2a+b for coefficient mask a and RHS bit b. Bit zero is the first coordinate. In decisions.jsonl, d is allowed depth, B is minimum coefficient use, slack flags whether every separate depth test is unrestricted at the root. Discovery lists counters and seconds by cost threshold. Each solver arm gives decisions for B−1 and B, with root-to-plan mapping or null, counters and seconds. Plan nodes give q and children for 0,1. Leaves list zero-based original indices, one per obligation. strong.json holds a log and two tests per arm. check.log prints the total, slack subset (all), then recoded, graph and inherited groups.

large.json contains equation lists keyed by h_t. large_results.json gives depth, cost, build seconds and verification seconds by method. trees.json gives the generated intersection plans as nested [mask, zero, one] nodes with integer leaves. extra.json contains the matched edge solver results and the repeated-join cases [equations, tree, generation, construction, verification seconds]. limits.json records depth-indexed K4 costs, optimal roots and counters. The high-rank plan verifier checks leaf implications from transcript equations. Proofs of optimality and origin of the bounds are in the report.
