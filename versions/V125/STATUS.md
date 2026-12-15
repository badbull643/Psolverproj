# V125 · Proof optimization and information selection

15 December 2026. Standalone development checkpoint based on V124. Prior
status: runs/v125_development/V124_STATUS.md. The engine now uses ordinary
finite-domain optimization on its own verified symbolic derivations.

## Implemented

- Opt-in `Grammar(information=True,incremental=True,optimize_proofs=True)`
  and `PSOLVE_PROOF_OPTIMIZATION=1` for the ordinary reducer. Default mode
  unchanged. No new primitive inference or promoted lemma/rewrite.
- `psolve/proofopt.py` reads a portable root-context primitive archive,
  independently replays its steps, and represents verified inference
  instances as exact-proposition hyperedges. Backward dependency closure
  discards unrelated inference instances. Alternative proofs of the same
  exact proposition may replace the corresponding inputs to a verified
  inference. The output is a new independently replayable proof.
- Hash-consed candidate DAGs retain labeled assumption roots and actual
  proof-parent identities. A candidate rejects a repeated conclusion along
  its ancestry. Alternatives survive even when one independently costs
  more, since they may share dependencies across several target conclusions.
  Joint costs are the union of proof-node and root-support sets, not a sum of
  individual proof costs. Terminal nondominance uses support inclusion,
  number of primitive steps, and positive integer weighted work.
- Available-root constraints and targets are explicit. Term domain
  `dom_proof_frontier` supports ordinary set-of, minimum and existential
  witness terms. `optimize` returns a certificate bundle with original
  context, primitive steps, exact target results, support indices and costs.
  The verifier replays the bundle, checks the exact union slice and its
  costs, and rejects extraneous steps. `programs` slices single-goal proofs;
  `project_context` independently verifies individual proofs with only
  their used root premises, retaining the original declared sorts.
- Scoped optimization retains selected proofs and up to eight additional
  offered same-conclusion candidates. Duplicated logical conclusions may
  admit new proof registers without adding duplicate visible propositions.
  Speculative unrelated conclusions remain invisible. Earlier recorded
  inference instances can be recombined with later cheaper premise proofs.
  Opt-in path search uses an exact ordered operational state key including
  visible references, type/graph state, pending requests and primitive
  history, NOT a visible-fact, semantic or scalar cost quotient.
- `Y._program` compares a reached historical proof to the minimum-step
  recorded witness and falls back to the historical proof if a truncated
  optimization produces a longer representative. `collect` and
  `optimize_goal` can separately collect verified primitive instances from
  bounded reached target-bearing paths under the same root context, then
  recombine them. Collection bounds and archive optimization bounds have
  distinct completeness meanings. A recombined proof need not correspond
  to one shorter legal outer-action path.
- Default abstract work weights: conjunct/unname 1, instantiate_one/rewrite
  2, equation 3, algebra/algebra_typed 4. Weights are positive integers,
  not measured runtimes. Root support counts labeled assumptions, not
  semantic information or globally necessary premises. Default optimizer
  limits: 24 rounds, 64 choices per fact, 20,000 candidate checks, 4,096
  generated/total node IDs including roots, 4,096 joint checks, 8 targets.
  Report any exhausted bound; an untruncated result is minimum only over
  the represented acyclic archive derivations.

## Verified controls

- Frozen pre-implementation V125 fixture hash in optimization_freeze.txt.
  One target has a one-step algebra proof with 2 root premises and work 4,
  and a two-step unname proof with 1 root premise and work 2. Different
  optimization objectives select different valid proofs. Restricted roots
  and projected contexts are checked.
- Two targets each have a minimum independent 3-step proof. A shared
  intermediate gives a joint 5-step proof instead of 6 independent steps;
  each separate slice of the joint solution takes 4 steps. Only root [2]
  is consumed by the joint witness. This is not greedy local minimization.
- Late alternate proof of an already-known premise reduces an established
  goal proof from 3 to 2 steps without making a new conclusion visible.
  Exact proof histories remain distinct; cyclic ancestry is rejected.
- Unsupported available roots yield no proof in the archive, NOT a
  logical refutation. Replay rejects tampered bundles.
- 129 tests passed (119 inherited, 10 new). Replayed exported evidence:
  3 archives, 16 ordinary minima, 12 joint certificates, 12 minimum
  witnesses, 29 primitive program occurrences, 9 projected proofs,
  3 snapshots, 18 positive synthesis queries, 8 bounded negative queries,
  and 6 bound certificates. V124 scoped evidence separately replays.
- All 12 frozen V124 cases preserve 8 proofs and 4 bounded
  nonconstructions, kernel lengths and generated state counts. Ordinary
  integer set-reducer positive and negative controls both execute with
  optimization enabled. Opt-in ProcedureSession dev schedule allocates
  80% (instead of 50%) of the same nominal 0.25 s search allowance to
  learned search, leaving 20% for primitive fallback. Verification and
  post-search optimization can add wall-clock overhead.
- Numerical small regression (60 nominal two-second requests): V124
  49 done / 9 timeout / 2 error, V125 48 / 10 / 2. All 48 jointly
  completed answers agree. C11 cap4 changes from completed 4 to timed
  out with partial 4; O07 cap4 remains timed out with changed partial
  value. No throughput improvement claim. Raw development snapshots
  are v125_small.json and v125_final_small.json; scheduled final
  v125_final_scheduled_small.json is the comparison in regression_summary.json.

## Reproduce

From the extracted V125 directory:

```sh
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=.:tests python tests/proofopt_experiment.py
PYTHONPATH=. python tests/replay_proofopt_experiment.py runs/v125_development/proofopt_experiment.json
PYTHONPATH=. python tests/replay_scoped_experiment.py runs/v125_development/scoped_experiment.json
sha256sum -c runs/v125_development/evaluation_freeze.txt
sha256sum -c runs/v125_development/optimization_freeze.txt
sha256sum -c runs/v125_development/FROZEN_SHA256.txt
```

The fixed suites are exposed development controls, not unseen evaluations.
The inherited exact arithmetic and binder restrictions remain. The next
milestone should turn optimized proof fragments into portable parameterized
reasoning procedures with checked applicability, composition, and
optimization of the procedure structure, separately from proof-instance
cost. Preserve the kernel boundary and test transfer to new contexts.
