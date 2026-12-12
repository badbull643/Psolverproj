# Shape of a Problem · Streamlined research direction

12 December 2026 · @Daniel · Active after V63

## Thesis

**When a solver’s available operations provably cannot settle a problem, can the certified reason for that failure specify the next operation to add, cheaply enough to beat plain search?**

Active work serves this question. Everything else stays in the open register.

The programme rests on three linked ideas. Treat the first two as hypotheses to establish separately for each language.

1. **Every language has a witness of its failure.** Look for a checkable object blocking the relevant operations or certificates. The examples so far are an automorphism in V53, a set of attainable answer patterns closed under the gates in V58, and a signed cover in V62.
2. **The witness specifies the next object.** It states what a stronger operation must rule out. Construct candidates by combining, restricting, composing, reversing, grouping or cancelling.
3. **Cost decides.** Probability can order candidates. Charge for search, failed attempts, checking and coefficient growth to determine whether a stronger language pays.

The long-term deliverable is a costed account of when and how to invent a stronger representation, supported by verified proofs. There is no claim of a general problem solver, unrestricted lower bound or resolution of an open conjecture.

## A · Theory

**What exactly blocks a particular class of operations or certificates, and how does a blocking witness determine the next class?**

Start from obligations specifying objects in V26–V35, returns and automorphisms in V53, missing operations and closure in V57–V58, the directions theorem and signed covers in V62, and the progression ceiling in V63.

- Define grammar, distinguishing power, dual witness and escalation rule. Work through V53, V58 and V62. Confirm the provisional version placements below against the reports.
- Before claiming novelty, audit clones and polymorphisms, Weisfeiler–Leman and finite-variable logics, Nullstellensatz, polynomial calculus, Sherali–Adams and automated theory exploration including QuickSpec, HR and Graffiti.
- Attempt a cost theorem in an explicit model. One candidate is the product degree needed to defeat a given signed cover.

**Success** requires one proved result linking a witness to the cost of the next rung. **Narrow the claim** if the audit finds a known hierarchy with known costs. In that case investigate the cost of using a witness to choose an application of that hierarchy.

## B · Engine

**Can a certified blocking witness select the next proof operation better than fixed rules and plain search once all costs are charged?**

Use the V59–V62 engine, independent verifier, work counters and frozen 64-state delay.

- Test additive modular certificates, then conditioning on a choice, then products of obligations. Require a verified witness for each escalation.
- Hold out fresh families, including signed-consistent impossibilities such as the three-triangle bridge.
- Test unaided construction separately. Starting with a signed cover and the plain grammar, can the engine construct the pairwise product of obligations without being given that operation?
- Compare minimum-column search, conventional presolve, the frozen 64-state delay, root and repeated modular tests, and conditional proofs. Where feasible, include an established SAT or integer programming solver as an external reference.

**Success** requires more held cases resolved than the 64-state delay at no worse penalised cost. Report cost separately on the common solved subset.

**Stop** if escalation costs more than search on held families in two consecutive frozen trials. Record the negative result and return to Strand A.

## C · Transfer and evaluation

| Activity | Gate or next action |
|---|---|
| Olympiad transfer | Due around V66–V68 under section 8 of the unchanged guide. Record which witnesses and rungs occurred in the solutions. |
| Second domain | Test the same escalation outside exact cover. Candidates include graph colouring, small SAT families and counting tasks. |
| Qwen | Paused until there is a tested input contract and a checkable engine output that has shown a benefit. |
| Human pilot | Held by the researcher. No action from engine work. |

## Where existing results sit

Placements for V36–V48, V54–V56 and V59–V61 are provisional. Confirm them in the V64 framework note.

| Versions | Strand | Contribution | Negative results and obligations to retain |
|---|---|---|---|
| V8–V25 | A · Background | Interfaces, residual equivalence, obstruction certificates, representation switching | Earlier handover obligations |
| V26–V35 | A | Obligations and failed proofs specify the next object | Each version’s claim ledger |
| V36–V48 | B · Background | Choosing questions, safe forgetting, interruptions, stopping rules, checkable plans | V47 open questions |
| V49–V52 and Qwen results | C · Paused | Token-level intervention and proof pilots | No neural advantage established. Greedy beat both V52 arms on shortest solutions in the main set. |
| V53 | A · Rung 1 | For finite permutations, unrestricted return tests match automorphism-level distinctions | Advantage reversed at 64 operations, poor calibration, counting found more |
| V54–V56 | A and B | Common witnesses, merging variables, inventing resolving examples | Saturation, cost, random tie |
| V57–V58 | A · Rung 2 | Missing-operation diagnosis. A required pattern outside the gate closure is impossible at every finite size. | Omissions. Law counting lost to weighted generalised binary search. |
| V59–V61 | B | Question order, intermediate questions, when a clue pays | Fixed-pair, weighting, rejection and arithmetic failures. V61 primary loss and matched tie. |
| V62 | A · Rung 3 and B baseline | Modular certificates from incidences, directions theorem, frozen 64-state delay | Learned scheduler collapsed, coefficient growth, signed covers defeat additive tests |
| V63 | A and C | Progression ceiling and escape, manual IMO 2008 transfer | Direct enumeration beat the set method. No autonomous or officially graded result. |

## Demoted approaches

| Approach | Condition for reuse |
|---|---|
| Learned strategy selection from generic search features | Retry only with verified witnesses as features, carrying forward V61 and V62. |
| Probability as standalone ordering | Measure its contribution against full discovery cost. |
| Free search over operation sequences | Aim construction at a specific witness. |
| Qwen prompt and token interventions | Apply the Strand C gate. |

## Open register

Revisit an item only when it tests, refutes or illustrates an active strand.

- Positive-upper-slack conjecture and circuit work, including N69, N104 and N129–N146.
- N155 remains pending. The complete version of N176 remains unavailable.
- V47 questions, equal-two-visit separation and fixed-three-row relative slack.
- Transport, N163E/N177, N181, N224, cone interfaces, approximation and general amplification.
- V63 determinant counting argument for large prime factors, pending external review.

## Proposed roadmap

| Milestone | Intended decision |
|---|---|
| V64 | Ground the theory and freeze the engine trial. |
| V65 | Run the decisive experiment. Apply the success and stop rules separately. |
| V66 | Test generality. If the stop rule has fired, return to theory and choose transfer problems around the negative result. |
| V67–V68 | Return to transfer and consolidation. |

Revise these proposals after each result. The transfer window remains V66–V68.
