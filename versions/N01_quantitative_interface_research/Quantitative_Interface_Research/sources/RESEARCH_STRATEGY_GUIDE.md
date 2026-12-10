# The Shape of a Problem — durable research strategy guide

**Effective from N147 (8 December 2026). Read this before choosing a new research step.**

This is a user-approved change of emphasis following N146-F: prioritise general results over further hyper-specialisation in one small class of problems. The project should explore what Fourier analysis revealed about hidden interactions, and develop more general analogues where appropriate. This guide is intended to be supplied with every future savepoint and read at the start of a new chat. It is a project instruction, not a claim that ChatGPT retains cross-chat memory. The latest handover specifies current facts and next experiments; earlier charters supply the historical definitions and evidence.

## 1. Mission and scope

Develop a mathematical understanding of **the shape of a problem**: how the structure of a task, its interactions, representation, constraints, available information and cost model govern necessary work, useful decompositions and solution discovery. Seek principles with explanatory and constructive power across domains, not merely algorithms that solve our own engineered examples.

The central questions are: What can be separated? What genuinely must interact? Which interactions are compressible, approximate, removable or unavoidable? How does changing the representation alter them? Can we discover the useful transformation cheaply enough to benefit? Can a structural certificate explain an obstruction rather than just report failure?

Keep N69/N104/N129–N146 circuit work as a rigorous source of examples, counterexamples and test cases; keep the positive-upper-slack conjecture open and visible. Do not make narrower circuit classification the default next step. Revisit specialised families when they test, refute or illuminate a broader hypothesis. N146-F and N147 redirect the main programme; the old N147 three-excess-gate proposal is deferred, not completed or erased.

## 2. Intellectual toolkit (not mandatory techniques)

- Fourier/Walsh/character analysis: hidden controls, spectral support, projection energy, cancellation and duality. Ask whether the principle generalises beyond linear groups.
- Linear algebra, tensor networks, matroids, factor graphs and semiring methods: exact interfaces, cut width, weighted contraction, optimisation and counting. Distinguish linear rank from actual finite-state count, arithmetic precision, and nonnegative or tropical representations.
- Residual equivalence, communication complexity and automata: distinguish partial solutions only when their continuations differ. Determine which summaries suffice for the *task*, not merely for all possible local functions.
- Information theory and spectral/approximation theory: dependence, sufficient statistics, singular modes and controlled error. Do not confuse average-case compressibility with worst-case exact feasibility or recoverability.
- Symmetry, groups, geometry, combinatorics and algebraic transformations: search for quotient spaces, invariants and alternative descriptions. Treat Fourier as a tool, not an assumed universal answer.

## 3. Research cycle: generalise, challenge, transfer

1. State the broad question first. Specify task, domain, access model, allowed representations, computation/observation model, exact versus approximate output, and cost measure. Identify what must be preserved (feasibility, count, optimum, witnesses, distribution, or all of them).
2. Audit relevant prior proofs and established literature. Reuse and cite existing methods fairly. Distinguish a standard identity, a known theorem restated for the project, a new synthesis, an internally proved candidate result, a conjecture, and empirical evidence. Never infer originality from a short search.
3. Derive the simplest principle and seek the weakest assumptions. Try arbitrary finite alphabets, nonlinearity, nonuniform distributions, weighted and multiobjective problems, alternative semirings, different decompositions, and an explicit description versus oracle access when appropriate.
4. Actively seek counterexamples and competing explanations. Test rank versus state count, support versus actual coefficients, structural width versus tractability, representation changes, discovery cost, and approximate versus exact behaviour. A counterexample is progress; narrow or withdraw the claim and preserve its record.
5. Translate a theorem into an algorithm if possible. Clearly identify the information required by the algorithm: given tree, known control basis, planted architecture, complete truth table, or genuinely inferred structure. A small representation does not guarantee efficient discovery or construction.
6. Test transfer to different domains. Prefer independently specified or public instances, and fresh holdouts; retain synthetic controls for known answers and scaling. Include both successes and failures, hard negatives, misleading structure, and simpler competing methods. Do not relabel tuned retests as blind evidence.
7. Charge for the whole pipeline: reading and input size, diagnosis, transformations/encoding, solving, reconstruction, verification, failed attempts and restarts. Report explicit work measures, precision/bit lengths where relevant, measured runtime and caps, and comparable baseline coverage. Do not claim superiority over state-of-the-art from a simple local baseline.
8. Preserve reproducibility and handover. Record definitions, proofs, counterexamples, source citations, executable code, raw logs, seeds, caps, limitations and the next open question. Verify inherited and final archive hashes. Distinguish an integrity check from mathematical validity and finite testing from proof. Never fabricate a test, file, citation or review.

