# V62 · Reproduce and inspect

Read the unchanged [RESEARCH_STRATEGY_GUIDE.md](RESEARCH_STRATEGY_GUIDE.md), [V62_RESEARCH_REPORT.md](V62_RESEARCH_REPORT.md) and [DIRECTIONS_THEOREM.md](DIRECTIONS_THEOREM.md). V62_Invariant_Lab.html opens offline with JavaScript. Click a square, inspect the line weights, and remove one direction to see a cover. The presentation uses three genuine integer solver certificates translated to their original names.

Extract the checkpoint ZIP and run in the extracted folder using standard CPython 3.12.16 with assertions enabled. No third-party Python packages, model or network required.

    python replay.py

On Windows py -3.12 replay.py is an alternative. Allow about a minute on a comparable computer. The wrapper verifies integrity snapshots and rebuilds 25 deterministic files in a disposable folder. Measured *_ns.json files preserve local nanoseconds and are omitted from byte comparisons. Different platforms or interpreter versions can change byte identity. Running individual scripts directly overwrites their outputs. To verify the lab's embedded data and optionally its logic use the following.

    python lab.py
    node test_lab.js

Node.js is needed only for the second optional command. Its simulated controls cover all 170 squares, 13 line sequences and three reduced covers. The layout was not browser-tested.

## How to read the evidence

- PLAN.md and DESIGN.md define the primary task, proxy costs, training and cap. PLAN.sha256, INPUTS.sha256, FREEZE.sha256, MODEL.sha256 and SCORE.sha256 are local phase hashes. EXTENSION.md, RECOVERY.md and GENERALISATION.md label follow-ups in chronological order. SHA256SUMS.txt covers every other top-level checkpoint file.
- make.py regenerates train.json and test.json. Each instance is [number of items, list of allowed masks]. Bit i stands for displayed item i. The metadata in meta.json is separate, training entries first, then test. perm maps original to displayed item. IDs start at zero. Some structures repeat under permutations. No inputs were filtered by outcome.
- engine.py implements first, mrv, parts, parity, three, lift, both, wait and each in that order. fit.py records training outcomes and the fit. Input features and all trial counters are in features.json and trials.json. model.json contains the fitted rule and best fixed policy. A decision node, if present, is [feature index, threshold, left, right] with values up to and including the threshold going left. V62 produced a single leaf.
- score.py builds cases.csv, summary.csv, proofs.json and score_ns.json. Search and independent checking times for the nine methods are stored as pairs per instance. Learned and fixed results reuse their selected method. cost is the primary penalised score. search and bill give the actual work proxy before penalty. size is compact JSON byte length including the cap marker when unresolved. The common subset excludes any instance where at least one method reached its cap. proof counts in cases.csv include local rules saved before a delayed restart. The full list of work components is in DESIGN.md and engine.py.
- verify.py is the standalone original-incidence checker. A yes proof contains indices of the selected choices. A no proof maps decimal uncovered masks to rules. A cut names an obligation and requires a child mask for every possible way of covering it. A part names a separated region that fails the gcd condition. A mod rule gives modulus and displayed-coordinate weights. Cap is unresolved. For instance, in a Python shell in the checkpoint folder you can run the following to check a specific result. The returned number is the checking work.

      import json
      from verify import check
      n, masks = json.load(open('test.json'))[4]
      proof = json.load(open('proofs.json'))[4]['wait']
      print(check(n, masks, proof))

- diagonal.py constructs integer obstructions. extra.py stores the 12 mathematical probes, their coefficients and original menu checks in probes.csv and probes.json. A found value of 0 must be interpreted with status. A growth cap is inconclusive. delayed.csv and delayed.json describe the extra delayed integer policy, with a fresh restart under the residual budget when necessary. extra_ns.json holds probe time pairs for integer extraction and the root menu, plus the 72 delayed times.
- recover.py records the two post-cap increasing prime-power searches in recovery.csv. recovered.json includes the successful first passes and recovered entries. patterns.csv decodes each weight sequence after unshuffling, as coefficients in the binomial basis 1, t, choose(t,2), etc. Each finite difference is computed around the cycle. Probe IDs and line IDs start at zero. The third and fourth torus blocks use x+y and x−y.
- directions.py checks the explicit formulas and reduced covers, then attempts six anonymous extractions with larger numbers of projections. directions.csv includes fallback attempts, peak bit sizes and work. higher.json contains the actual proof objects and anonymised sets. Timings include integer failures and subsequent recovery. Matrix work in these extensions is an entry count, excluding some preprocessing, cap detection, gcd scans and representation conversion. It does not accurately price long integers. Use the timings as well.
- audit.py reloads the held and exploratory proofs, tests the signed example, exhausts small normalised board weights and tests 736 small systems. The latter include all systems on up to three items, all families of up to three nonempty sets on four items, and all simple graphs on four vertices. The *.log records are deterministic script outputs. The separate continuation ZIP includes the checkpoint, top-level reading material and the byte-identical V61 continuation with prior research.
