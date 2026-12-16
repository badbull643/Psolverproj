# V211 research handover — establish autonomous mathematical discovery first

**Date:** 16 December 2026  
**Status:** Documentation and planning only; no V211 engine has been implemented, frozen or tested. This is not a results report.

## Mandatory reading order

If this is a new chat: **stop here until you have first reviewed the Git repository and archived research through V210**, as specified in NEXT_CHAT_V211.md. Then return to this handover. Read the real source, evidence and official project charter before choosing an architecture. Do not invent machinery that already exists. Explicitly report the limits of the archive coverage; do not claim to have read every historical blob if you have not.

Repository: https://github.com/badbull643/Psolverproj  
Exact V210 baseline: https://github.com/badbull643/Psolverproj/tree/psolver-v210-foundation-audit  
V210 commit: be0903616b15c63fd98b7eb14e8d4a3ee8cdce6f

## 1. Daniel's newly agreed guiding principle

The first objective, **before optimisation, broad benchmarks or restoration of the previous mathematical knowledge library**, is to establish that PSolver can find a correct mathematical solution independently, using only essential elementary foundations and generic discovery machinery.

Daniel's position in the last conversation:

- Even two independently solved test problems would be meaningful. Initially the number of successes, discovery speed and computational efficiency are secondary.
- The engine must be able to discover a solution on its own, even if discovery takes a very long time. This does not imply an unlimited or guaranteed computation; running resources and any interruptions must be recorded.
- Do not supply mathematical operations or algorithms that it could construct from elementary operations. **Even general finite-domain evaluation is prohibited as a supplied algorithm in the strict discovery arm.**
- Once evidence of autonomous discovery has been established, the already developed/solved features and mathematical knowledge from previous versions can be restored as reusable, inspectable library objects to accelerate cumulative development.
- Do not recreate foundational things already present in the archive; recover their implementations and audit them. A historically existing higher-level algorithm is not automatically foundational.

The project charter is still the governing project history. V211 is a G1-first solver research existence test toward the larger G1/G2 goals, not a claim to have demonstrated G2 amplification. Do not treat this prioritisation as a rewrite of the historical charter.

## 2. Evidence from previous versions — what has and has not been established

| Research checkpoint | Result on the 416 previously used cases | Interpretation |
|---|---:|---|
| V208 exact full baseline | 248 certified | Depends on supplied specialist mathematics in the worker/checker; baseline only |
| V209 strict-zero primitive audit | 0 certified | The inherited fixed catalogue cannot run with all mathematics removed |
| V210 scalar-only foundation | 0 certified | Elementary scalar operations work on separate probes; old catalogue does not solve those 416 cases with the reduced interface |
| V210 literal foundation | 53 certified | General native finite-domain interpreter and inherited routing; not new discovery |

V210 completed all 1,248 cold runs, all certified results freshly replayed, with no wrong or integrity/process errors. Exact V208 reproduced 248. All 53 literal successes overlap with baseline successes; 271 literal cases reached the paid-work cap and 92 lacked an executable checked capability. The archived cases are exposed controls and are not new held-out evidence.

Read V210's FOUNDATION.md, HARDCODED.md, RESULTS.md, PROTOCOL.md, audit sources and history/source_census.json (verified archive) and supplemental archive review; the old HANDOVER.md mentioned a wider literal-semantics control, which **must not be supplied to the strict V211 discovery worker**. Any optional old baseline must be entirely separate and cannot be counted as autonomous discovery.

## 3. Strict boundary — foundational semantics are allowed, mathematical help is not

Daniel rejected a literal zero-operations engine because the engine must have foundations to work from. The distinction is not "general versus specialised" alone; even a general operation is forbidden as an opaque supplied algorithm if it is derivable from approved elementary operations.

### Candidate allowed foundations (audit and freeze before testing)

- Basic immutable mathematical objects (B representation), syntax, constructors/deconstructors, structural identity/equality and elementary explicit object access.
- Elementary exact arithmetic and truth/comparison operations, at the level of an individual explicitly requested elementary step. Declare the exact instruction set; justify each item and do not silently add derivative mathematical primitives. If there is doubt over whether a verb is elementary, ask Daniel before admitting it.
- Elementary logical inference rules, lexical variable binding, capture-safe substitution, explicit proof composition, typing, references, and structural verification of local proof steps.
- Generic capability/program representation, construction, naming, memory and dependency execution. Generic syntax/program/derivation candidate generation and scheduling may enable discovery, not encode mathematical methods or target-specific heuristics. Recursion/control infrastructure must not contain a ready-made mathematical traversal or fold.
- Instrumentation, resource metering, isolation, generic failure recording, and checkpoint machinery.