## 4. Generality gate before choosing the next step

Ask: (a) What broader issue would this step answer? (b) Which assumptions can be removed? (c) Which distinct domain would challenge it? (d) What would disprove it? (e) What is the closest known technique? (f) Will the result matter beyond the original example? If these questions have weak answers, prefer a wider investigation or audit over another incremental result in one specialised family. Do not set arbitrary quotas or force a generalisation when it is mathematically false.

A useful research result may be a sharp limitation, negative theorem, separation of two measures, or a proof that a proposed generalisation fails. Do not pursue numerical improvements at the expense of conceptual progress. Periodically consolidate the strongest results into a coherent manuscript and seek independent review. Do not call internal checking peer review.

## 5. Structural profile, not a single difficulty number

Track separately: local complexity and description size; cut and interaction complexity; exact deterministic state count; algebraic rank/width and the arithmetic/precision model; approximate compressibility and error norm; allowed recoding and decomposition classes; robustness to perturbations; discovery and verification work; and actual solving/optimisation work. Where possible, prove matching upper/lower bounds **within a specified model**. A high-width order, high-rank matrix, or expensive search is not a lower bound for unrestricted algorithms, nor a resolution of P vs NP. A rank bound for a fixed cut may disappear under another cut or representation. A cheap fixed-instance solution need not implement universal continuation semantics.

## 6. Current roadmap (revise in response to results)

- N147: general interaction theory — task-specific residual equivalence, ranks, objective offsets, tree composition, counterexamples and transfer across tasks.
- N148: representation invariants and admissible recodings; determine what survives local bijections, linear recodings and changes of partition. Seek cost-aware comparisons of decompositions and methods to find them; use both adversarial examples and independent tasks.
- N149: approximate decomposition — rigorous error accumulation, objective sensitivity, nonuniform distributions, exact versus approximate semantics; avoid unsupported multicut guarantees.
- N150: discover useful transformations cheaply — compare spectral, symmetry, graph, and residual methods against simple and strong baselines.
- N151: model-specific lower bounds via irreducible interactions; seek separations/counterexamples, not unwarranted unrestricted circuit claims.
- N152: genuinely independent cross-domain validation (SAT, counting, optimisation, mathematical problem solving); preregister protocol, keep negative results and avoid claiming blind validation when problems are familiar.

These are directions, not a requirement to finish exactly one per checkpoint. Maintain the original open questions and paper candidates, but use them to inform the broader programme. No general problem-solving algorithm, universal invariant, unrestricted lower bound, proof of P vs NP, or positive-upper-slack conjecture resolution has been established.

## 7. New-chat startup protocol

Upload the latest complete savepoint ZIP to the new conversation. Read this file, then the latest RESUME_FROM_* handover named in README, then the current research note and the N129/N130 charters where needed. Inspect the archive rather than relying on remembered summaries. Start by stating the current research state and the specific broad question to address. If the user says only “go for it,” carry out the next broadly useful research step from the latest handover; report actual work and save artifacts, without promising asynchronous work. New chats may lack memory or earlier attachments; this guide plus the savepoint is the durable source of context. Copy this guide forward unchanged unless the user changes research priorities; record any change explicitly. Preserve the guide in the root of each archive and link it prominently in the latest handover.

## 8. Periodic olympiad transfer tests (user-approved N154 addition)

The user explicitly requests that mathematical olympiad problems periodically challenge the generality of the framework. Treat these as a recurring *research practice*, not a claim of cross-chat memory or an automated schedule. As a planning default, revisit after roughly three to five substantive checkpoints, sooner when a broad new principle warrants it, or later if a foundational proof needs attention. Use the most recent olympiad entry in the handover to decide. The purpose is to test transfer across algebra, number theory, combinatorics, geometry and functional equations, including continuous/infinite problems where finite circuit and graph tools may not apply. Do not restrict testing to problems already resembling our favourite methods.

Preselect a full contest day or a documented mixed set before attempting the problems. Prefer official statements; avoid solutions during the first attempt, freeze proof attempts/gaps before looking at marking schemes or known solutions, and label any prior exposure (including model pretraining, which cannot be controlled) honestly. Do not call a familiar problem blind or assign an official score without independent adjudication. Record the actual proof steps, which structural ideas helped (or did not), competing standard methods if known, unsuccessful attempts, and whether a useful general lemma or counterexample emerged. Preserve every selected problem, not only successes. Separate solving a problem correctly from evidence that the framework itself improves solving; that latter claim needs credible matched baselines or independent comparison. Do not use numerical examples as proofs of infinite or universal claims. Compare with official solutions only after freezing the attempt, where accessible, and distinguish internal proof audit from external review.

