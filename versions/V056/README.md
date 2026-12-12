# V56 reproducibility

Read V56_RESEARCH_REPORT.md. Open V56_Example_Lab.html offline in a modern browser with JavaScript enabled. The default target is the two-loop case. Use “Run to end” and change the question limit to compare the three trees. “Outside the grammar” simulates five successive A steps. No network or model is needed.

Unzip the checkpoint, open a terminal in the extracted directory and run the following with CPython 3.12.16. Use an ordinary interpreter with assertions enabled. On Windows the command can also be launched with py -3.12.

    python replay.py

This verifies recorded hashes and rebuilds all deterministic JSON, CSV, logs and the example lab inside a temporary folder, then compares bytes. Allow roughly one to two minutes on a comparable CPU. The timers in *_ns.json are preserved as measurements and excluded from rerun byte comparisons. Different Python versions or platform line endings may affect exact file comparisons. To verify just the structural and decision certificates against the supplied data, run in a working copy as audit.py writes its timer.

    python audit.py

Optional JavaScript logic test with a recent Node.js runtime and no modules to install

    node test_lab.js

The test uses a minimal document stub and simulates all 2,697 in-catalogue journeys plus the omitted rule under each limit. It does not test browser layout.

## Files

- PLAN.md, PANELS.md, FREEZE.sha256 and EXTENSION.md record design stages. RESEARCH_STRATEGY_GUIDE.md and language.py are unchanged from V55.
- study.py 3 and study.py 4 create dev.json and main.json. The engine and the scalar checker in language.py encode an arrow as [source, label, destination], with labels 0 for A and 1 for B. Only vertex 0 is distinguished.
- Each bit i in an answer integer means class i accepts. The index array maps syntax in language(cap) order to its representative ID. Cases store nodes as [query IDs, price, yes, no]. A single ID indexes representatives followed by random examples. A pair means glue two representatives at their roots. Root node is 0. Negative pointer −1−i indicates class i. Times in case data are [label count, cumulative arrows] by target, independent of wall time.
- summary.py writes both metrics CSV files. id is a count of targets, left is mean survivors, error and amb are fractions of target-example pairs, glued is mean number of glued questions encountered.
- panels.py enumerates achievable answer subsets on small panels. five.py creates five.json with [answer integer, example] rows. bound.py creates bound.json with reference rivals and covers.
- opt.py tries four question libraries for uniform optimum. Its timing keys are per-search and total. capfive.py gives an initial 14-depth tree, thirteen.py the certified 13-depth strategy. strong.py uses greedy search on the same five and six libraries. Extension trees store [actual example, yes, no]. The optimal_five filename denotes worst-depth optimality only.
- audit.py checks scalar answers, assignments, tree leaves, independent structure generation, signatures and the second cover recursion. controls.py supplies restriction, omission and word-family checks. transfer.py runs the bounded subset DP. lab.py builds the portable demo from template.html and the saved trees.
- five_ns contains generation and signature stages. capfive_ns contains first upper construction and partial-cover feasibility. Other timing files use named keys or a single elapsed duration in nanoseconds.
- SHA256SUMS.txt covers the top-level files other than itself. The separate continuation includes this entire checkpoint and the byte-identical V55 continuation plus a short reading set.
