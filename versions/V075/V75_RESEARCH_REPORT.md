# Shape of a Problem · V75
## When does the next question force today's choice?

12 December 2026 · Internal research · [Try the example](V75_Choice_Lab.html) · [Proofs](V75_THEOREMS.md) · [Transfer review](TRANSFER_REVIEW.md) · [Replay](README.md) · [Handover](CONTINUE_FROM_V75.md)

**A local choice can be forced because the alternatives would leave no first question that works for the whole problem.** V74 illustrated a count forcing an exceptional answer. V75 removed the named exception. In 108 solvable problems, 3,553 inputs initially allowed several answers. Of those, 2,886 had to receive the same answer in every valid two-question plan. Global counts alone revealed 411. Combining them with a test of which inputs can share an answer revealed 2,803.

This is an exact comparison within a supplied binary question language. The most effective general-purpose method tested for finding every forced answer was to compute which questions and answers could coexist directly. Inferring necessary conditions first lost time.

## 1 · A small example

Eight inputs need labels A, B, C or D. A question can ask for the parity of any subset of the three input bits. Each branch may ask one more such question. The ties are the first and fourth rows.

| Input | Allowed | Assignment I | Assignment II |
|---|---|---|---|
| 000 | A or B | A | **B** |
| 001 | B | B | B |
| 010 | C | C | C |
| 011 | A or B | B | **A** |
| 100 | A | A | A |
| 101 | C | C | C |
| 110 | D | D | D |
| 111 | D | D | D |

Both assignments use each answer twice. Even the four pairs of inputs can each be isolated by two parity questions. But a plan has to start with **one question shared by every input**. It cannot split an equal-answer pair because all four leaves are needed for the four different labels.

Assignment I has no such opening question. Assignment II has exactly one up to reversing the reply. Ask whether the first two bits differ. On reply zero, read the first bit to distinguish B and D. On reply one, ask whether the first and third bits differ to distinguish C and A.

Thus the engine can determine the two ties without a preferred label, a supplied root or an exceptional row. [Try all seven possible openings](V75_Choice_Lab.html). This example was constructed after the main run to isolate the effect.

## 2 · What the engine was given

Each fresh case supplies all acceptable labels for every binary input of width four through seven. The grammar permits constant answers, parity questions, branching and at most two questions on any path. It supplies no task name, hidden coordinates, desired counts, winning question or preferred output. Both child questions and all leaf labels must be found. The initial mathematical representation and the new inference algorithms were human-designed or assistant-designed. The engine searches within them.

The [primary plan](PLAN.md) precedes scoring. The 192 distinct tables have 11,520 input rows. Half are designed controls with overlapping answers, optional labels, noisy choices and deliberately incompatible pairings. The other half use integer decisions about prices, medians, remainders, nearest centres, transport and balancing. Related cases share formulas. They are neither independent observations of human problems nor blind tests of creativity.

## 3 · What information forced the choices?

A depth-two parity tree divides the cube into four equal groups, allowing early answers to be repeated. Each label must occur a multiple of a quarter of the time. First we checked each label's possible frequency range separately. Then we tested groups of labels jointly using Hall's matching condition. Ordinary maximum flow and its residual graph confirmed the same feasible frequency vectors and row choices on all 192 cases.

A second condition asks whether a given answer can legally cover a whole quarter through a specified input. The quarter must be describable by two independent parity equations. That uses the arrangement of inputs as well as their number. Alternating the two tests can reveal further obligations after earlier deletions. Finally, an exhaustive reference retained every answer that occurs in at least one valid tree.

| Method | Newly fixed rows on solvable tasks | Tasks with a new fixed row | Infeasible tasks detected out of 84 |
|---|---:|---:|---:|
| Individual count bounds | 387 | 28 | 29 |
| Simultaneous counts | 411 | 28 | 30 |
| Local quarter condition | 2,615 | 92 | 63 |
| Alternate local and count checks | 2,803 | 94 | 67 |
| Exact two-question support | 2,886 | 101 | 84 |

The final three rows were explored or audited after primary scoring. All inferences were checked against exact support. A task with no valid plan contributes zero forced decisions. Counts refer to rows originally offering more than one label. The other 667 ambiguous rows genuinely had different answers across valid plans. Even when several frequency vectors were feasible, the simultaneous count test forced 21 choices in six solvable cases. It never needed to be told which input was special.

**Worked integer case.** Assign each integer from 0 to 15 to a nearest centre among 2, 6, 10 and 14. The ties are 4, 8 and 12. Under the two-question limit all four centres must take four inputs each. The first eight integers can use only the first two centres, filling both. So 8 must go to 10. The count interval for a single centre misses that particular deduction. This is mixed_cells_4_0 with centres named in geographic order.

