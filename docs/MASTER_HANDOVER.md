# Shape of a Problem · Continue after V80

**For Daniel · 13 December 2026**

V80 was a short blind retest of the unchanged V79a registry, on two problems your collaborator chose: rectangle-free grids, and sets with no x + y = 3z. Each move had a fixed time slot, and gains were credited to the stage that produced them.

## Results

- **The engine beat direct search on both problems:** rectangle-free grids 45 against 25 at n = 13; x + y = 3z 75 against 67 at N = 150.
- **The quotient paid where its original design case holds** (an interval with integer linear rules): it found the odd numbers for x + y = 3z. It added only 4 on grids. V79a's "the quotient never pays" was too broad.
- **Orbit languages have now paid on 6 of the 7 symmetric blind problems.** Repair helps only when nothing structured ran first.
- **One more design lesson:** a shared random stream still confounds single ablation runs. Give each move its own seed.

## Next

1. Test the hypothesis for *why* orbit languages work (smaller search, plus common symmetric optima), for example by counting symmetric optima at small sizes.
2. Then V79b, the frozen implication experiment from the V76 handover.

The stop rule stays in force. Qwen stays paused and the human pilot stays with you.

## Update after V81 (13 December 2026)

- **Why orbit languages work.** In 6 of 8 small instances the optimum is symmetric under a subgroup of order 2 or 4, and the language search reaches it in milliseconds where full search often cannot. In the other 2, the completed language search proves no symmetric optimum exists. This gives the move a condition, and a check for when it fails.
- **Per-move random seeds** fix the V80 ablation confound.
- **Next:** V79b, the frozen implication experiment.

## Update after V79b (13 December 2026)

- **The implication experiment from the V76 handover has been run**, on families you chose: lines, boxes, convex regions, and a null control. Across 75 instances the engine found 230 forced answers (all correct), 628 pairwise implications and 119 higher-order constraints, each with a certificate of at most 3 data points. None exceeded the classical bound, and nothing was certified in the null control.
- **Pairwise links missed constraints** in 6, 5 and 16 of 25 instances. Constraints on 3 or 4 questions closed the gap everywhere.
- **A single fitted rule was wrong on 27–46% of the questions the data did not settle.** The certified engine abstains on those.
- **Next:** the selection question (which question to ask next), and whether the move-registry and implication halves can be joined in one engine.

## Update after V82 (13 December 2026)

- **Which question to ask next:** the question that splits the remaining possibilities most evenly matched the exact optimum on all 114 instances. The V76-style "most implications" heuristic was worse than random.
- **First join of the two halves:** containment between orbit languages gives free certified implications. Proving that no symmetric optimum exists took 5 searches instead of 9 (exploratory).
- **Suggested next:** a single engine that runs both halves on one problem, and a first attempt at an open case (with a literature check first).

## Update after V83 (13 December 2026)

- **One engine now runs both halves.** Rectangle-free grids reached 48 at n = 13 (V80: 45; known 52) and 32 at n = 10 (V80: 28). It was never worse on six instances (exploratory, one run each).
- **Literature check:** our multiplicative Sidon value at N = 60 (28) is below the known optimum of 30 (OEIS A338006). No result to date is new.
- **Suggested first genuine contribution:** exact small values for corner-free sets with d > 0, where no table was found. This needs a proper literature search first.

## Update after V84 (13 December 2026)

- **Exact corner-free values computed:**
  - d > 0: 1, 3, 7, 11, 17, 22, 29, 37, 45, 53, 63 (n = 1–11), with n = 12 at least 73.
  - d ≠ 0: 1, 3, 6, 10, 14, 20, 25, 32, 39, 48 (n = 1–10), with n = 11 at least 52.
- **Every value has a saved, checkable set.** Two independent exact methods agree up to n = 8. Beyond that, the values rest on one solver.
- **Not yet claimable as new:** please search OEIS for both sequences. The web search found nothing, and OEIS blocks automated lookups.

## Update after V85 (13 December 2026)

- **Your audit is recorded verbatim in V85.**
- **CP-SAT independently confirms:**
  - d > 0: 1, 3, 7, 11, 17, 22, 29, 37, 45 (n ≤ 9);
  - d ≠ 0: 1, 3, 6, 10, 14, 20, 25, 32 (n ≤ 8).
- **Still single-solver:** 53, 63 (d > 0) and 39, 48 (d ≠ 0).
- **Suggested:** submit the doubly confirmed terms to OEIS now, with the definition explicit. Add the rest once a certified SAT proof agrees.

## Update after V86 (13 December 2026)

