# V185 training-only harness refreeze
Original training completed, including successful replay; however the
pre-primary source-hash check detected inherited scheduler output
psolve/_plans/plan_15.py changed and plan_33.py newly created. The primary
never started. Original learning freeze: 1b66f274be61d8d0cecf8bc25dc9036a8795dbc9.
Void the entire original training run, preserve all records and modified
generated plans in invalid_training/. Restore original bytes from V184
and verify original engine manifest. No engine, parameter, input or
evaluation changes. Train again from prior_knowledge.json on the exact
same inputs, same 3s/paid settings, same route order and promotion logic.
Only change: training worker subprocess cwd and package copy isolated
for every trial, preserving generated plan files as run artifacts rather
than shared source changes. Primary harness already uses isolated copies
per case; its two internal route workers share only the same case's
directory, not between cases. Holdout cases never entered either training.
The original manifest and input hashes remain fixed. Refreeze the revised
training harness before rerunning. The initial learned catalogue remains
in history but is superseded and not used in primary. This is a harness
correction, not an engine improvement or result selection.
