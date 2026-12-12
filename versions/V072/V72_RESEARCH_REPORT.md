# Shape of a Problem · V72
## Can a failure tell us which question to invent?

12 December 2026 · Internal experiment and proofs

**The solver can now start from equations, find situations that defeat its current answer and combine simple readings into a question that survives every legal situation.** In one case it discovered a four-input parity after seven failures. More generally, a plan of bounded depth can only encounter a bounded number of independent failures if it preserves earlier examples.

The cost result was mixed. On 65 comparable cases, combined questions reduced the sum of worst-case decision counts from 124 to 81. When charged for every original reading, the best combined plans still needed 124. The fastest tested method on the small two-question tasks was conventional elimination of the hidden variables followed by search on the visible patterns.

[Try the recorded example](V72_Question_Lab.html) · [Proofs](V72_THEOREMS.md) · [Plan](PLAN.md) · [Replay](README.md) · [Sources](SOURCES.md)

### 1 · The question constructed from seven failures

The researcher suggested starting with what a proof must establish, then trying a few elementary operations under that requirement. V70 used this idea to find a missing integer in a divisibility proof. V71 allowed several valid answers, supplying a complete table of possible situations. V72 removes that table as an input.

In case **pick_three_6**, the solver sees six binary readings of ten hidden bits. The rules forbid individual choices A, B or C in certain situations. Every situation allows at least two choices, so every pair of situations shares an answer. The solver initially tries constant answers and finds a different counterexample to each.

Suppose a question will select B for an even sum and A for an odd sum. The engine has to choose which readings to include. Whenever B fails, the selected readings must sum to an odd number on that example. Whenever A fails, they must sum to an even number. Each counterexample gives an equation for the unknown combination. A failed proposal can therefore eliminate many other proposals at once.

| Attempt after ruling out constants | Readings combined by XOR | Result |
|---|---|---|
| 1 | 4 | B fails in situation 848 |
| 2 | 3, 4 | B fails in situation 560 |
| 3 | 3, 4, 6 | B fails in situation 536 |
| 4 | 2, 3, 4, 6 | B fails in situation 772 |
| 5 | **2, 3, 4, 5** | **Both replies verified** |

The working question asks whether an odd number of readings 2, 3, 4 and 5 are on. If yes, choose A. Otherwise choose B. Independent evaluation checked all 1,024 situations and confirmed that no parity using fewer than four readings can work. The interactive lab lets you change the combination, try different answers and replay the failures.

We supplied XOR, the input equations, the possible outputs and the procedure for fitting a question. The engine found the coefficients and branch answers. The selected combination was absent as an explicit instruction. The controls were constructed from binary algebra, so this demonstrates discovery inside a deliberately compatible vocabulary. It leaves open how to invent that vocabulary.

### 2 · A bound on how much failure can teach

Consider a plan that asks at most d combined questions and must avoid forbidden resources. For a choice, the resource is the option itself. For an assignment or route it is an edge. Write p for the number of available readings.

**Each newly rejected plan that respects the earlier examples must reveal an independent constraint for at least one resource.** In the binary model the upper limit per resource is the number of different products of up to d distinct readings, counting the constant. The proof uses the fact that a branch condition is a product of the tests leading to that branch. At depth one, keep the constant and the individual readings. At depth two, include every pairwise product.

| Available readings | One question | Up to two questions |
|---:|---:|---:|
| 6 | 7 | 22 |
| 24 | 25 | 301 |

These are upper bounds on independent constraints **per resource**, not measured runtimes. The total bound is the sum across resources. A more exact formulation, a worst-case construction and a proof for other test degrees appear in the [theory note](V72_THEOREMS.md).

This also gives a constructive alternative to repeatedly asking for a counterexample. From each rule, find situations whose readings span the relevant products. If a candidate of the allowed depth passes those tests, the proof guarantees it passes every situation. The stored examples can be reused for different candidates. A larger grammar may require more examples. Using only degree-one examples to validate a two-question plan can miss an error.

### 3 · Starting with rules instead of a complete table

We froze 90 small tasks across selection, perfect matching and directed routing. Each had 7, 9 or 10 hidden bits and 4, 5 or 6 visible readings. We also tested 30 larger specifications with 64 hidden bits and 24 readings. They include ambiguous observations, impossible tasks, irrelevant or contradictory rules and cases designed to require multiple answers. The same constructions appear in related encodings. These are internal tests.

A leaf claims one output works for every situation giving its sequence of replies. The verifier combines those replies with each relevant denial rule and solves binary equations. A consistent system supplies an actual counterexample. If every relevant system is inconsistent, the leaf is certified. The verifier never hands the learner a minimal group of failures. The algorithm must acquire and shrink those groups itself.

On the 90 small tasks, 66 admitted a correct plan based on the original readings, including ten constants. Twenty-four were impossible even with all readings. The following methods agreed on the minimum worst-case depth or impossibility.

| Primitive questions, 90 cases | Rebuilds | Acquired situations | Median construction + check |
|---|---:|---:|---:|
| Rebuild after first failure | 1,012 | 922 | 318.24 ms |
| Collect one failure per failing leaf | 564 | 1,196 | 88.90 ms |
| Continue inside a leaf until solved or contradicted | 426 | 1,237 | 110.07 ms |
| Solve subproblems directly from equations | — | — | 77.87 ms |
| V71 full table with dynamic programming | — | 49,920 | 300.59 ms |
| V71 specialist cascade on full table | — | 49,920 | 804.24 ms |
| Merge equal readings after full enumeration | — | 49,920 | 226.72 ms |
| Project rules onto visible readings first, added later | — | — | **23.47 ms** |

