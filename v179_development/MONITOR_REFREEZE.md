# V179 harness-only refreeze (aborted first primary attempt)
The frozen runner's wait loop failed to repeat the nonblocking wait4 call
after sleeping. Four first-case processes wrote certified outputs and exited
0 but were mistakenly recorded as watchdog=true at 12 seconds. The remaining
attempt was aborted, with all accessible raw output retained in
aborted_monitor_attempt/ (four complete process records; several partially
started files may exist). These records are excluded from scoring. No
mathematical source, input, reference, budget, order or catalogue policy
changed. Fix: repeat wait4 after sleep and explicitly reject watchdog
records in both runner and replay. A simple subprocess polling/blocking
smoke test confirmed the monitor mechanism. All five arms restart from empty
catalogues; diagnostic runs were not started in the prior attempt.
The cohort was authored and committed after the original engine freeze,
but the first-case results were exposed before this harness refreeze.
No blind claim. Source and cases remain byte-identical; the corrected
harness and revised manifest are frozen before restart.
