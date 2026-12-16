# Beyond V190 — a genuinely general program-space engine

V190 abandons mandatory complete-method sequencing. Resumable typed
obligations, exact structural identity, local replay before reuse,
competing representations and one global resource ledger are working.
But its rule registry and proposer functions are authored by us; the
solver searches compositions of supplied semantic laws rather than
inventing mathematical theories. Internal kernels still have proposal
policies (local factor materialization, active-set enumeration, DP order).
The rule frontier is not yet an open inference grammar.

The next major project should be to internalize these constructors as
**data-level programs**, not add another handful of top-level routes.
Represent an inference schema by typed premises, a representation
transformation, open obligations and a proof checker. Generate legal
instantiations by unification over exact denotation contracts. Allow
parameterized discovered fragments to contain open holes and nested
rules rather than memorizing answers or complete schedules.
Look for induction, recurrence discovery and algebraic certificates
through rule composition; require every inferred invariant or law to
have a checkable derivation.

Further architecture work:
- Replace implementation-specific arena identity with canonical
  denotation/proof transport, including variable renaming and
  equivalence certificates; today's full-arena keys are conservative.
- Make internal kernel alternatives continuations too. A queue can
  rank separate elimination orders, local materializations, symbolic
  chart choices and recursive proof skeletons with evidence-based cost.
- Persist independently validated parameterized fragments across
  unrelated tasks with genuine holdout checks. V190 only reuses
  checked fragments within a single solve; no new cross-task learning.
- Evaluate budget scaling and truly independently sourced problems.
  Test different proof domains, language constructs and failure modes.
- Replace the coarse instrumentation and process-global legacy meter
  redirection with explicit ledger plumbing and a small isolated
  trusted checker. Do not confuse passing shared-kernel replay with
  formal independent verification.

Priority is general reasoning construction, not benchmark saturation.
