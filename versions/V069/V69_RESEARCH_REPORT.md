# Shape of a Problem · V69
## What can a failure tell us to try next?

12 December 2026 · Theory and executable discovery · Internal results

**The strongest observation was that a failure can specify a property of the missing move.** In the binary model below, at least one observation in any successful repair had to return an odd total on a particular set of states. When the existing operations could never do that, the same evidence ruled out every simple additive repair. The engine then searched a larger, supplied vocabulary.

**The weakest link was deciding which question to ask.** A rule based on how much one favourable answer could resolve lost to conventional balanced search. We proved a family where that rule needs exponentially many more answers than a simple fixed order. A separate failure showed that perfect verification inside a model can still deliver the wrong answer for the actual task.

[Interactive example](V69_Failure_Lab.html) · [Proofs](V69_THEOREMS.md) · [Main protocol](PROTOCOL.md) · [Follow-up](LIFT.md) · [Replay](README.md) · [Prior methods](SOURCES.md)

## 1 · The two-part proposal

The researcher suggested separating the small vocabulary of elementary moves from the way a solver learns from a failed attempt. We tested the two components separately. V68 had protected classes from spurious distinctions, with the meaning of protection supplied in advance. V69 asks how much of that meaning can be learned from examples and what to do when the current observations cannot implement it.

The solver sees anonymous states, two kinds of arrows and one yes/no reading at each state. It can follow arrows, read a bit, compare two readings, cancel by XOR, repeat and collect several results into a tuple. Equal tuples mean interchangeable states. A simulated teacher answers “same” or “different” for a requested pair. The solver never sees the hidden basis, intended classes, number of classes or winning expression in the question trial.

A first test used binary configurations, pairs of vertices viewed as edges, and deterministic state machines. There were 27 presentations, three widths from 4 to 6, with five objectives each. Objectives ranged from one class to separate classes for every object. Some different generating lists encode exactly the same answer. These are related, designed cases sharing a binary interface. They do not constitute 135 independent tests of general mathematical creativity.

## 2 · A failure that cannot be explained by one pair

In recorded case 69240_2 the first three observations already distinguish all five states. The target requires just states 1 and 2 to be grouped. The table shows the move discovered at the last repair.

| State | Read now | After 0 | After 1 | After 00 | After 1 XOR after 00 | Output tuple |
|---|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 1 | 0 | 1 | 001 |
| 1 | 1 | 0 | 0 | 1 | 1 | 101 |
| 2 | 1 | 0 | 1 | 0 | 1 | 101 |
| 3 | 0 | 1 | 1 | 0 | 1 | 011 |
| 4 | 0 | 0 | 0 | 0 | 0 | 000 |

The comparison of 1 with 2 and the comparison of 0 with 4 have the same pattern of changes in the old columns. Any XOR combination that groups 1 with 2 also groups 0 with 4. Therefore a successful repair must include a reading that changes one comparison without changing the other. Equivalently, its sum over {0,1,2,4} must be odd.

The solver pushed that four-state requirement through the arrows. Following arrow 0 twice satisfies it. The final output uses the first two readings and the XOR shown above. This is an example of an obligation specifying the next experiment. The engine discovered the states, word and combination. We supplied the parity language and search algorithm. If arbitrary lookup tables were allowed, five distinct rows could simply be recoded.

There were 375 repair steps on the main grid. A later audit found 27 where **no pair of identically observed states with different targets existed**. These occurred on the state machines and all needed at least four states for a parity witness. The repair routine returned 99 witnesses involving more than two states overall. A larger witness is sometimes convenient even when a simpler one exists. The proof note gives a family needing arbitrarily large witnesses.

## 3 · Learning the objective

Two example answers were charged at the start. The frozen endpoint was exact recovery after at most 12 paid comparisons, with abstention if multiple legal interpretations remained. A continuation to 64 measured completion. The word span was generated without knowing any objective. Under the grammar promise the learner can represent the remaining interpretations by the span of known equalities and residual directions already known to differ. Every unresolved pair has two explicit compatible interpretations that disagree on it.

