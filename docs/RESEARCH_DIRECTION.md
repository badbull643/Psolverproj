# Shape of a Problem · Active direction after V65

12 December 2026 · V66 · Approved expansion of the programme

**Can the necessary information and structural limitations of a problem guide the discovery of new mathematical representations and operations, and under what conditions do those discoveries justify their cost through increased capability, generality, efficiency or reuse?**

The earlier [direction and open register](DIRECTION_AT_V65.md) and [strategy guide](RESEARCH_STRATEGY_GUIDE.md) remain in effect wherever compatible. The V65 two-loss rule was met. Keep the stopped exact-cover policy closed. V66 returns to Strand A.

## Evidence to keep separate

- **Generality.** Which different mathematical problems admit the same mechanism? Identify what was translated or assumed before the solver started.
- **Discovery.** Which mathematical objects were actually constructed? Document the grammar, hints, oracle and verification rules. Distinguish a new formula from a new way of finding formulas.
- **Transfer.** Report reuse of a procedure, reuse of a particular object in a new task and transport across domains separately. Apply the same correctness requirement to each.
- **Capability.** Compare what answers can be certified under each restricted language and information budget. State the scope of impossibility.
- **Efficiency.** Measure the full cost of obtaining and checking the object and using it again. Compare both with strong general procedures and with relevant specialists. Give competing methods the same opportunity to amortise their preparation. Report which method wins for which workload. Do not invent a historical discovery price for an existing algorithm.

A correct, transferable construction can be valuable despite losing a particular speed comparison. Record the loss and the gain in separate columns. Keep probability subordinate to tested decisions, Qwen paused and the human pilot with the researcher. The V66–V68 window for mixed transfer remains open.

---

## V77 addendum · 13 December 2026

Recorded at the request of Daniel's collaborator during V77. Earlier text above is unchanged and remains in effect.

- **Generality before optimisation.** Stop tuning small cases. Prefer tests of whether one mechanism works across unrelated problem families, with the same code and settings.
- **Working thesis (proposed):** understand a problem by comparing the symmetries of its parts. Witnesses are *obstructions* (what a language cannot reach) or *mismatches* (a symmetry the constraints have but the problem lacks). Each names the next move.
- **Cost rule (reinforced by a V77 loss):** a witness shows a move exists, not that it pays. Compare every escalated move with direct search in the original space at equal cost, and keep the winner.
- **Blind tests next.** Rules in V77 were written after their motivating cases. The next numbered experiment should freeze a protocol and use problems chosen by someone other than the engine's author.

---

## V78 addendum · 13 December 2026

Earlier text is unchanged.

- **Operations carry conditions and costs.** Moves live in a registry with requirements tested on computed features, a core/derived marking and an ablation switch. Proposed but non-executable moves are recorded, not silently skipped.
- **Protocols must fix tolerances in advance.** V78's frozen rules lacked a timing tolerance. Future comparisons treat differences below a stated threshold as ties.
- **Missing moves are findings.** When the gap routine detects a symmetry with no registered move, record it, and add the move only under a new frozen protocol.

---

## V79a addendum · 13 December 2026

Earlier text is unchanged.

- **The stop rule is in force.** Both moves added for V78's gaps (the grid quotient and the multiplicative change of variables) fired correctly but never produced a better answer on blind problems. Add no further move before a new frozen protocol.
- **Ablation design.** Disabling a move changes the time split. Measure moves with fixed time slots or stage-by-stage attribution.
- **What transfers:** orbit languages (even under one reflection) and generic local repair. Study why before extending the registry.

---

## V80 addendum · 13 December 2026

Earlier text is unchanged.

- **Where moves pay (blind evidence, V78–V80):**
  - orbit languages: 6 of 7 symmetric problems;
  - the quotient: interval problems with integer linear rules (not grids);
  - repair: only when nothing structured ran first.
- **Ablation design:** fixed slots plus a separate seed per move. Credit gains by stage.
- **The stop rule remains:** no new moves before a new frozen protocol.

---

## V81 addendum · 13 December 2026

Earlier text is unchanged.

- **Why orbit languages work (exploratory evidence):** symmetric optima are common but not universal at these sizes, and a language search is a much smaller search. When a language search completes below the target, it proves the move cannot help. This is a stated condition plus a check, replacing the empirical rule.
- **Engines give each move its own random seed** (V81 engine), which removes the V80 ablation confound.

---

## V79b addendum · 13 December 2026

Earlier text is unchanged.

- **Implications between questions are discoverable and certifiable on blind families** (lines, boxes, convex regions). Certificates stay within the classical Helly-type bounds, and the null control certifies nothing.
- **Pairwise chains are not the general structure.** Search for constraints up to the family's bound.
- **Open:** which question to ask next (the V76 selection question).

---

