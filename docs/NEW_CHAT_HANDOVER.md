# Shape of a Problem · Hand-over for a new chat

**13 December 2026 · after V103 and a BMO1 olympiad test · prepared at the collaborator's request**

This file is written so that a new chat can pick up the whole project without the old conversation. Read it first, then the [unchanged strategy guide](RESEARCH_STRATEGY_GUIDE.md). Everything earlier is in `Archive/Shape_of_a_Problem_V103_Master.zip`, which archives V102, and so on back to V76 and the tensor geometry supplement.

## 1 · What the project is for

**The point of the engine is to be general.** The strategy guide (§1, §4, effective from N147) asks for principles about *the shape of a problem* that work across domains, "not merely algorithms that solve our own engineered examples". The engine is that idea made executable. It is not a solver for one class of problems.

**The thesis (V63–V76):** when a solver's available operations provably cannot settle a problem, the certified reason for that failure says what to build next, cheaply enough to be worth it.
1. **Every language has a witness of its failure:** an automorphism (V53), a closed set of answer patterns (V58), a signed cover (V62), two bad groups (V76).
2. **The witness specifies the next object.** It states what a stronger operation must do, for example reverse an order between two bad groups (V76 interval theorem). Candidates are built by combining, restricting, composing, reversing, grouping or cancelling.
3. **Cost decides.** Charge for search, failed attempts, checking and growth, and compare with strong standard methods.

**The V76 open problem, still open:** "General selection of the language remains open." In every success so far, a human chose the operation menu, the features or the vocabulary. The engine then built parameters inside that language.

**The collaborator's ideas** (credit them in every report):
- the necessary-information idea;
- elementary operations;
- divisibility as the motivating example ("a | b and b | c suggests a link through b");
- certified failures rule out whole operation families;
- apply the framework to itself;
- abstractions at higher and higher levels, treated as objects;
- every operation always available;
- naming discovered objects as typed definitions (the permutation example: "a bijection from a set to itself, called σ").

## 2 · Where things stand

### Version map

| Versions | What happened |
|---|---|
| V8–V63 | Theory and background: interfaces, obstruction certificates, witnesses (see the open register `DIRECTION_AT_V65.md`, inside the V76 archive) |
| V64–V76 | Escalation engine; the V65 stop rule fired; V76 interval theorem and failure-derived coefficients |
| V77–V83 | Operation registry; blind tests; orbit languages; implications between questions (V79b); balanced question choice (V82) |
| V84–V85 | **The only candidate piece of new mathematics:** exact maximum corner-free sets (d > 0 up to n = 11, d ≠ 0 up to n = 10). No prior table was found. The largest values rest on one solver and need certified proofs (SAT with LRAT). |
| V86–V89 | One problem format with automatic symmetry; **the engine never beat CP-SAT** (V87); the three causes of the symmetry gap and a proved symmetry ceiling (V88–V89) |
| V90–V95 | **The unified engine:** every operation always available, failure witnesses choose, time flows to what pays, structure feeds one strong solver. Continuous problems (Thomson, Lennard-Jones) and job-shop scheduling. |
| V96–V103 | **Law discovery only (eight versions):** dimensional analysis, certificates that rule out operations, operations generated from certificates, levels of abstraction (bridges), naming by defining relations. All 119 Feynman laws are now used. |
| After V103 | BMO1 2026/27 test (section 3) |

### Supported

- **Witnesses really do name the next move in several unrelated domains:**
  - combinatorics: V88's gap causes, and V89's proved ceiling (9 × 9 square-free: symmetric answers at most 49, optimum 51);
  - continuous optimisation: V91, where a saddle point leads to breaking along the unstable direction, which beat random choice;
  - law discovery: V96b–V99, where failures named missing operations (inverses, merging variables, composition).
- **Implications between questions** can be discovered and certified (V79b), and balanced splitting matches the optimum (V82).
- **Structure as hints and cuts inside a strong solver** gives much tighter proved bounds (V93).
- **Naming by a defining relation** recovered laws outside the vocabulary (V103: Langevin, test_10, the tanh law), with no wrong laws.

### Negative (kept on record)

- **The engine never beat CP-SAT on its own** (V87, V92). Symmetry looked central only because we mostly tested grid problems.
- **The V76 primary timing comparison lost** to binary search.
- **V96's 10 of 12 laws was inflated** by the choice of laws; the honest Feynman score is about half.
- **Section 3 below:** the engine produced no key idea on a blind olympiad paper.

### Diagnosis: the project drifted into specialisation

1. **There are three separate engines, not one.** None of them contains the other two:
   - **Unified engine (V91–V95):** witness-driven choice and time sharing for sets, orderings and point configurations. It optimises, but it never names or abstracts.
   - **Law engine (V96–V103):** certificates, generated operations, levels of abstraction, naming and a library. It only accepts "measure a function of some variables".
   - **Olympiad engine (section 3):** small cases, sequence naming, representation change and invariant search, by brute force. It shares no code with the other two.
2. **Eight versions went to one family (physics laws).** The guide's N147 redirect was meant to stop exactly this.
3. **The human still chooses the language.** That is the gap V76 named.

## 3 · The BMO1 2026/27 olympiad test (after V103)

**Source:** the BMO Round 1 paper sat on 18 November 2026, after the model's training cutoff. The UKMT site has video solutions only; the markers' report is not yet out.

- **Problem 1 (snug colourings of 1 to 26).** Answer 2600 = C(26,3), via the bijection with triples (smallest red, the one missing number, largest red). A brute force over all 2²⁶ colourings agrees.
  - **This was not the engine's reasoning.** I solved it first, then wrote a script that hand-picked the features (including "gaps inside the range") and a library containing C(n,3). See `Olympiad_Test/ATTEMPT.md` and `RESULT.md`.