| Method | Exact by 12 | Exact by 64 | Total paid answers through completion or cap |
|---|---:|---:|---:|
| Unrestricted equivalence closure | 36 | 98 | 4,403 |
| First unresolved under the grammar | 88 | 135 | 1,888 |
| Largest unresolved bucket | 89 | 135 | 1,897 |
| Failure score | 85 | 135 | 1,966 |
| Balanced search over distinct partitions | **91** | **135** | **1,878** |

The exact teaching bound shows that only 94 of the 135 targets could even have been specified by 12 optimally selected examples from scratch. This is an upper ceiling, without giving the learner that knowledge or accounting for an unhelpful initial pair. The sum of the per-task minima was 1,654. Balanced search beat the failure score on 27 tasks, lost on 20 and tied on 88 in paid comparisons. Reaching the minimum happened more often for the failure rule (73 versus 65) yet its larger losses dominated. Excluding the first presentation after a scoring correction gives 82 versus 87 recoveries out of 130 at the main endpoint. See [errata](ERRATA.md).

| Domain, 45 tasks each | Failure by 12 | Balanced by 12 | First unresolved by 12 |
|---|---:|---:|---:|
| Binary configurations | 24 | 29 | 28 |
| Edges | 28 | 30 | 28 |
| State machines | 33 | 32 | 32 |

At the small machine sizes the entire observable space modulo constants was available. Every set partition was expressible. The model then offered no general reduction in the necessary comparisons. No method received a hidden routing label.

### Why the question rule lost

The failure score maximizes how many pending pairs would be settled by a “same” reply. It overlooks how often that reply will occur. On task 69062_2 the first 32 answers were “different”. The method needed 38 answers overall, versus 13 for balanced search. A separate constructed family of dimension d forces the failure score to spend 2^(d−1)+d−1 answers where first unresolved takes 2d−1. Both see the same ordering and two initial answers. The code checked d=2 through 8, ending at **135 versus 15**. The general proof is in section 2 of the proof note. This family was designed after scoring and did not change the primary result.

### The model can be wrong

All methods detected the 27 directly contradictory transcripts. Under the grammar, all four restricted methods rejected the nine overt impossible groupings when the initial two labels exposed the issue. The same nine hidden targets also appeared with ordinary seed pairs. Each silently joins a single pair and keeps all others apart. No additive tuple on the full cube can do that.

On **all nine silent controls** every restricted learner eventually inferred a unique but incorrect in-language answer. Unrestricted closure abstained at 64 in each case. We fed only the recorded predictions from the guided and balanced learners into two builders. All 135 legitimate tasks reconstructed correctly for each combination. The same pipeline passed its conditional proof checks on all nine wrong predictions for each combination. For one case this happened already by 12 questions.

If even one unobserved pair may be exceptional, confirming the singleton relation in the worst case requires asking about every pair. The final proof in the note gives this lower bound and a sampling alternative under an explicit error-density promise. Internal consistency alone cannot certify the grammar assumption.

## 4 · Choosing a move from a failed expression

For this diagnostic every method starts from the full required relation. We measure how to construct it separately from how to learn it. With the same vocabulary, a failed expression yields an even set of states whose current readings all sum to zero, but whose target has two classes of odd multiplicity. A successful new reading must break that parity. The engine follows this obligation backwards through possible reading expressions and retains independent intermediate obligations.

| Construction from the required relation | Columns retained in total | Action applications | State entries read in actions | Build + check, ms |
|---|---:|---:|---:|---:|
| Breadth-first distinct words | 562 | 634 | 14,820 | 26.76 |
| Incremental forward basis | 531 | **618** | **14,740** | 26.37 |
| Full forward basis then solve | 675 | 1,350 | 28,230 | **19.65** |
| Repair from the failed parity | **510** | 2,706 | 20,535 | 31.46 |
| Reuse previously paid forward basis | 675 | 0 new | 0 new | 13.18 marginal |

All solved the 135 in-language tasks. The first two and guided repair attained the minimum possible maximum word depth on every task. Full saturation and reuse did so on 128. All five proved the nine overt full relations impossible in this language. If knowledge acquisition already built the forward basis, using it again is the natural conventional comparison. The guided search retained fewer columns and still took more work. It beat the incremental basis on action count in zero cases and tied in 27.

## 5 · A second experiment where the operation itself has to change