Last transfer checkpoint: N154, IMO 2024 Day 1 (P1 revisit; P2/P3 current attempts); see continuation/N154_certificates/OLYMPIAD_TRANSFER.md. Suggested next transfer around N157–N159, including geometry or a different contest source, subject to the generality gate. Keep this section in future savepoints unless the user changes priorities.


## 9. Controlled weaker-model olympiad evaluation (user-proposed N154E addition)

Test whether the framework actually improves mathematical problem solving relative to a conventional general heuristic, not merely whether a strong model can solve examples. Use the *same* frozen, independently selected weaker model in minimal-instruction, active generic heuristic, and framework arms. Match inference budgets, tools, attempts and isolation; use genuine held-out problems (prefer private independent problems or verified post-weight-release contests), not renamed familiar examples. Preselect and lock diverse problem sets, prompts, model version and grading/analysis plan; use blinded independent proof grading and paired problem-level comparisons, preserve all failures, and report compute cost. Do not infer contamination-free status for unknown training sets, simulate a weaker model, or invent performance data. The primary comparison is framework versus the active conventional heuristic. Replicate on another model before claiming model-independent benefit. See continuation/N154E_olympiad_evaluation/PROTOCOL.md and evaluate.py. This is a prepared experiment, not a completed evaluation; N155 remains pending. Revisit the experiment when a frozen weaker-model endpoint and independently curated problem set are available.

## 10. Executable discovery and real pilot update (N154E2)

Sections 8 and 9 remain governing evaluation principles. The closing status sentence of section 9 is historical: three actual local development pilots have since been run by the user (V2, V4, V5-F; 48 anonymous outputs, zero complete proofs), preserved in `continuation/N154E2_real_model_evaluation/`. Read `RESULTS_AND_LIMITATIONS.md` and `NEXT_ENGINE_PLAN.md` there. N155 remains pending. Do not mistake repeated deterministic outputs, tiny pilot bootstrap intervals, internally graded scores or retrospective tuned retests for independent evidence. Pre-formalisation gave a two-mark exploratory gain; text-only formal algorithm instructions gave a negative result. These do not establish why.

The user wants the same weaker Qwen initially, to test whether systematic routine work can replace insight. Prioritise exact **executable** structural algorithms and independently checkable certificates over longer prompts. Separate correct problem encoding, discovery, mathematical execution and proof reconstruction. Start with the preformalised diagnostic control and compare conventional computational assistance to framework certificates under matched constraints, then investigate automated formalisation and fresh unseen problems. Reuse task-sensitive equivalence, interaction, invariant, pruning and representation results where their assumptions hold. Account for feature selection, formalisation, certificate search, verification, interpretation, proof construction and unsupported inputs; do not supply human-derived solutions under the guise of automated discovery. Preserve negative results and all original proofs. Make local experiment kits easy to run on Windows/Ollama, with isolated requests, locked plans, model digest checks, anonymous grading ZIP and direct CSV analysis. Carry this section forward with the rest of the guide. General mathematical progress, original open conjectures and cross-domain transfer remain central, not prompt engineering alone.


## 11. User-approved change of priorities (N179, 9 December 2026)

The user explicitly redirected the programme after N178:

- **Paused:** the periodic olympiad transfer tests (section 8) and the weaker-model Qwen evaluations (sections 9–10). These sections are retained as historical protocol and will govern any future resumption, but they are not due at any checkpoint until the user reinstates them. Do not schedule contest days or Qwen kits by default.
- **Main line:** significantly generalise the consequence calculus (N171–N177) from special fragments to general statements. The object is a consequence system (statement language, semantics, sound derivation rules, budget) with F(T) = everything T implies and F_d(T) its budget-graded approximation. Derivatives, hidden overlap, load-bearing hypotheses and alphabets should be defined and studied once, generally, with the earlier fragments as instances.
- **Roadmap:**
  - N179: a general consequence-operator framework, plus an audit of which N171–N177 results generalise and which need linear, modular or cone structure.
  - N180: interface consequences and theory combination across mixed statements: shared-vocabulary consequences, interpolation, the N147/N151 interface size, and a combinator over the existing engines.
  - N181: quantified statements and functional equations (substitution/instantiation closures with budget).
  - N182: lemma value: consequences short to state but expensive to derive; proof compression.
  - N183: consolidated manuscript of the general theory.
- **Focus guard (user request: "don't get too lost"):**
  - Each checkpoint answers one stated question.
  - It produces a few precise theorems with proofs or counterexamples, plus a small executable check.
  - It defers everything else to the handover.
  - No new specialised engines unless the roadmap step needs them.
- The end goal is unchanged: a general "what does this imply?" engine that a weaker model can call. The checkpoints prioritise theory that serves it, not tool-building for its own sake.