## V82 addendum · 13 December 2026

Earlier text is unchanged.

- **Selection:** ask the question that splits the remaining possibilities most evenly. It matched the exact optimum on every instance. The most-connected question is worse than random.
- **The two halves join** through containment between construction languages: completed searches certify whole families of languages useless (exploratory).

---

## V83 addendum · 13 December 2026

Earlier text is unchanged.

- **One engine runs both halves.** Certificates between construction languages skip searches, and the engine was never worse and better on rectangles (exploratory).
- **No result so far is new mathematics.** A literature check found our multiplicative Sidon values below the known optimum (OEIS A338006). The first realistic contribution is to tabulate exact small values where no table appears to exist (for example corner-free sets with d > 0), after a proper literature search.

---

## V84 addendum · 13 December 2026

Earlier text is unchanged.

- **First candidate contribution:** exact maximum corner-free sets in the n × n grid, for both definitions (d > 0 up to n = 11, d ≠ 0 up to n = 10), with every set saved and checkable. No published table was found, but OEIS still has to be checked directly.
- **Exact methods beat the engine at n = 9** (45 against 43). For tabulating small values, use exact solvers. Keep the engine for sizes beyond their reach.

---

## V85 addendum · 13 December 2026

Earlier text is unchanged.

- **Daniel's audit found no prior table** of exact corner-free values in either definition (OEIS, arXiv, MathOverflow). Publication priority is not established.
- **A second, independent exact method (CP-SAT with inductive sub-square cuts) confirms d > 0 up to n = 9.** The larger terms still rest on one solver. A certified proof (SAT with LRAT) is the way to close them.

---

## V86 addendum · 13 December 2026

Earlier text is unchanged.

- **Generality, step 2: one problem format** (elements plus forbidden configurations), with automatic symmetry finding. Where the symmetry group is small, it reproduces the hand-built setups (5 of 5 after one exploratory fix; 3 of 7 as frozen).
- **Two general gaps remain:**
  - choosing useful subgroups inside very large symmetry groups;
  - recovering arithmetic structure that the format hides (the quotient move).
- **Noted for later:** try the approach on problems outside combinatorics.

---

## V87 addendum · 13 December 2026

Earlier text is unchanged.

- **On a frozen mixed benchmark (nine problems, three groups), the engine never beat CP-SAT:** 6 losses and 3 ties. Symmetry helped only on 2 of the 4 symmetric problems and on none of the others. Its earlier prominence came from our choice of grid problems.
- **Direction change:** the engine's structural operations should be tested as additions to standard solvers (as the sub-square cuts in V85 were), not as a replacement for them.

---

## V88 addendum · 13 December 2026

Earlier text is unchanged.

- **Direction from the collaborator:** beating standard solvers on time is not the goal. The goal is to understand why symmetry gets close, and what other operations reach the optimum.
- **Finding, in all 21 small instances with a proved optimum:** an automatically found symmetric family contains an optimal answer.
- **The gap has three distinct causes,** each needing its own operation:
  1. inexact search inside the family → solve the reduced problem exactly;
  2. the wrong subgroup in huge groups → principled subgroup selection;
  3. genuine symmetry ceilings (square-free 9: every family ≤ 49, while 50 exists) → symmetry-breaking moves.

---

## V89 addendum · 13 December 2026

Earlier text is unchanged.

- **Exact symmetric solving is now an engine move.**
- **Choosing semiregular symmetries reaches the rectangle-free 13 optimum (52) automatically,** but hurts on cap sets. The next version keeps both selection rules.
- **Square-free 9 × 9: the optimum is 51 (proved), while symmetric answers reach at most 49.** This is a proved symmetry ceiling, and the optimum found looks unstructured.

---

## V90 addendum · 13 December 2026

Earlier text is unchanged.

- **Direction from the collaborator:** start testing on non-combinatorial problems, and explore how the simpler elementary operations can help.
- **Theory audit:** `V90/OPERATIONS_MAP.md`. It sets the V26 grammar (seven families with legality conditions and return obligations) and the V77 verbs beside what the recent engine actually uses (mostly group, restrict and quotient). It maps each simpler operation to non-combinatorial domains, with earlier evidence.
- **Proposed first domain:** continuous geometric optimisation (points on a sphere, or circle packing), asking V88's question there.

---

## V91 addendum · 13 December 2026

Earlier text is unchanged.

- **Design principle from the collaborator:** every operation is always available, and failure witnesses (V26, V76, V77) choose among them.
- **First non-combinatorial test** (Thomson, Lennard-Jones): the universal menu beat restarts (14 against 10 of 19 Lennard-Jones sizes).
- **Specific witnesses choose well;** saddle → break along the unstable direction improved 50% of the time.
- **Witness rules must escalate when their operation fails.** The exploratory escalating rule was confirmed on fresh seeds: 14 against 11 (random choice) against 9 (restarts).

