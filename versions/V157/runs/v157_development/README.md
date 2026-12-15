# V157 reproducibility

From the version root, use PYTHONPATH=.:tests.

    sha256sum -c runs/v157_development/protocol_freeze.txt
    python tests/v157_experiment.py
    python tests/v157_controls.py
    python -m unittest discover -s tests -p 'test_*.py'

First script freezes target workload, variant radius/cap, construction
and proof allowances, optimization node cap and quantum. It launches a
cold actual V155 population; no saved V156 cap-set certificate is read
for acquisition in the primary experiment. In the primary run the
first small-context scope is selected by ordinary T admission query.
The actual initial cutoff and resume keep the same scope object.
Certificates independently replay after each positive target. Pair
oracle and bitmask optimum references are independent post-checks.

Output JSON includes original target admission, candidate contexts,
actual symbolic selector task IDs and rows, chosen training scopes,
construction trial charge, local negative/positive transfer attempts,
exact certs, solver continuation snapshots, and task event ledger.
The most important files are cold_cap3.json, warm_cap4.json,
cold_dom4.json, rejected_then_checked.json, cross_source_only.json,
control_direct.json, population.json and corresponding certificates.

Supplemental control deliberately loads the primary cap-set program,
but must run a real transport task on its original source and acquire
it before changing source. It is not the primary cold discovery.
The adversarial seed is a manually specified elementary composition
for the negative control only, checked by the existing checker in
that very population. It is never supplied to the cap-set or cube
primary search.

Exact proof check, direct parity, literal predicate witness evaluation,
independent enumeration, and source/parameter binding are separate
checks. Wall figures are single-run diagnostic observations, not
statistical benchmark claims. Cold cap3 reported wall includes an
extra independent certificate replay/support comparison before
optimizer dispatch; most other representation times omit that
supplemental replay. The 60-second request deadline is checked at
whole-slice/whole-proof boundaries. No timings or trials are claimed
for operations not run. The optimizer node cap is only 3000 here,
kept separate from V156's deeper optimization trials.

All inherited code, tests, and run files are left intact. V157 adds an
opt-in module, workload, tests and records. V156_STATUS.md preserves
the immediate predecessor. FROZEN_SHA256.txt covers the release.

The new regression tests cover the actual old 4096 boundary, generic
variant grammar, no-train unresolved result, positive/negative
transport and resume, foreign optimization guards, live direct scope
retention, recorded support and certificate replay, independent
optima, repeated identity, direct parity and frozen protocol hashes.
