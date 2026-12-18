# Keep the engine intact between experiments

Daniel's standing request, 18 December 2026. Keep every capability accounted for as the engine develops. Daniel clarified that an idea which fails to help need not be brought back. Retain the result and its scope. A record does not require an active implementation, an import, or a mandatory test in every later engine. A smaller test configuration must never silently become the whole engine.

1. Start from the last integrated revision. Identify the parent, active engine and experiment entry point. Extend the register for every new feature, including the supplied mechanisms and costs.
2. Test removal by disabling a feature in a named arm. For a reversible comparison, keep its implementation, evidence, enabled control and restoration command at the baseline revision. For retirement, record the tested scope, decision, evidence and revision. A future experiment can omit it entirely. Record what was disabled, why and for how long. Keep failure cases.
3. Distinguish present, reachable, invoked, used in a decision and beneficial. Record trigger, direct test, negative case, use counts, changes to decisions and measured payoff separately. Zero activations call for investigation. They do not establish uselessness.
4. Run the relevant old checks and the new comparison before promoting an experiment. When changing an existing capability retain the previous revision, document the replacement and compare on the same tasks. A regression or missing check must be disclosed. Do not drop an entry to make a check green.
5. Preserve proofs and their scope. A budget miss or an absent route in an observed graph cannot establish a mathematical impossibility. Keep engine-authored changes distinct from external design.

Start with [the CP19 catalogue](v212_self_application/docs/CP19_FEATURE_RECONCILIATION.tsv), [CP23 updates](v212_self_application/docs/CP23_FEATURE_PROGRESS.tsv) and [CP86 register](CP86/features.tsv). Run `python3 CP86/verify.py` from the project root. This checks the inventory, pinned controls and scoped behaviour tests. Run `python3 CP86/verify.py --full` for end-to-end replay in temporary storage. See [the decision record](CP86/README.md) for observed use, failed comparisons and limits. It cannot detect a capability that nobody recorded, or certify all historical behaviours. Add the next checkpoint's register and test command here.

## CP86 cost and self-application extension

The [six new capability entries](CP86/value/features.tsv) extend the existing
register. Keep the old register and controls pinned. Use
`python3 CP86/value/verify_value.py` for the combined quick checks or add
`--full` to regenerate the complete comparison. The archived comparison includes the wins-only,
single-application, always-consult and equal-sharing controls. The
[decision record](CP86/value/README.md) includes failed comparisons and
zero-use cases. No experiment replaces the default engine by implication.

## CP86 allocation decision

[Four capability decisions](CP86/allocation/features.tsv) record which
mechanisms to keep or retire. Keep shared work as a candidate. Retire the
tested live rule from active development. Its evidence remains available
at [CP86/allocation](CP86/allocation/README.md). Use
`python3 CP86/allocation/verify_allocation.py` for this experiment.
Future versions can leave retired mechanisms in Git history.

## CP86 integrated prototype

[Six more entries](CP86/integrated/features.tsv) describe the common B
runtime and controls. Run `python3 CP86/integrated/verify.py` to reproduce
the [integrated comparison](CP86/integrated/README.md). Keep the simple
FIFO control. The new fixed library and combined configuration do not
earn promotion. Previous experimental schedulers were not reinstated.

## CP88 integrated workspace

Base fa301d8 plus the tracked lab at 2388483. The ten common CP85 files compared byte-for-byte equal. CP88/lab keeps that experiment history with optional bare initialization and per-job continuation in continuous.py. CP86/integrated/campaign.py exposes its vote-based reflection for incremental use. The previous standalone entry points remain. Run python3 CP88/verify.py and add --history for the older checks.

| Feature | Trigger and evidence | Boundary or control |
|---|---|---|
| B state, queue and replay | All jobs. test_restore_across_processes compares complete bytes. test_proof_reuse_and_rejection rejects altered results. | Trusted input. Replays from the initial state. |
| Grammar growth, composition, reuse, continuation | fit and separate. measure.txt records distinct tests, grafts, misses and use of a former trial and procedure. | Five retrieval arms. Reset preserves within-job continuation. Archived editor selection experiments remain separate. |
| Information and generated requests | panel groups conflicting labels, generates a child, rechecks equations, then fits a classifier when possible. | test_stops_without_evidence retains conflicts. Historical C1 learning, support and route studies remain lab experiments. |
| Integer rules and reflection | integer and separable panels. test_mixed records a macro tried without use in the answer. test_controls runs all six choices. | Default both is experimental. Reflection cost recorded separately. CP86 value and allocation remain independent controls. |
| Structural comparison, proof, abstraction | compare, equality, relation. Tests check a conflicting substitution, contextual proof, renamed reuse and corrupted certificate. | The relation route supplies witness semantics. Comparison alone cannot certify equivalence. |
| Sequence synthesis and mutation | sequence runs CP85 Research with its program bank and shadow evaluation. Demo checks a forecast. | A single job enters at a time. The historical multi-job scheduler and repair remain standalone. No claim of mutation benefit. |

Keep negative results with the implementation. Distinguish presence, activation, use and measured benefit. Record any later omission or retirement and keep a reproducible control. The numeric tie and unresolved panel in CP88/measure.txt are part of this checkpoint.

## CP89 extended campaign

Parent 92eddd8. The engine and defaults are unchanged. [The report](CP89/README.md) records all arms, failures, longer continuation, the externally found witness and the single-example intervention. This campaign exercises finite candidate memory, grammar editing, automatic child requests, observation reuse, integer templates and reflection. CP85 standalone sequence mutation, symbolic proofs and comparison remain available outside its scope. Never replace those capabilities silently with this narrower benchmark. Run python3 CP89/verify.py for record checks and python3 -m unittest test_psolver for the integration tests.