This is a candidate permission boundary, not a complete list of automatically approved implementation functions. Recover and inspect source, produce an exact allowlist, and explain the difference between foundational data/logic and an algorithm.

### Explicitly prohibited in the strict discovery arm

- The V210 literal finite-domain semantics: direct carrier enumeration, semantic-prepare/semantic-complete, row enumeration and count/total/min/max/exists/forall/set/image folds, or equivalent routines hidden under other names.
- A general expression/constraint evaluator that silently solves a whole mathematical task. A checker may verify a single declared elementary operation, but cannot answer the original mathematical obligation by computing it with an opaque routine.
- Supplied specialist mathematic solvers, domain-specific search, optimisation, symmetry, factorisation, polynomial simplification, algebraic normalisation, CRT, dynamic programming, combinatorial counting or native math construction/answer helpers.
- Prewritten mathematical procedures, templates, shortcuts, lookup tables, hand-picked features, hints, examples containing the desired solution, problem-specific grammars, or any human-directed route to the solution.
- A preloaded derived-knowledge catalogue, including the 25 V208/V210 acquired definitions. **Start with zero derived operations.** Historical knowledge remains accessible for development review only and unavailable to the strict worker.
- Any indirect equivalent through native libraries, checker leaves, imported helper code, host callbacks, a fallback, a hidden teacher, reference values, answer-bearing metadata, prior solution traces, old test caches or evaluator feedback.
- Selecting/tuning parameters, programming a helpful procedure, changing encodings, or modifying the frozen engine after seeing primary test problems or results.

A generic search over candidate *programs or proof steps* is discovery infrastructure; a supplied algorithm that searches or evaluates the mathematical problem itself is not authorised merely because it works in multiple domains. A discovered algorithm may later implement a traversal or finite evaluation from allowed steps; then it must have a complete recorded derivation and transparent dependencies.

## 4. Reuse the archive, but inspect every transitive dependency

V210's archive survey recorded 187 modules in the cumulative V205 source archive, later lean sources and targeted older samples. This was not an exhaustive checkout of every historical commit. Use the archive indices and trace additional sources as needed. Starting candidates (not automatically allowed source imports):

- V26/V67/V77/V90 elementary operation grammar and witness-to-obligation ideas, including combine, separate, transform, compare, collect, abstract, repeat, reify and name. The old grammar was not established to be minimal. Abstract/derived methods should emerge through transparent construction, not be silently supplied.
- V105 terms, variable binding/substitution, V116 foundational reasoning, V151/V152 structural identity.
- V192 base B objects and portable definitions.
- V204/V205 generic B rule dispatch, matching, substitution and dependency execution.
- Generic acquisition, candidate construction, generalisation and proof-trace scaffolding in V205–V208 (inspect actual code; many sources mix this with specialist mathematics).
- V209 strict worker as a reference for excluding specialist proof operations and host routes; V210 scalar slice as an elementary arithmetic reference, not a declaration that all of its code is acceptable unchanged.

Do not copy the full previous solver package wholesale into the strict worker. Preserve original source hashes, file/function provenance and adaptations. Audit imports, runtime registration, transitive dependencies, constants, initial memory/library, checker, external process and file access. Include a complete HARDCODED.md, ALLOWLIST, EXCLUSIONS and exact worker inventory; show absence of preloaded derived knowledge in the serialized startup state.

## 5. What counts as evidence of discovery

Keep these three levels separate:

1. **Solution:** starts from permitted foundations alone, generates its own derivation, solves a mathematical problem and supplies a valid certificate. Even one or two genuine successes are meaningful evidence of existence, not proof of generality.
2. **Procedure construction:** names/stores an independently constructed, inspectable mathematical procedure with the complete origin and derivation; its transitive closure is elementary or built from other provably acquired operations.
3. **Transfer:** on an unseen problem, without intervention, independently recognises and reuses a generated procedure, produces a checked solution, and records paid learning and inference costs.

An answer obtained by native whole-domain evaluation does not meet level 1. Mere correctness, fitting examples, executing a supplied expression, or rewrapping a host algorithm is not enough to claim mathematical procedure discovery. Distinguish correct witness/solution from a general theorem or proven reusable method. Novel-to-engine is not necessarily mathematically novel to humanity.

