# CP35 — discovery candidate freeze and independent test gate

Start from published CP34; read TRANCHE34_SCOPE.md, CP34_ARCHIVE_AUDIT.md,
CP34_FEATURE_PROGRESS.tsv, CP23_REMAINING_PLAN.md and SELF_APPLICATION_BOUNDARY.md.

1. Select and commit candidate source, config, fixed budget, runtime image
   digest and experiment protocol prospectively. Review the 60 strict
   files and transitive imports, operation/host registries, empty
   starting libraries and input isolation. Candidate configuration should
   consider enabling structural_handoffs; preserve CP33-compatible
   control and explicit whole-path strategy trial width. Do not tune
   after seeing held-out results. Any further engineering must be
   motivated by a concrete readiness defect, not efficiency alone.
2. Commission an independently controlled namespace-capable Linux host
   and minimal reviewed runtime image. Current environment's CP33 bwrap
   probe failed network namespace creation. Do not launch unsandboxed.
   Use the candidate_readiness.py commands in CP30_NEXT.md; independent
   custodian holds immutable source/image/input/config/expected output,
   sealed expected answers never exposed to strict worker. Verify actual
   OS denial probes, no live answer feedback, exact accounting, fresh
   replay and output integrity before primary launch.
3. Have the custodian select unseen literal tasks and independent scoring
   commitments. Run independent cold discovery, then acquisition and
   fresh held-out transfer, and a separate internally self-improving
   curriculum condition if appropriate. Retain all bounded, wrong,
   interrupted and error results. Predeclare what counts as genuine
   acquisition (actual reusable generated algorithm/definition with
   verified solution and new-instance invocation), not merely existing
   local proof rules or structural projection.
4. Formal testing is gated on #1–3; exploratory exposed engineering
   controls are not this test. If host/custodian unavailable, report
   exact blocker and the required independent resources. Do not add
   mathematical library knowledge or general finite-domain evaluators.

Reproduce:
  PYTHONPATH=strict_source:engineering python -m unittest discover -s engineering -p 'tranche*_controls.py'
  python audit/static_audit.py
  PYTHONPATH=strict_source:engineering python engineering/population_control_tranche34.py
  PYTHONPATH=strict_source:engineering python engineering/worker_control_tranche34.py /path/to/exact/CP33/strict_source