## 4 · Where local reasoning stops

The alternating test recovered 97.1% of the decisions fixed by every tree, leaving 83 unexplained. We characterised a further intermediate stage, allowing any partition into four legal affine quarters. It explains 65 more. The remaining 18 choices require asking whether a common opening question exists. These 18 occur in only three designed cases.

| Requirement | Cases still possible |
|---|---:|
| Joint count assignment | 162 |
| Alternated local and count checks | 125 |
| Actual partition into four legal quarters | 124 |
| One shared first question and valid children | 108 |

Sixteen impossible cases admit a complete partition but no shared question. All sixteen belong to the deliberately constructed matching family. The complete partition result is a diagnostic calculated using the exact audit and the classification below. It is not a separately timed search competitor.

**Theoretical result.** With at most three distinct answers, a legal partition into four affine quarters always gives a two-level parity tree for the same output function. With four distinct answers this can fail. Every such failure can be expressed using just three combined bits, regardless of the original width. On those three bits it becomes a pairing of eight points with no common first question. Of the 105 possible pairings, 56 have this defect. See [proofs and scope](V75_THEOREMS.md). This is an internal derivation within established work on affine partitions. No claim of priority.

**Transfer limit.** On the 44 solvable mixed tasks the count check fixed 35 of the 432 forced choices. The local test fixed 406, and combining them fixed 418. The remaining 14 required globally compatible quarters. The last shared-question distinction added none on this subset. On the 64 solvable controls the combined test fixed 2,385 of 2,454. The evidence for local grouping is much broader here than the evidence for the final shared-root effect.

## 5 · What did it cost?

**Finding one plan or rejecting the task.** Median total milliseconds in three order rotations. Each timed pipeline pays for its preparation, attempted fits and final checks on every row of a positive plan. All constrained arms have the same capability.

| Method | Feasible /192 | All cases ms | Same 108 successes ms | Pair fits |
|---|---:|---:|---:|---:|
| Direct packed question scan | 108 | 513.15 | 163.16 | — |
| V74 coverage screening | 108 | 25.48 | 13.52 | 634 |
| V74 screening plus learned conflicts | 108 | 24.82 | 13.33 | 437 |
| Individual counts then screening | 108 | 40.91 | 23.29 | 466 |
| Simultaneous counts then screening | 108 | 40.47 | 23.74 | 466 |
| Flow then screening | 108 | 52.07 | 31.97 | 466 |
| Unrestricted lookup | 192 | 1.49 | 0.77 | — |

The primary speed comparison was negative. Joint counts reduced fits from 634 to 466 but increased total time by about 59%. On successes they saved just one fit. A repetition of the shallow scan after narrowing and a second compilation are charged. In the later local experiment, screening took 27.29 ms, the local pipeline 211.83 ms and alternating checks 287.59 ms. These filters do not justify routine use for finding one plan here. Direct lookup is a strong alternative if a full table is already available and the depth restriction is lifted. Its worst-path raw readings summed to 575 on the common 108 versus 353 for screening. A parity question may combine many bits.

**Finding every possible answer.** In a separate exploratory comparison, retaining compatible second questions in packed bitsets recovered every supported label and every valid first parity in 191.70 ms. The independent exhaustive reference took 570.01 ms. Local geometry alone took 194.88 ms and alternating passes 281.78 ms with weaker outputs. A precomputed index of all affine quarters cost 5,117 ms if rebuilt per case. A model charging one build per width gives 121.22 ms for the local condition alone, compared with 184.99 ms for the exact method with the same reuse allowance. This is an amortisation calculation, not an observed production speedup. See [measurement details](README.md).

## 6 · Olympiad transfer and decision

We preselected IMO 2020 Day 1, froze three written proof attempts and then compared them with the official shortlist. The geometry proof identified a circumcentre, the inequality used weighted AM–GM and the colour problem paired complementary weights and used an Euler circuit. All three have internally complete candidate proofs. Published approaches substantially overlap. The pairing was sufficient and was never proved necessary. The manual exercise supplies no independent grade or evidence that V75 improves Olympiad performance. The engine did not solve the contest. See the [frozen attempts](ATTEMPTS.md) and [review](TRANSFER_REVIEW.md).

**Decision for V76.** Keep the direct all-answer method as the exact reference. Keep counts and local certificates for explanation and for cheaper access models that still need testing. Next, test whether the engine can discover a suitable grouping when the questions are not supplied as parities. The important gap is how the allowable group shapes are chosen. [Continuation](CONTINUE_FROM_V75.md) retains previous losses, the closed exact-cover policy, Qwen pause and separate human pilot.