The first learner found the fewest examples but rebuilt too often. The joint method obtained 961 minimal conflicts, 217 of size three and two of size four. It saved rebuilds but cost more than simple batching. Its conflicts are useful explanations. This run gives no reason to make it the default for speed. The last row was introduced after seeing the primary scores and is a diagnostic comparison.

Forcing the first available output on each hidden situation changed the problem dramatically. It left only three of the 66 feasible instances solvable. Different hidden situations can give the same visible readings. They may share an acceptable answer even when a separately chosen preferred answer differs. This artificial restriction should not be used as the main baseline.

### 4 · The new question as an object

We allowed the solver to ask one XOR question. It could try the possible branch answers in a fixed order and infer the question from failures, or reason directly about all failure regions.

| Combined question, small bank | Total median ms | What was processed |
|---|---:|---|
| Learn from individual failures | **18.74** | 414 failures, 495 verifier calls |
| Direct linear algebra on failure regions | 24.72 | 3,199 generating points |
| Try individual parity masks with the verifier | 36.85 | 8,422 verifier calls |
| Enumerate hidden situations then scan visible patterns | 216.84 | 49,920 situations |

Ten constant answers and 29 nonconstant one-question plans succeeded. Seven of the 29 had required more than one original question. On 51 the one-question grammar failed. Twenty-seven of those still admitted a deeper primitive plan. The 18.74 ms result includes checking the proposed answers and the inconsistency certificates for rejected output pairs. Some other methods establish negative results by exhaustive search, whose separate audit is excluded from their timing. This is a comparison of local implementations.

**Large bank.** Without enumerating the 2⁶⁴ hidden assignments per instance, the learner found three constants and nine single-question solutions across 30 tasks. The other 18 had checkable proofs excluding a single parity. No claim about deeper solutions on those 18. There were 447 counterexamples in total, no cap exits. The individual-failure method used 17.93 ms across the bank and direct failure-region processing used 130.30 ms. No large full-table method was run.

For example, on pick_three_24 the learner used 23 counterexamples and two final successful checks. It combined readings 3, 5, 7, 8, 9, 11, 12, 14, 15, 17, 21 and 24. An independent check confirmed that twelve was the minimum raw support for a single combined question on that instance. Compact linear rules make the large input tractable. This says little about unrestricted problems of the same nominal size.

### 5 · Can the solver choose its next question after hearing the first answer?

After the primary run we froze a [two-level follow-up](SECOND_PLAN.md). The second parity may depend on the first reply. The engine searches a common grammar with the choice of examples varied between arms. We added 36 designed cases based on three latent directions with several allowed outputs and possible overlap between rules.

| Minimum questions in this grammar | Original 90 | Further 36 |
|---|---:|---:|
| Constant | 10 | 0 |
| One | 29 | 11 |
| Two | 26 | 14 |
| No plan through depth two | 25 | 11 |

One original task, pick_overlap_5, had a valid four-question primitive tree but no two-question parity tree. The depth cap matters.

| Median ms, including positive checks | Original 90 | Further 36 |
|---|---:|---:|
| Enumerate all hidden situations | 254.16 | 2,776.42 |
| First failure only | 66.31 | 193.25 |
| One failure per leaf | 53.73 | 105.27 |
| Reusable tests from product spans | 48.11 | 72.70 |
| Conventional projection and packed search, added later | **39.06** | **57.48** |

For the further cases, the first-failure approach acquired 447 situations and the batch method acquired 510. The reusable method kept 1,436 distinct reading rows derived from 2,220 generating points, with only the necessary denials retained. That method performed fewer repeated candidate searches. Conventional projection won on these small observable spaces. Its current implementation stores bitsets of length 2ᵖ. We have not established a crossover where the representative method wins at larger p.

### 6 · Does a shorter plan actually save information?

On the 65 original cases with a plan through depth two, the comparison was as follows. Add the worst-case cost for each case, allowing free reuse of a reading within that case.

| Policy | Decisions | Original readings |
|---|---:|---:|
| Optimal primitive questions | 124 | 124 |
| First minimum-depth combined plans | 81 | 128 |
| Same minimum depth, then minimise original readings | 81 | **124** |

On 24 tasks the combined plan reduced the decision count. The extra cost in four first solutions was avoidable. A separate optimisation on the exposed cases cost 21.35 ms and matched the minimum primitive reading count on all 65. An ordinary solver can simulate a parity question by reading its inputs. The combined plans can help when decisions or native aggregate queries are expensive relative to reading bits. They do not demonstrate a saving in raw information. XOR computation and physical acquisition were not priced as free runtime improvements.

On the 12 successful large cases, minimising one-question support reduced 43 readings to 40 at a further cost of 147.47 ms. The original 13- and 12-input solutions on match_three_24 and path_three_24 both admitted 11. Optimality of the positive supports was independently checked. This extra optimisation can be more expensive than discovery.

### 7 · Return to V71 and the remaining gap

Using only the situations the solver had actually found, the V71 greedy lower bound at the all-zero reply pattern matched the optimal primitive depth in 27 of 56 nonconstant feasible cases for the first-failure run, 23 for batching and 25 for the joint method. More examples did not guarantee a better greedy certificate.

Separately, with the full small sets, we tested the bound in which an exceptional branch may require h more questions. Its upper bound was exact in 35 of 66 feasible cases, including ten constants. It was loose by up to five in the others. Both extremes occurred at primitive depth six. The theory note explains why.

The strongest result to carry forward is the link between the **operations allowed in a plan** and the **kind of evidence needed to certify every plan of that form**. The engine still relies on a supplied parity language and algebraic verifier. The next question is whether a certificate that parity has failed can cause the engine to construct a useful operation outside that language, while preserving the evidence already earned.

[Reproduction and audit](README.md) · [Claim ledger](CLAIM_LEDGER.tsv) · [V73 handover](CONTINUE_FROM_V72.md)