---

## V92 addendum · 13 December 2026

Earlier text is unchanged.

- **Direction from the collaborator:** one engine with everything in it, and operations generated rather than chosen by us.
- **Result (negative, recorded):** V92 beat or tied V89 on every combinatorial problem but never beat CP-SAT alone (3 losses). On Lennard-Jones it was worse than V91 B2 (13 against 16 of 19).
- **Lesson:** "always available" must not mean "always given time". Time should flow to what works, the strongest operation should keep running, and structure should feed it as hints and cuts rather than compete with it.

---

## V93 addendum · 13 December 2026

Earlier text is unchanged.

- **Structure as hints and cuts for one uninterrupted strong solver** brings the unified engine to CP-SAT's level on values. Its proven upper bounds are far tighter (square-free 96 against 144; 3-AP-free 46 against 120; Sidon 50 against 100), via automatic window cuts (V85 generalised).
- **Continuous:** cut-and-splice recombination hurt at 5 s even when gated. Without it, V93 is close to V91 B2.
- **An operation's time share should fall when its average payoff is negative,** not just be rationed.

---

## V94 addendum · 13 December 2026

Earlier text is unchanged.

- **Payoff-based time sharing:** normalised rates, a small exploration bonus, and unproductive operations reduced to a 3% chance. With it, the engine neutralises a harmful operation by itself (splicing: 16 and 16 of 19, the same as removing it by hand).

---

## V95 addendum · 13 December 2026

Earlier text is unchanged.

- **Stretch problems chosen by the collaborator:** Thomson at large N, law discovery, job-shop scheduling and olympiad problems.
- **V95 (Thomson and job-shop):**
  - the unified design transfers to orderings;
  - Thomson N = 100–200: best known on 3 of 4;
  - job-shop: best known on 3 of 4, and better than CP-SAT alone on abz7 (665 against 672, one run);
  - but weaker proofs: the hints can trade proof for value.

---

## V96 addendum · 13 December 2026

Earlier text is unchanged.

- **Law discovery:** quotient (dimensional analysis), transform and combine recovered 10 of 12 laws exactly, judged on extrapolation. Without the quotient, 6; polynomial regression, 1. This is the clearest evidence that the simpler operations matter more than search.
- **The two failures:**
  - **Doppler:** fitting effort; it is recovered exactly with more starts.
  - **Velocity addition:** a genuinely missing operation for functions of two groups that don't separate.

---

## V96b addendum · 13 December 2026

Earlier text is unchanged.

- **The honest law-discovery test** (20 random laws from the published Feynman benchmark, a distractor variable, the V96 engine unchanged): 10 of 20 clean with units, 8 with 1% noise, 7 without units. Polynomial regression: 0–3.
- **V96's 10 of 12 was inflated by the choice of laws.**
- **The failures name missing elementary operations:** inverse functions, differences of variables, and one more level of composition.

---

## V97 addendum · 13 December 2026

Earlier text is unchanged.

- **Olympiad transfer test (EGMO 2026 Day 1; attempts frozen and fingerprinted before any solutions were opened):**
  - **P1:** correct answer (1013²), with a complete proof by a different route from the official one;
  - **P2:** (a) correct; (b) missed;
  - **P3:** right answers, proof incomplete.
- **The lesson:** the needed operations were elementary and available. What failed was applying the witness at its boundary case (P2: the tie in rounding) and the sign-giving substitution (P3: x²). Add "push a witness to its boundary case" to the selection policy.
- **This is the latest olympiad transfer checkpoint** (strategy guide §8; the guide itself is unchanged).

---

## V98 addendum · 13 December 2026

Earlier text is unchanged.

- **The V65/V76 idea, restored at the collaborator's request:** certified failures eliminate whole operation families; uncertified ones only escalate effort. The framework is also applied to its own operations.
- **In law discovery:** the same recovery as V96 on a fresh holdout (9 of 20), and +1 on development. But 7 failures across the two sets are now certified, at zero fitting cost, and each names its missing operation (non-separable merging, inverse functions).
- **Self-application found one law of the operations** (u^a · u^b = u^c).
- **Open:** ranking the uncertified survivors. That is V82-style selection over the operation space.

---

## V99 addendum · 13 December 2026

Earlier text is unchanged.

- **The loop is closed:** a non-separable certificate now generates operations from the engine's own grammar (compose plus reverse), prunes them with the same certificate, and fits what survives.
- **Results:**
  - fresh holdout: 11 of 20, against 10 for V98;
  - the 7 previously certified laws: 3 of 7;
  - pairwise certificates proved 3 more fresh laws non-separable;
  - no regressions.