The checker should validate the proof step-by-step from the declared kernel, rejecting unapproved proof kinds, wrong claims, invalid inference, invented dependencies and tampering; an independent scorer checks the final solution against sealed references without sending any signal to the solver. Include negative controls (empty-library provenance, denied helper/forged-proof tests, and certificate tampering, plus dependency audits). Preserve complete evidence, including unresolved/crash/cap outcomes; count only actually verified discoveries.

## 6. Experiment design, freeze and isolation

This handover intentionally does not choose target mathematical methods, solve held-out problems, or prescribe a bespoke candidate generator. The next assistant must first conduct the archive review, audit the essential kernel and generic machinery, and propose the exact boundary/protocol before beginning.

- Use a development-only suite to validate proof rules, candidate mechanics and isolation; label those development probes, not discovery evidence.
- Freeze engine, proof checker, grammar, empty initial library, general search policy, caps, checkpoint policy, random seeds and budgets before opening fresh held-out problems. Record commit and content hashes.
- Choose genuinely fresh problems under an independent selection and translation protocol. Old 416 cases and any archive-read examples are exposed. The charter prefers Qwen-produced literal encodings for its main track; a solver-only literal translation control is acceptable under §2b with explicit human/model-encoding provenance, separate from G2. Do not claim end-to-end autonomy if a translator supplied mathematical help. If no honest literal input can be represented, record outside-format rather than smuggling a solution.
- Keep reference answers, evaluator, old archives, prior problem solutions, internet and scorer inaccessible to strict workers; blinded isolated execution with only frozen inputs and source. No assistant or user writes mathematical intermediate steps, guides search, supplies extra data or sees primary problems before applicable freeze.
- Generic discovery work, failed candidates, name/storage events and inference must be logged and charged. Every result should have reproducible proof and origin. Do not count checker work as discovery; report checker and independent scoring cost separately.
- Primary metric: certified independent successes and provenance, with levels 1–3 separately, not runtime or throughput. Aim for a small honest existence test with practical frozen resource limits. Do not optimise against 416-case score. Record exact costs and uncertainty even for very slow successes.
- No interventions after freeze. If an implementation defect requires changes, log the failed primary attempt and make a separate frozen version/run; never conceal failed evidence. Run from cold/empty derived knowledge at the start, explicitly distinguish later autonomous accumulation from a cold single-case success.
- After the primary run, publish all outcome evidence and explain why each claimed success does/does not meet the appropriate level. Report the NOT IMPLEMENTED list, limitations, design choices, and coverage of archive review.

## 7. Long-running and resumable tests

Daniel does not want the conversation to end mid-experiment and lose work. Before any primary run:

- Provide a standalone reproducible runner; chat messages must not be required for solver decisions. Use frozen version identifiers and manifests. A chat or worker stop may still terminate execution, so do not promise continuous compute.
- Write atomic durable checkpoint bundles periodically with exact frozen code/configuration/input hashes, run ID, pending candidates/work queue, acquired state and provenance, trace position, seed/PRNG state, paid-work counters, resource accounting, and completion status. Test checkpoint/restart equivalence on development probes before primary.
- Keep append-only logs, hash-linked manifests, and raw evidence outside transient worker memory. Preserve completed cases and partial/interrupted cases. Arrange approved durable Git checkpoints/archives where practical; do not publish an unfinished run as a passed result.
- Predeclare deterministic continuation (same code, state, policy and cumulative budgets). Resumption must not let a human choose a new search route or reset spent resources. If exact continuation is not possible, mark the old run interrupted and any rerun as a separate run with the same frozen protocol, not a hidden continuation.
- Plan the run to stop safely at a checkpoint and to resume in a new chat. Record the command, environment, branch/commit and resume instructions in a separate handover so another assistant can continue only after verifying hashes.

## 8. After the existence test, not before

Once a credible autonomous solution is established, progress toward autonomous procedure construction and transfer. Only after evidence of discovery meets the agreed gate should existing mathematical features from old versions be added back to accelerate discovery. Keep restored knowledge separately labelled as archival/supplied (unless its original autonomous provenance was verified); do not mistake restored features for newly acquired ones. Track transitive dependencies and test with and without the restored library. Preserve new independent discovery and avoid regressing into a hand-coded general solver.

The priority is **demonstrate the mechanism first, then build on accumulated knowledge**. One or two honestly established discoveries are more valuable for this objective than hundreds of results produced by externally supplied mathematical algorithms.

## 9. Save-point status

This handover records the user's latest decisions only. No V211 solver code, test selection, acquisition, benchmark, or performance claim exists yet. Keep V208, V209-ZP and V210 as immutable historical research checkpoints. Keep main untouched. Begin V211 implementation on a separate research branch after the required archive review and audit.