- **Problems 2–6, the real test.**
  - A general engine (`Code/Olympiad_engine/olympiad_engine.py`) was fingerprinted (c8083d10…) before these problems were read.
  - Encoding was literal: every number in the statement is a constant the engine may vary, and objects take their most literal form.
  - Problems 3 and 6 (geometry) are outside the input format.
  - **Result: no answers and no key ideas.**
    - **P2:** a design fault. Invalid parameter values counted as time-outs and stopped every sweep, and there is no way to vary two parameters together.
    - **P4:** the brute force timed out at 3 sequences, too early to spot a pattern. A sample value of 4 came only from integer starting values.
    - **P5:** a correct-looking table of special floors up to 16 (2, 3, 4, 5, 6, 8, 9, 10, 12, 16), but no description in the fixed list fitted.
  - See `Olympiad_Test/ENGINE_RUN_P2_P6.md` and `Code/Olympiad_engine/bmo1_2027_engine_output.json`.
- **The lesson.** When nothing fitted, the engine stopped. It should have treated that as a failure witness, as the V76 thesis says: for example, what separates floors 7, 11, 13, 14, 15 from the special ones? From that, it should have built the next description.
- **These five problems have now been read.** They are exposed and cannot be a blind test again.

## 4 · Proposed next step: one general engine (core plus adapters)

**A domain-free core.** It holds:
- the current language;
- an attempt;
- a certified failure witness (bad groups, obstruction, lost information, saddle, non-separability);
- the obligation that witness implies;
- construction of candidate operations from the grammar, aimed at that obligation;
- checking and full cost accounting;
- a library, where found and named objects join the language.

**Thin adapters only translate.** Each says what an object is, how to ask a question of it, and what a certified failure looks like there. Planned adapters:
- subset combinatorics;
- continuous configurations;
- orderings and scheduling;
- law discovery;
- question selection (V79b/V82);
- olympiad counting and number theory, from literal encodings.

**Carry over:**
- from the unified engine: time sharing by payoff, witnesses with escalation, structure feeding a strong solver;
- from the law engine: certificates that rule out operations, operations generated from certificates, levels of abstraction, naming, the library;
- from the olympiad engine: varying the problem's constants, sequence naming, representation change, invariant search.

**The test of generality:**
- the same code and settings on a frozen mixed set of unrelated problems, with problems chosen by Daniel where possible;
- report coverage, cost and failures per domain, keeping discovery separate from speed;
- olympiad problems from a contest not yet read, run through the same core with no hand-chosen features;
- the engine must grow its own language from its failures (the V76 open problem);
- keep each test to about 10 minutes.

## 5 · Still open from the V76 register

- **A cost theorem** linking a witness to the cost of the next rung (Strand A). Not started.
- **The novelty audit:** clones and polymorphisms and QuickSpec were checked in V100. Weisfeiler–Leman, Nullstellensatz, polynomial calculus and Sherali–Adams were not.
- **Unaided construction of the pairwise product of obligations** from a signed cover (Strand B). Never run.
- **Certified proofs for the corner-free table** (V85).
- **The guide's broader directions:** representation invariants, approximate decomposition, model-specific lower bounds.
- **Unchanged:** Qwen paused, N155 pending, complete N176 unavailable, the human pilot with Daniel.

## 6 · Working norms and the collaborator's preferences

- **Freeze protocols and code before evaluation**, preserve negative results, and keep exposed cases separate from blind ones.
- **Every report ends with a complete NOT IMPLEMENTED list.** The collaborator asked for this because things were silently left out more than once.
- **Keep tests short** (about 10 minutes), so incremental improvements aren't tedious.
- **No restriction on how reasoning is done:** invent and borrow ideas freely, while staying honest and verifying.
- **Say plainly what the engine did by itself and what the human or model supplied.** That includes encoding, feature choice and library contents.
- **Proof write-up may be done by the model.** The collaborator cares about whether the engine finds the key idea, not about it writing proofs.
- **Save points:**
  - every step gets a master save point that archives the previous one and passes `verify_save.py --replay` from a fresh unzip;
  - keep `RESEARCH_STRATEGY_GUIDE.md` unchanged;
  - only append to `RESEARCH_DIRECTION.md` and `MASTER_HANDOVER.md`.

## 7 · Code in this save point

| Folder | Contents |
|---|---|
| `Code/Unified_engine_V94_V95/` | The V94 engine (`engine_v94.py`, built on `engine_v92.py`, `engine_v93.py`, `continuous_v91.py`, `generic.py` and earlier modules) and the V95 run script. Needs numpy and OR-Tools. |
| `Code/Law_engine_V103/` | The V102 engine package (with the Feynman data and a working example) plus `laws_v103.py` (naming) and `newlaws.py`. Needs sympy and scipy. |
| `Code/Olympiad_engine/` | The frozen olympiad engine and its output on BMO1 2026/27 problems 2–6. Standard library only. |

## 8 · Opening message for the new chat

> Read START_HERE.md and NEW_CHAT_HANDOVER.md in the attached save point, then the unchanged RESEARCH_STRATEGY_GUIDE.md and, inside the archive chain, the V76 report and theorems. The point of the engine is to be general. Plan V104: one domain-free core (witness → obligation → constructed operation → cost → library) with thin adapters, merging the three existing engines, and a short frozen test on a mixed set of unrelated problems, including unseen olympiad problems, with no hand-chosen features. Keep tests to about 10 minutes, end every report with a complete NOT IMPLEMENTED list, and say plainly what the engine did by itself.