- **Open:**
  - laws two compositions deep need ranking, or layer-by-layer peeling, inside the generated space;
  - the absolute value in (1 + w)^b must become sign-preserving.

---

## V100 addendum · 13 December 2026

Earlier text is unchanged.

**Levels of abstraction, as proposed by the collaborator and planned in V23–V27 and V54.** These were built:
- bridges as level-2 objects, with lift and return;
- a family-free Thomsen certificate, used as the stop rule for climbing a level;
- a lost-information certificate;
- construction from the witness;
- rival explanations with abstention;
- a library with object and procedure reuse separated.

**Results:**
- **Fresh holdout:** 12 of 20 for every arm (no gain).
- **Velocity addition** is recovered at level 2, with the built bridge reused as an input map. No earlier engine found it.
- **Thomsen proves the bridge level useless on 9 laws.** An independent 50-digit curvature check agrees on 20 of 22 verdicts; the two differences are local-versus-global and the certificate is correct there.

**Next:**
- transport of found objects between representations (I_16_6);
- ψ slices that stay inside the data box;
- the AI Feynman baseline;
- the olympiad transfer, which is due;
- the cost theorem.

---

## V101 addendum · 13 December 2026

Earlier text is unchanged.

**What was built.** The construction grammar applied to the problem's own objects, as a worklist of nodes:
- level-2 types generated from the verbs (Transform, Compare, Combine, Separate, Abstract, Collect, Repeat);
- acceptance only on strict improvement of the certified profile;
- bridges discovered numerically from the witness, then named;
- lost information restarting the solver on raw variables;
- library storage without test labels;
- deterministic budgets and two seeds.

**Results:**
- **Fresh holdout: 13 and 14 of 20, against 9 for V99.** One gain is level 2, one is the lost-information certificate (it caught a units error in the benchmark's own metadata), one is library reuse (confirmed by ablation), and the rest come from Separate plus naming.
- **One wrong law, from the grammar's |1 + k·u^p| factor.** It is not fixed yet, and rivals cannot catch it.

**Next:**
- fix the sign-preserving factor and freeze again;
- a generated naming vocabulary;
- a query budget;
- the data-only arm;
- the AI Feynman baseline;
- the olympiad transfer.

---

## V102 addendum · 13 December 2026

Earlier text is unchanged.

**What was built:**
- a sign-preserving grammar factor;
- inversion only along the monotone branch connected to the data;
- names generated by combining maps;
- a query budget.

**Results:**
- **Both V101 wrong laws are now correct.**
- **On the 19 never-used laws: V102 14 and 13, V101 15.** Slower naming lost laws to the time cap.
- **Library reuse caused 1 recovery** (confirmed by ablation).

**Next:** cheaper naming (shape matching before fitting), which is now the binding cost.

---

## V103 addendum · 13 December 2026

Earlier text is unchanged.

**Name**, following the collaborator's proposal: discovered objects are defined by a relation they satisfy.
- Bridges are named as canonical coordinates of exact ladder laws.
- Pieces are named by sparse polynomial ODE relations from exact data, or via their inverse.
- Named objects are usable at once within the same law.

**Results:**
- **12 new laws (all Feynman laws are used up): V103 8, V102 7,** with no wrong laws. Langevin was named by an ODE.
- **Development:** test_10 and II_35_21 were recovered by naming.

**Next:**
- richer relations (second order);
- ODE names in the library;
- two-chart bridges;
- inversion near poles;
- named sets and groups for the combinatorial engines.

---

## Hand-over addendum · 13 December 2026

Earlier text is unchanged.

- **The point of the engine is to be general** (the collaborator's reminder, with the V76 save point). The project drifted into three separate engines and eight versions of law discovery.
- **BMO1 2026/27 (unseen paper):**
  - P1 solved, but the reasoning was the model's, not the engine's;
  - P2–P6, with a frozen general engine and literal encodings: no answers and no key ideas.
- **Next (V104, in a new chat):** one domain-free core (witness → obligation → constructed operation → cost → library) with thin adapters. Tested on a frozen mixed set, with unseen olympiad problems and no hand-chosen features. See `NEW_CHAT_HANDOVER.md`.

## V116–V162 addendum · retrospective import

The source checkpoints from V116 through V162 and the V161 challenge are
preserved in `versions/`. V162 introduces competing lower-bound witness,
upper-bound proof and recursive-cover acquisition tasks, with reservation
release and adaptive quanta. See [the import record](V116_V162_IMPORT.md) and
[the V162 report](../versions/V162/STATUS.md). Development tests: the four
exposed challenge cases finished exact (12, 14, 9, 11); the negative controls
remain unresolved. Representation is fresh for the two grid cases and checked
reuse for the others. The next step is persistent task populations, representation
offers and learned feedback priors. The frozen evaluation boundary and G2
amplification goal are unchanged.
