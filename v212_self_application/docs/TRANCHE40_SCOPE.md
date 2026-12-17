# CP40 — Explicit typed requests and checked continuations
Base CP39 adc62e31e55bb1aeab78e78d0e2341dbf9a99526; CP39 strict source is CP38.
Two opt-in switches, tested together with CP39's broad structural configuration:
- direct_typed_requests: explicit task/service and task/build descriptions
  execute via the existing TaskRuntime without a redundant projection search.
  Normal owned dependencies, checked service receipts, scope, register binding
  and paid metering still apply. Ordinary proof handoffs remain active.
- checked_continuations: checked dependency wakes can receive an ordered return
  grant. Every fourth ordinary dispatch opportunity when grants are pending is
  reserved for the oldest live grant; normal dispatch can consume it earlier.
  Other slots use existing paid ranks. Failed wakes and cancelled work are
  excluded. Restored grants require live tickets and checked task memo receipts.
  This is not a guarantee for arbitrary unscheduled producers or cryptographic
  authentication of historical wake order. Grants confer no proof authority.
  Legacy inactive snapshots retain seven fields.
- Self-optimization policy/portfolio consumers understand the optional snapshot
  extension and verify the reserved dispatch. Due returns defer experiments.
  No new proof rules, elementary operations, mathematical helper or library.

## Acceptance
Four new focused controls cover checked return vs cheap work, failed/cancelled
return exclusion, nested generic builds/services over eight B kinds with exact
resume and no service-as-proof promotion, and ordinary proof handoff retained.
282 applicable historical and new regression tests passed (CP35 frozen-source
controls excluded; pinned freeze unchanged). Two development exploratory runs
exposed old snapshot arity and trial-dispatch assumptions; interrupted runs
are not final evidence. Final matched rerun used the corrected source.

Identical exposed CP39 curriculum, starts, caps and flags plus two switches,
portfolio/economic experiments disabled: all 12 branches completed; 5 verified
certificates, zero wrong; 3 frozen training constructions; 19 composition
offers vs 1, 1 checked use vs zero. Candidate validation 233372 paid vs
1619093 CP39 and 559297 CP40 fresh cold. The successful acquired structural
composition was checked through ordinary proof obligations. Both true transfer
claims and false control remained bounded in both versions. Total matched paid
15639991 vs 17465776; no factorial ablation of the two switches.
Fresh-process replay verified full event chain, terminal snapshot, proofs and
empty startup. See cp40-exposed/SUMMARY.json and PROOF_ARCHIVE.json. Compact
archive is not the raw chain. Exposed engineering only, not formal independent
discovery; CP39 formal freeze/protocol remains unchanged.
