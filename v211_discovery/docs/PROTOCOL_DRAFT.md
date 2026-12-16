# V211 strict discovery: development freeze and prospective primary plan

## Phase A — source and boundary
Use separate local branch based on cd1c5e242b67d6b5f30b782dc071072afae233f9.
Historical source as in audit/recovered_source.json and audit/design_origins.json.
Audit physical inventory, imports, callable source, and exact primitive and
proof-rule tables statically before running any code. Freeze this D0 source
and engineering protocol locally. Treat changes after development probes as
new development freezes, never as primary outcomes.

## Phase B — development-only engineering probes
No solver outcome is discovery evidence. Test exact literal primitive,
denial of nonapproved primitives (including pow/mod/card and whole-domain
fold), forged/tampered/missing/foreign proof premise rejection, task and
parameter binding, startup empty derived catalogue, literal input grammar,
checkpoint-pause/resume versus uninterrupted deterministic certificate and
paid-work trace, cap/abstention behavior, and custody/isolation.
No old acquired definitions or references loaded by worker. Development
fixtures are exposed and cannot be primary problems. If isolation fails,
do not run primary. Prefer an OS-isolated worker with network prohibited,
read-only frozen source/input, a dedicated writable output directory and
resource limits; a mere working directory is not strong isolation.

## Phase C — primary protocol (not frozen, no tasks selected yet)
Only after D0 checks and any new frozen revision:
1. Daniel/independent curator chooses a small new set not read by the
   implementation assistant before freeze. Literal statement translation
   separately recorded with translator identity, original problem hash,
   encoding hash, and no derived conditions, bounds, hints, answers or
   mathematical methods. Outside-format counted and retained.
2. Independent reference answers and scoring (including rejection of mere
   expression execution) sealed separately. No worker access or feedback.
3. Freeze exact source, allowlist, empty startup library, grammar/caps,
   scheduling, resource limits, standalone script, proof verifier, reference
   scorer, and resume policy before opening new tasks. Input hashes then
   frozen before any primary work. The same policy and cumulative budgets
   apply to every selected case; no post-outcome tuning.
4. Cold per-case empty library; initial target is existence of autonomous
   Level 1 proof. Distinguish constructed proof, mere expression computation,
   and unsupported or unresolved. If no valid primary successes, report
   negative rather than supply a mathematical helper.
5. Verify full elementary proof graph in a fresh process using the exact
   frozen verifier and independently check original statement and answer.
   No human/LLM intervention, no teacher. Retain all attempts and errors.
6. Level 2/3 (autonomous named recursive programs and transfer) and library
   restoration separately after the Level 1 gate. No G2 claim.

## Resumption
The D0 worker records its source, configuration and normalized input digests,
deterministic queue and seen set, candidate syntax pool, empty library,
proof decisions, work counters, elapsed cumulative wall time, log position
and hash chain. It writes atomic checkpoint files at safe expansion boundaries
and append-only evidence logs. No randomness is used (seed null).
A planned pause uses --slice-expansions; resume the same frozen config and
input with --resume. Never reset paid work or elapsed time. A cap or exception
inside an expansion is terminal; an uncommitted log tail after a crash makes
the checkpoint nonresumable. Preserve it and mark interrupted, do not truncate
or quietly restart. Recheck exact hash custody before resuming. Final primary
durability and a separate independent scorer still need approval and freeze.

## Proposed D0 diagnostic budgets
See dev/config.json. These are exposed generic engineering parameters only,
not tuned primary bounds. Syntax size/depth caps and work units are crude,
not measures of mathematical complexity. Checker replay work reported separately.
