# Decision Lab · V48

Open Shape_Decision_Lab_V48.html in a browser with JavaScript enabled. No install or network required. Select a demonstration or enter a problem, prices and search method. Solve, try answers, inspect the bound and export the proof. Lines in the equation interface start at 1. In the proof JSON labels and variable positions start at 0. The checker validates the encoded task. To verify an export use Python 3 with assertions enabled.

    python verify.py shape-proof.json

An optimal result requires both a correct plan and a valid lower proof. Upper-only records arise only in research ablations. The proof keys are decimal M times 2^n plus X, then a dot and the required lower bound. M marks unknown bits. X holds the already fixed ones. Values are answers by variable index or the degree marker, which uses the minimum cost test for relations. The variable a is least significant. Expression precedence is ! then & then ^ then |. For XOR equations each output mask marks all false lines.

## Replay

From the extracted checkpoint on Linux with Node 24 and Python 3.12, no packages required for the main tests, run

    sha256sum -c SHA256SUMS.txt
    python replay.py

The script works in a temporary directory, regenerates tables and HTML, checks all first-pass proofs and compares deterministic records. The optional smoke.js uses Playwright and an installed Chromium specified by CHROME. It was unable to launch here. controls.js uses a simulated DOM. The independent Python checker uses no solver code.

PLAN and FOLLOWUP record successive designs with FREEZE and PARITY hashes. generate.py and parity.py specify the random seeds. bench.js and relations.js run five rotating repetitions. times and rtimes rows store task index, mode, repeat, cost, proved, initial price, states, obligations, feasible plans, degree transforms, proof nodes, serialized length and four millisecond timers for setup, search, extraction and serialization. The dp initial price is null. summary.log and rsummary.log show aggregate results. Proof and verification logs include failures. The optional old.py uses V41 engine.py. The full replay includes it. Start the next session from CONTINUE_FROM_V48.md in the continuation.
