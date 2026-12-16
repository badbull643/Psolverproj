# CP35 — Frozen discovery candidate and external test preparation

Base: CP34 5e3a9d50647023183d38e70734297ea2565565a6.
All 60 strict-source files are byte-identical to the published CP34 and
the static source audit reproduces exactly. The immutable starting
mathematical library remains empty. No new solver code, no mathematical
helpers, no changes to elementary operations, proof admission, host
registry, or search, and no efficiency tuning.

The published freeze in protocol/CP35_CANDIDATE.json predeclares the
exact engine identity, enabled structural capabilities, budgets, condition
counts and replay budget. CP35_DISCOVERY_PROTOCOL.md specifies problem
selection, cold and paired validation/fresh transfer conditions,
independent sealed scoring, acquisition acceptance criteria and the
explicit limits of one-sided literal claim certification.

New external tooling:
- Campaign controller precommits exact source, config, private literal
  input files, tooling digest, independently reviewed runtime digest and a
  salted reference commitment. It checks exact claim identity overlap,
  strict literal format and partition sizes and does not mount any reference
  data or even the reference commitment into the worker.
- A custody launcher supports both cold and curriculum worker modes,
  always performs actual isolation probes and stops after an isolation or
  custody blocker, retaining other failures and all not-run dispositions.
- Runtime builder produces a reviewable trusted system Python image on
  Debian-style hosts; it does not independently attest its contents.
- External replay process verifies identities, empty-start records,
  nonnegative ledgers, log chain and checkpoint binding, replays actual
  cold proofs and reconstructs complete curriculum lineage and report
  bindings using the frozen kernel. It streams the event log, preserves
  bounded/unreplayed outcomes and cites reviewable event indices.
- External scorer unseals original committed truth labels only after an
  independently recorded audit hash. It keeps one-sided noncertification
  distinct from correct certificates. It cannot automatically establish
  autonomous mathematical method discovery.

Evidence: 273 tests in 34 suites (six new CP35 controls; after final
external tooling changes the six CP35 controls and impacted CP29 suite
were rechecked). The previous 31 strict worker controls passed on the
identical CP34 source; additionally, the exact frozen configuration ran
a disclosed 13-branch recursive/grammar curriculum, with 11 certified
claims independently replayed and two bounded branches retained. It
published 16 acquired program entries, one grammar and one recursive
definition; candidate transfer reported inherited program hits, but
recursive adoption was zero, and validation selected cold at lower cost
and equal coverage. This is prior exposed engineering, not unseen
mathematical discovery. Actual proof use/novelty needs separate review.

The actual CP35 diagnostic minimal image and tightened namespace probe
were attempted. Host error: `bwrap: loopback: Failed to create
NETLINK_ROUTE socket: Operation not permitted`. No isolated candidate
mission executed. The diagnostic image digest is not an independently
approved production image. No independent custodian, unseen literal
problems, sealed reference file, or primary campaign is present here.
There is no launch fallback; the next action is independent host/custody,
not another structural optimization checkpoint.

See CP35_DISCOVERY_PROTOCOL.md, CP35_NEXT.md, protocol/CP35_CANDIDATE.json,
engineering/TRANCHE35_CUSTODY_CONTROL.json, and
engineering/TRANCHE35_EXPOSED_CURRICULUM.json.