The original grammar cannot distinguish one pair while preserving all its translates selectively. After seeing that failure we froze a separate experiment. We permitted all 16 binary truth tables on pairs of linear readings, one layer only, followed by XOR and tuple formation. A failed parity witness rules out every additive gate. Only gates with an interaction between their arguments can change its result. The specific truth table, inputs and subsequent combinations are constructed by search. The layer, admissible arguments and preservation requirement were supplied.

On a full d-dimensional cube the new targets merge parallel pairs precisely inside a hidden affine region of dimension r. An affine region is a translated linear subspace. An internal proof shows the exact minimum number of new gate columns is d−r. It also shows why **any** available gate that both breaks the current failure and individually preserves the requested matches makes one independent step toward that minimum. The proof is specific to this family.

| Method on 54 fresh designed cases | Cases at minimum gates added | Gates added | Candidates tried | Build + check, ms |
|---|---:|---:|---:|---:|
| Generic gate enumeration | 17 | 243 | 57,924 | 159.31 |
| Break current failure only | 25 | 150 | 119,676 | 118.87 |
| Break failure and preserve matches | **54** | **102** | 97,387 | 101.15 |
| Conventional quadratic monomials | 17 | 243 | 243 | 57.15 |
| Direct algebra with the parallel-pair assumption | **54** | **102** | 102 | **28.93** |

Twelve cases needed no addition. On the 42 that needed a change, the corresponding minima counts were 5, 13, 42, 5 and 42. The endpoint counts columns acquired, including those later unused. Counting only gates referenced by the final tuple changes the five minimum counts across all 54 to 18, 28, 54, 18 and 54. The preservation rule matched the specialist's output size but cost more to search. This is an expression-size gain over unguided construction.

All nine earlier exposed controls could be represented in this new grammar when the full relation was supplied. This does not fix the silent detection problem. Twelve additional impossible cases request three protected parallel pairs at three corners of a square while separating the fourth. All were mathematically impossible in one layer. Generic enumeration, failure-only search and quadratic expansion proved all twelve impossible. The preservation-constrained and specialist implementations **abstained on all twelve**. The former used 147,580 candidate trials on these exits. The stronger constraint helps generate economical solutions here, while exhaustion of its restricted search alone proves less.

## 6 · Cost and evidence boundaries

The primary run took 4.60 s on one host including control tasks, compilation, scoring, checks and trace generation in the timed portion. Preparing all inputs took 8.32 ms. The initial forward basis over 27 presentations took 1.42 ms and 270 actions, reused across tasks. The explicit balanced baseline additionally spent 2.18 s constructing its catalogues of up to 2,825 distinct partitions. On 135 main tasks the guided question policy used 210.60 ms to decide, 0.22 ms for simulated replies and 206.69 ms for independent endpoint checks. Balanced search used 136.79, 0.19 and 202.14 ms respectively, excluding catalogue construction. First unresolved under the grammar used 149.66, 0.17 and 197.28 ms. When actual answers are cheap the extra compilation matters. When answers are expensive the number of questions matters. No external teacher time was assumed.

All bit coefficients are exact. State masks used up to 64 bits. The largest explicit candidate bitset needed 2,825 bits. The largest observed optimal depth was four. Construction costs include unsuccessful attempts and checking. Gate comparisons count one paired truth-table candidate per trial and timing per full run, including reconstruction of the raw basis for every arm. Timings vary by host and are descriptive. The numeric models exclude the human cost of choosing the grammar and proof. See [accounting](ACCOUNTING.md) and [reproduction](README.md).

The independent audit generated all reachable readings and closed them under binary sum and tuple formation. It checked 14,677 replies, 12,932 disagreement questions, all 135 certificate minima against the induced partition order, and 410 shortest-word or impossibility checks including controls. A separate small census compared the exact teaching formula with exhaustive identifying sets on 1,599 target/domain pairs. Gate audits independently evaluated outputs and checked 273 nonempty merging patterns in dimensions 2 through 4. This is internal validation of a designed experiment.

## 7 · Decision

Keep the two-part research hypothesis and make its input assumptions explicit. Failure can constrain the next move, while the task specifies what a repair must preserve. Retire this particular question score as a default. Preserve balanced and ordinary algebraic baselines. Study how to tell when the operation vocabulary or the equivalence objective is wrong before spending the next budget. The original V65 stop and Qwen pause remain in force. The human pilot remains separate.
