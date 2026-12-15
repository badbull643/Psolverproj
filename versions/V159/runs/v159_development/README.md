# V159 adaptive bound acquisition reproducibility

From version root:
    export PYTHONPATH=.:tests
    sha256sum -c runs/v159_development/source_sha256.txt
    python tests/v159_experiment.py
    python -m unittest discover -s tests -p 'test_*.py'

This is a development experiment, not a prospectively frozen blind benchmark.
The coupled-cycle control was added after finding the first two unrelated
controls too easy. It uses a fresh catalog; the cube shares the cycle
catalog intentionally. Expected optima are checked post hoc only. The cold
d4 run loads the checked V156 projected target, not V158's local proof.
d5 uses the same runtime/catalog as d4; no full projection or global
optimizer is run. Historical d5 [37,81] remains unclosed.

Artifacts include actual population events, local search proof, full
restricted cover certificates, selected task IDs, first and final phase
records, per-task work, independently checked original witness, and
same-node-ceiling optimization snapshots. Read acquisition JSON for
heuristic estimates (not proof facts), promotion evidence, work and cutoffs.

Budgets are separate units, not a common scalar or end-to-end time budget.
Local table entries include nested setup construction but exclude table
verification; exact search construction and replay nodes are separate.
Restricted assignment probes and promotion restriction rechecks are
separate. The controller does not meter every interpreter operation,
greedy ranking, or verifier CPU against a common hard wall budget.
Candidate grammar, ranking formula, quantum and resource caps are supplied.
One new opt-in control adapter, local_bound, wraps old operations inside
the existing task population. No new T op or branch law. Host orchestration,
restricted to homogeneous covers, still constructs descriptors. Local
search workers use the existing supplied inner cover grammar; this is
not yet recursively adaptive at all levels. No new generic learned
decomposition procedure or proof of arbitrary graph isomorphism.