- **Step 2 of the generality plan: the engine now sets itself up** from a list of forbidden configurations alone. It finds the symmetry groups we used to give it by hand, and sometimes more.
- **As frozen, it matched the hand setups on 3 of 7.** After one exploratory fix (use every subgroup when the group is small) it matched on all 5 small-group instances. It still loses on rectangle-free grids (huge group; picking the right subgroups is the open problem) and on x + y = 3z (needs the quotient, which the format can't see).
- **Suggested next:** step 3, letting the engine allocate its time across moves, plus a general way to choose subgroups in large groups. Your collaborator would like problems outside combinatorics later.

## Update after V87 (13 December 2026)

- **The fair test has been run:** nine problems we didn't pick to suit the engine, with three methods at 25 s each. CP-SAT beat or tied the engine on every one. Symmetry helped only on the square-free grid and the cap set.
- **Two deviations, both logged:** a crash before any result was written, and a broken local-search baseline, rerun correctly.
- **Suggested next:** structural operations as additions to CP-SAT, for example searching only within symmetric families. Is that the direction you'd like to take?

## Update after V88 (13 December 2026)

- **Following your direction, V88 studies why symmetry stops short, using exact calculations.**
- **Usually symmetry wasn't the limit.** The optimum is symmetric in all 21 proved small cases, and also at corner-free 10–11 and no-three-in-line 12. The engine's heuristic search inside the family was the weak link.
- **In huge groups, the right symmetry exists but isn't sampled.** For rectangle-free 13, the single cyclic-shift symmetry gives the optimum, 52, in 1 s.
- **One genuine ceiling:** square-free 9 × 9 (every symmetric family ≤ 49; 50 exists).

## Update after V89 (13 December 2026)

- **Rectangle-free 13 reaches the optimum, 52, with no hand-picking,** using exact symmetric solving and semiregular symmetry selection.
- **Cap set regressed** (42 → 38).
- **Square-free 9 × 9:** optimum 51 proved; symmetry tops out at 49.

## Update after V90 (13 December 2026)

- **Theory audit of the elementary operations** for use beyond combinatorics; see `V90/OPERATIONS_MAP.md`.
- **The first domain is to be chosen with the collaborator.**

## Update after V91 (13 December 2026)

- **First non-combinatorial test:** a universal operation menu, with failure witnesses choosing among the operations, run on points on a sphere and Lennard-Jones clusters.
- **Results:** it beats plain restarts. Specific witnesses (saddles) choose well; the witness rules must escalate when their operation fails. Details are in `V91/V91_REPORT.md`.

## Update after V92 (13 December 2026)

- **The unified "everything in it" engine was built and tested.** It is not the strongest system:
  - **combinatorial:** essentially CP-SAT with overhead;
  - **continuous:** worse than the simpler V91 engine.
- **Diagnosis and a concrete fix plan** are in `V92/V92_REPORT.md`.

## Update after V93 (13 December 2026)

- **Combinatorial:** the unified engine now matches CP-SAT on values (cap set reaches the optimum, 45), and proves much tighter upper bounds than CP-SAT alone.
- **Continuous:** recombination was the cause of the regression. V91 B2 remains the best continuous engine.

## Update after V94 (13 December 2026)

- **The selection rule now gives unproductive operations almost no time,** without switching any off.
- **Next:** the collaborator chooses stretch problems.

## Update after V95 (13 December 2026)

- **Thomson N = 100–200 and job-shop benchmarks are done.** Details are in `V95/V95_REPORT.md`.
- **Next:** law discovery (V96), then an olympiad transfer test (V97).

## Update after V96 (13 December 2026)

- **Law discovery: 10 of 12 exact laws** from data plus units, scored only on extrapolation. Details are in `V96/V96_REPORT.md`.
- **Next:** the olympiad transfer test (V97).

## Update after V96b (13 December 2026)

- **Law discovery on laws I did not choose: 10 of 20 exact.** Details are in `V96b/V96b_REPORT.md`.
- **Next:** the olympiad transfer test (V97).

## Update after V97 (13 December 2026)

- **Olympiad test, EGMO 2026 Day 1:** P1 solved, P2 half, P3 answers with an incomplete proof. Not independently graded.
- **The stretch list chosen by the collaborator is now complete:** Thomson, job-shop, law discovery and olympiad.

## Update after V98 (13 December 2026)

- **Certified elimination is back,** following the V76 save point: failures that prove an operation family cannot work, and name what is missing.
- **It doesn't raise the number of laws found;** it explains the failures exactly. Details are in `V98/V98_REPORT.md`.

## Update after V99 (13 December 2026)

- **The loop is closed:** certificate → generated operation → retry. Fresh holdout 11 of 20 (V98: 10); 3 of the 7 laws certified in V98 are now recovered.
- **Laws two compositions deep remain open.** See `V99/V99_REPORT.md`.

## Update after V100 (13 December 2026)

- **Abstractions are now objects.** A certificate decides whether a level can help; a bridge is built from the witness and reused.
- **The fresh score is unchanged** at 12 of 20.
- **Velocity addition is solved at level 2,** and nine laws are proved beyond the bridge level.
- **Reuse needs transport between representations.** See `V100/V100_REPORT.md`, `THEORY_V100.md` and `AUDIT_V100.md`.

## Update after V101 (13 December 2026)

- **Generated level-2 objects are now in place.** Bridges are discovered numerically from the witness; transformations are accepted only on certified progress.
- **Fresh holdout:** 13–14 of 20, against 9 for V99.
- **The report ends with the complete list of what is not implemented** (`V101/V101_REPORT.md`).

## Update after V102 (13 December 2026)

- **The sign fix cured both wrong laws.**
- **No fresh gain:** 14 and 13 against V101's 15 on 19 new laws, because the engine is now limited by naming time.
- **The complete not-implemented list** is in `V102/V102_REPORT.md`.

## Update after V103 (13 December 2026)

- **Naming by defining relations:** 8 of 12 new laws, against 7 for V102, with no wrong laws.
- **The complete not-implemented list** is in `V103/V103_REPORT.md`.

## Hand-over for a new chat (13 December 2026)

- **Read `NEW_CHAT_HANDOVER.md` first.** It covers the whole project, the olympiad test, the diagnosis (three separate engines) and the proposed general engine.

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
