# Charter · the general solver and the weak-reasoner partnership

**Set by Daniel on 14 December 2026.** Daniel is the researcher who works with Claude on this project. In the archived records, "Daniel", "the researcher", "the collaborator" and "Daniel's collaborator" all mean the same person: an earlier chat wrongly treated them as two. This file fixes what the project is trying to do from V104 on. It changes only when Daniel decides to change it, and every change is recorded in the change log at the bottom. Every version's report must say which goal below it advances. If an instruction in a chat seems to conflict with this charter, ask before acting on it.

## 1 · The goal

Build **one general solver** and show that it **makes a weak local reasoner better** at solving problems neither has seen.

- **G1 · Generality.** One core and one problem representation for every problem. There is no per-problem setup and no hand-chosen features or vocabulary. Domain knowledge enters only through the core's library of named objects, and anything that reaches it from a human is listed in the report.
- **G2 · Amplification.** A weak local model (Qwen via Ollama) reads each problem in plain language, encodes it for the solver, and writes the final answer. The solver supplies what such models do badly:
  - exact small cases;
  - certified failures, and the obligations they imply;
  - constructed operations;
  - named objects;
  - checked answers.

## 2 · Autonomy: the engine runs without help

The point of every test is to see what the system discovers **by itself**. Earlier versions were repeatedly weakened by help during runs: hand-picked features, encodings and fixes written by the assistant, and problems solved by the assistant first (BMO1 P1). From V104 on:

- **During a test run, nobody intervenes:** not Claude, not Daniel. Claude's job in a run is to start the frozen code, then record and report its output unchanged. Claude does not:
  - edit the code or encodings;
  - choose features, operations or library contents;
  - restart with different settings;
  - fix a crash in the middle of a run;
  - solve a problem itself.
- **Any external intervention voids the run.** If a human/assistant fix is needed (a crash, say), the run is logged as failed. The fix goes into a new frozen version, and any subsequent run is recorded separately. Endogenous changes produced by the engine under §2d are part of the experiment, not interventions.
- **Claude does not attempt or solve held-out problems,** before or during a test, and does not read them before the code is frozen. After the run, Claude may compare the results with known solutions and explain them, labelled as Claude's analysis.
- **Improvements happen only between versions,** on the development suite, and are recorded as design changes made by Claude or Daniel. They are never counted as discovery.
- **Qwen writes the encodings in the main arms.** An encoding written by a human or by Claude is allowed only in the separately labelled control arm, and is never counted as autonomous.
- **The report says plainly where any idea came from:** the engine, Qwen, Claude or Daniel.

## 2b · Solver-only track: testing the solver without Qwen

