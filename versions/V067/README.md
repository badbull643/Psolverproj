# V67 · Files and replay

Start with [the report](V67_RESEARCH_REPORT.md), [proofs](V67_THEOREMS.md), [interactive examples](V67_Jump_Explorer.html) and [handover](CONTINUE_FROM_V67.md). Open the HTML locally with JavaScript enabled. The chart logic was exercised with simulated DOM controls in Node, without a visual browser test.

## Reproduce from an extracted copy

Use Python 3.12 with SymPy 1.14.0 for the geometry identities. Other mathematical diagnostics use only the standard library. Optional Node.js runs the interactive logic test. Run from the directory containing this file with assertions enabled.

```sh
python -m pip install sympy==1.14.0
python replay.py
```

The replay validates hashes, runs the scripts in an isolated temporary directory and compares deterministic outputs. Timings are excluded. It does not automate reading the source material, generating the proofs or grading them.

## Chronology and evidence

1. PLAN.md and SELECTION.sha256 preserve the full-day selection. ATTEMPTS.md, algebra.py, EXTENSIONS.md and FIRST.sha256 fix the first arguments and extension questions. The algebra script is the corrected version, with the original error documented in the attempt.
2. After solution consultation, DESIGN.md and DESIGN.sha256 fix the diagnostic grid. CODE.sha256 covers run.py and the previous design digest. These are local integrity records. They do not prove a date of registration.
3. Running run.py produces divisors.csv, offsets.csv, certificates.json, results.json and times.json. Indices in divisors.csv are zero-based, with −1 for no failure. The offset mask uses bit j−1 for jump j. Polynomial coefficient arrays start at the constant. Denominators are unreduced. The two routes are raw search and reduction by gcd followed by search. Row counts include failed prefixes. To regenerate every prefix use the deterministic search loop in run.py.
4. audit.py checks the divisor answers by direct enumeration of factor pairs and all relevant congruences. It also derives the corrected scan costs and verifies the certificates directly against the original jump polynomial after dividing offsets. audit.json and audit.log record results. The first attempted comparison in the audit overestimated the scope of forward dominance. The report records a counterexample.
5. constructive.py implements the later constructive proof and writes constructive.json. The first contiguous positive block permits early stopping. constructive.log reports timings and sizes. explorer.py rebuilds the offline HTML from certificates.json. test_chart.js checks the script in Node. replay.log records the clean rerun.
6. See CLAIM_LEDGER.tsv for scope. SHA256SUMS.txt covers every other packaged file. Only the master also carries previous archives.
