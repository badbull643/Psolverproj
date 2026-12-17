# CP39 disclosed exploratory campaign

This directory is a developer-visible test, **not** the formal independent
campaign. CP38 strict source was pinned unchanged. Three cold claims and
seven curriculum originals (3 train, 1 paired validation, 3 paired
transfer), plus one endogenous practice task, were run to completion.
The pre-execution commitment was announced before launch:

    30db931c5a711caca1d4dc8253bb862f895f6ec61ec8add1ab2eb2ce7b93c7a5

The stage contained only the strict package, its literal input and
configuration. Reference labels were not passed to the workers. A fresh
verifier process replayed the original proofs and checked the event
chains, source identity, resource ledgers and curriculum catalogue
lineage. The formal OS probe was blocked (NETLINK_ROUTE operation not
permitted); no formal worker launch or independent custody occurred.
The exploratory runner deliberately used the separately declared
non-isolated condition and disabled the outer portfolio experiments.
No engine code or problem set was tuned in response to outcomes.

- commitment.json: exact pre-execution bindings.
- plan.json, references.json, configurations.json: now disclosed inputs
  and reference labels; never use these as independently held-out cases.
- results.json, SUMMARY.json: all outcomes including failures, metered
  costs and actual composition worklet wait/wake/consumption traces.
- PROOF_ARCHIVE.json: original B proof certificates, learned constructor
  provenance, and selected original event receipts with indices/hashes.
- ARTIFACT_HASHES.json: byte commitments for the original raw case outputs;
  the large raw logs are retained separately in the execution workspace
  rather than copied to GitHub. The compact archive is not a full log.
- COMPACT_VERIFICATION.json: fresh replay of compact proof/curriculum
  origin records; does not claim to reconstruct unshipped raw logs.
- FORMAL_PREFLIGHT.json: separate formal staging/probe plumbing control.
- prepare.py, run.py, replay.py, summarize.py: exact external preparation,
  run and replay tools; prepare.py creates a new commitment (salted).
  The referenced full run must use a fresh workspace. No candidate code
  is imported from this directory by the worker.

To independently replay the compact certificates from this checkout:

    python3 cp39-exploratory/verify_compact.py

See v212_self_application/docs/CP39_RESULTS.md for findings, and
v212_self_application/docs/CP39_DISCOVERY_PROTOCOL.md for the separate
formal protocol on a namespace-capable Linux guest.