Daniel will not always have his computer, so the solver can also be tested on its own wherever it runs (Claude's cloud workspace included). The only human or Claude step is **translating the problem into the solver's input format**. That translation must carry no help:

- **Literal encoding rules:**
  - every constant in the statement becomes a named parameter;
  - objects take the most literal form the statement uses (a colouring stays a colouring);
  - the constraint is transcribed as stated: no lemmas, simplifications, bounds, symmetry information, search hints, derived conditions or answers;
  - the kind of question is the one asked;
  - a problem that cannot be written literally in the format is recorded as **outside the format**, not improvised.
- **Encode before thinking about the solution.** The translator does not try the problem.
- **Freeze before running.** The encoding is committed, and its hash recorded, before the solver runs on it. It is never edited after seeing solver output. A corrected encoding is a new, logged encoding version, and the run with the original one is kept.
- **The engine is frozen before any test problem is read.** Encodings are written only afterwards.
- **Audit.** Encodings live in the repository next to the statement, so Daniel (or another model) can check them against the rules.
- **Reporting.** This track measures **G1 (what the solver discovers by itself from a literal encoding)** and is reported separately from G2. Its limit is stated in every report: a translator who has read the problem might leak an idea despite the rules. That is why the Qwen track, where nobody but Qwen sees the problem before the run, remains the primary test of autonomy.

## 2c · No hardcoding beyond a declared minimal core

Set by Daniel. The engine should be as general as possible, so as little as possible is hardcoded.
- **The core is minimal and declared.** It holds only what cannot be derived: the problem language, evaluation, and a small set of primitive verbs. Every built-in item is listed in the version's `HARDCODED.md` with the reason it is built in.
- **Everything else is constructed by the engine** from the core and its failures, then named, stored with its origin, and reused. That covers description families, transforms, features, search strategies, and objects promoted to operations.
- **Settings count as hardcoding too:** time shares, stage order, thresholds and similar. Where possible they adapt to what pays, rather than being fixed.
- **Each version should shrink the built-in list,** or explain why it could not. The check is the ablation-recovery test: remove a built-in item and see whether the engine rebuilds an equivalent from its failures.
- **Not an absolute (Daniel, 2026-12-14):** if a problem genuinely needs a built-in item, adding it is fine. It must be declared in `HARDCODED.md`, with the reason it is needed.

## 2d · Self-application applies to everything

Set by Daniel, 14 December 2026. The engine's methods apply to the engine itself, without exception: verbs,
constructions, obligations, witness kinds, grouping keys, quantity recipes, evidence standards, thresholds, the cost
model and scheduler, encodings and the format guide, and test results.
- **Every component should be data the engine can read**, as named objects with a type, a definition it can inspect,
  evidence and a record of cost and payoff, so that it can name, compare, generate, test and reuse it like anything
  else.
- **Self-application is unrestricted within the declared discovery foundation.** The engine may generate, test,
  select, revise, name and reuse its own B task representations, grammar, subtask construction, search strategies,
  scheduling, cost models, internal criteria and validation/verification procedures, including during an autonomous
  run. Its own generated structural and mathematical objects may become executable capabilities. These changes are
  discovery, not external intervention; they need not receive prior approval from an external assessor. The starting
  engine and admitted elementary semantics are frozen, not the engine's subsequently acquired state or policies.
  Changes must have inspectable provenance, transparent dependencies and metered costs. No human or external evaluator
  may supply mathematical algorithms, answer-bearing information or mid-run strategy updates.
- **External measurement is separate, not a limit on internal self-improvement.** PSolver may create its own
  experiments, tests, objectives and internal evidence standards, and learn from their results. The original external
  problems, held-out answers, isolation, autonomy and resource accounting, and independently reported evidence of
  discovery remain outside its control. Internal self-assessment is reported as such, not substituted for external
  mathematical validation. Independent evaluation may be done at outcome or milestone boundaries, rather than on
  every endogenous change. The external evaluator does not provide feedback during a frozen primary run.
  The external proof audit checks the original claim against the declared foundational semantics and the recorded
  origin of acquired operations even if the engine develops an alternative internal checker.

## 3 · How a problem flows

1. **Statement:** the problem in plain text, as published.
2. **Encoding:** Qwen turns it into the solver's single problem format: one executable, checkable representation for all domains. The format is fixed in V104 and then changed only with a logged reason.
3. **Solving:** the core loop:
   - attempt;
   - if nothing in the current language fits, produce a certified failure witness;
   - derive the obligation it implies;
   - construct candidate operations aimed at that obligation;
   - charge the full cost;
   - add what works to the library;
   - retry.
4. **Answer:** Qwen states the final answer, using the solver's evidence. The answer is checked automatically against the known answer, or by a verifier.

## 4 · What counts as success

**Primary measure:** on held-out problems, **Qwen + solver** against **Qwen alone**, with the same model and the same budget. Report the number of correct, independently checked answers, compared problem by problem.

**Also reported:**
- the solver alone, on encodings written by a human or Claude: a labelled control that separates encoding errors from solving errors, and is never counted as autonomous;
- cost: wall time, tokens, solver work.

## 5 · The benchmark

**Domains:**
- olympiad-style mathematics with a checkable final answer (counting, number theory, algebra, inequalities);
- combinatorial search and optimisation with a checkable objective (extremal sets, packing, scheduling, constraint problems).

**Sets:**
- **Development suite:** chosen once at V104 and frozen. It is used to build and debug, and never to claim results.
- **Held-out sets:** fresh for each major test, from sources published after the Qwen version's release where possible, and chosen by Daniel where possible. They are read only after the code is frozen, and they are never reused as held-out.
- **Recorded for every problem:** its source, date, answer type and the reason it was included. Failures are kept.

**Budget:** each problem has a fixed per-arm limit on Daniel's machine, set in the V104 protocol and about 10 minutes or less. The exact Qwen tag and model digest are fixed in the same protocol.

## 6 · Rules for every version

- **Freeze first.** Commit the initial code, foundation, resource limits and external reporting protocol before evaluation, and record the commit hash. Freeze the permitted mechanism of self-application, not the content of engine-generated policies, definitions or subtasks.
- **Same code for every problem.** A domain-specific trick must become a general operation or a named library object, or it is not allowed.
- **Say who did what:** what the engine did by itself, and what Qwen, Daniel or Claude supplied (encodings, features, library contents). See §2.
- **End every report with a complete NOT IMPLEMENTED list.**
- **Keep negative results.** Keep exposed problems separate from held-out ones.
- **One save point per version:** `versions/V1xx/`, one commit, one tag. Run `python tools/verify.py` before pushing.

## 6b · Testing, development and theory together

A great deal of past effort went into testing. From now on, **development and theory research happen whenever they are needed**, not only test runs. That covers:
- building and improving the solver between versions;
- working out why something fails;
- proving what an operation can or cannot do;
- reading the relevant literature.

Theory work is recorded like any other step, with its claims marked as proved, checked, conjectured or open. Tests stay short and are run when they can answer a question, not by default.

## 7 · Not goals

These are not goals, unless this charter is changed:
- beating specialised solvers (CP-SAT and the like) on speed;
- more law-discovery work, or more single-family specialisation;
- prompt engineering on its own;
- complete written proofs (useful, but secondary to finding the key idea and the right answer).

## 8 · Starting material

Existing pieces are candidates for the core, not commitments:
- the witness → obligation loop, the interval theorem and the certified-elimination ideas (V76, V98–V99);
- payoff-based time sharing (V94);
- structure fed as hints and cuts to a strong solver (V93);
- levels of abstraction, the library and naming by a defining relation (V100–V103);
- varying a problem's constants and naming sequences (olympiad engine);
- the CEGAR-Def work (N212), together with a check of what is new against CEGAR/CEGIS and related literature.

## 9 · Review

After three versions with held-out results, compare Qwen + solver with Qwen alone. If the solver adds nothing, stop and rethink the approach before adding features.

## Change log

- **2026-12-16:** Daniel directed that the independent evaluation boundary be removed or changed where it obstructs
  genuine self-improvement. §2d now separates internal self-application from external measurement. The engine may
  revise its own representation, strategy, scheduling, learning and internal validation without prior external
  approval, including within a run; an independently assessed final result still uses the original problem and
  declared foundation. No supplied mathematical procedures/answers are admitted. §2 and §6 clarify that the freeze
  concerns the initial conditions and external interventions, not autonomous evolution. Applies prospectively from
  V212; frozen V211 experiments and their acceptance criteria are unchanged.

- **2026-12-14:** charter created. Daniel's decisions:
  - goals 2 and 3 (a general solver and amplifying a weak reasoner);
  - plain statements encoded by the model;
  - Qwen via Ollama as the reasoner;
  - olympiad-style maths and combinatorial search as the domains;
  - success means reasoner + solver beats the reasoner without it.

- **2026-12-14:** Daniel added §2d: self-application applies to every component; only the evaluation boundary is outside it.
- **2026-12-14:** Daniel clarified §2c: the built-in list is not an absolute; needed items are fine if declared.
- **2026-12-14:** Daniel added §2c: no hardcoding beyond a declared minimal core; the built-in list should shrink with each version.
- **2026-12-14:** Daniel added §6b: development and theory research also happen whenever needed, not only testing.
- **2026-12-14:** Daniel added the solver-only track (§2b): solver tests without Qwen, where the only step is a literal translation into the input format.
- **2026-12-14:** Daniel's changes:
  - the primary comparison is Qwen + solver against **Qwen alone** (Claude's proposed plain-code control was dropped);
  - the autonomy rule (§2) was added;
  - it is recorded that Daniel and "the collaborator" in the archived records are the same person.
