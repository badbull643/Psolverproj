# Shape of a Problem · V73
## When can a failed question tell us what to build?

12 December 2026 · Internal results · [Try the operation lab](V73_Operation_Lab.html) · [Proofs](V73_THEOREMS.md) · [Reproduce](README.md) · [Handover](CONTINUE_FROM_V73.md)

**A failed proof can become an exact test for a proposed mathematical move.** In this binary setting a contradiction shows what an extra operation must change. Every relationship that already works adds a constraint on what it must preserve. Together these constraints let the engine construct a useful interaction without being told which inputs to combine.

The main limit came from comparing representations. With two possible final answers, adding one nonlinear operation and asking a second adaptive XOR question solve exactly the same tasks. The adaptive method can need fewer original measurements. And conventional algebra found the same repairs faster than explicitly following the failure witnesses.

## 1 · A worked discovery

The researcher's example of a dividing b and b dividing c begins with the need for a link from a to c. Introducing b=ar and c=bs exposes a missing multiplier. Substitution gives c=a(rs). V73 tests whether an analogous step can be automated when the needed information is a set of decisions. The engine does not receive divisibility as an inference rule.

Take the recorded case **mixed_toll_4_1**. Four bits a,b,c,d describe two tolls costing 2(a+2b)+2 and c+2d+2. A choice within one of the cheaper toll is allowed. Here 1 selects the first toll, 0 the second. There are sixteen input rows. Ten force a choice. The solver finds these four among them.

| Row | a | b | c | d | Required | a AND b |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| 3 | 1 | 1 | 0 | 0 | 0 | 1 |
| 8 | 0 | 0 | 0 | 1 | 1 | 0 |
| 10 | 0 | 1 | 0 | 1 | 0 | 0 |

Each input column has an even total. Adding a constant changes four rows or none. Every XOR combination therefore has an even total. The answer column has an odd total. **The next operation must contribute an odd total on these four rows.**

The engine checks the 16 ways of combining two bits. Eight can change the parity. With a final XOR correction they are equivalent here. For this case the engine finds a AND b and then fits the correction 1 XOR a XOR b. The result is simply “choose the first toll when a and b are both zero”. It works on all sixteen rows. A direct mathematical check is short. If a+2b is zero the first toll is minimal. Otherwise the first toll is at least four and the second at most five, so the second is within one of optimal.

This illustrates the gain from asking what is necessary. We need an acceptable choice. Reconstructing both prices or reproducing one arbitrary tie-breaking rule would add obligations. The [lab](V73_Operation_Lab.html) lets you try other repairs and see the remaining failures.

## 2 · What the engine actually discovered

V69 used cancellation to diagnose failure for a supplied grouping. V72 constructed linear questions from counterexamples. Here the new solver chooses an output pair, obtains forced replies from the acceptance relation and constructs two parity arguments and an affine correction. It receives a binary encoding, the operations XOR and composition, all two-input truth tables, and a human-written reduction to products. It receives no winning pair, input masks, truth table, completed answer pattern or count of useful products. The primary data are finite and fully provided. The counterexample versions see a growing training set during fitting, with the full specification available to the verifier.

The decisive distinction is between finding a reason for failure and accounting for **all** such reasons. An odd witness asks for a change. A cancelling combination with an even required total asks for preservation. For a fixed first parity these become ordinary linear equations on the second parity. The [proof note](V73_THEOREMS.md) establishes necessity and sufficiency. With the same free correction, eight surviving operations represent just one kind of interaction. The evidence identifies its required effect, not a unique name or pair of inputs.

## 3 · Capability on the frozen trial

The [primary protocol](PLAN.md) and generator were recorded before scoring. Ten methods ran on 144 new cases and 126 previously exposed V72 regressions, with four through seven input bits. The new cases include 80 algebraic controls and 64 integer and selection problems. Each family has related instances. These are designed tests with no blind human or model evaluation.

| Minimum requirement or obstruction | Algebraic | Mixed | New total | V72 |
|---|---:|---:|---:|---:|
| Some reading has no valid answer | 8 | 0 | 8 | 26 |
| At least three answers required | 8 | 14 | 22 | 41 |
| Constant works | 0 | 4 | 4 | 10 |
| Affine works, constant fails | 9 | 0 | 9 | 40 |
| One product repairs affine failure | 32 | 5 | 37 | 7 |
| Quadratic works, one product fails | 9 | 0 | 9 | 0 |
| A pair covers, every quadratic pair fails | 14 | 41 | 55 | 2 |

The table concerns the best **two-output** question after basic feasibility checks. Each column partitions its bank. A freely labelled two-level tree can go outside this classification. It solved 67 fresh cases including 17 of the 22 requiring at least three outputs. Those 17 comprise eight colour tasks, eight nearest-point tasks and one residue task. On old cases it solved 90, including two where some pair could cover but no pair admitted a quadratic. All 126 old tree verdicts agreed with all four previous runs.

**Transfer was limited.** The five new mixed repairs were two toll, two sharing and one delay task. The grammar missed every divisibility, carry and threshold case. Only 9 of 64 mixed tasks had a one-gate plan including four constants. Allowing a freely labelled second question raised this to 18. We reused a procedure across finite encodings. No general divisibility method, autonomous translation or benefit on open-ended mathematics follows.

## 4 · What did the discovery cost?

Median total milliseconds across three rotations. Each run compiles the same input, includes unsuccessful search, and evaluates each returned plan on the entire visible cube. The 101-case subset consists of affine failures with a covering pair. The common 37 are its one-product successes. A final column gives the sum of worst-case raw reads on those successes for the actual returned plans.

| Search | New solved /144 | All ms | 101 ms | 37 ms | Reads on 37 |
|---|---:|---:|---:|---:|---:|
| Constant or XOR | 13 | 5.81 | 4.02 | 1.36 | — |
| Enumerate parity pairs | 50 | 119.92 | 118.31 | 19.12 | 165 |
| Filter by one contradiction | 50 | 84.06 | 82.51 | 14.90 | 165 |
| Solve all witness constraints | 50 | 61.43 | 59.74 | 9.83 | 165 |
| Direct linear elimination for each first parity | 50 | 25.72 | 23.98 | 3.76 | 165 |
| Counterexamples with direct fitting | 50 | 39.06 | 35.95 | 11.77 | 165 |
| Counterexamples with witnesses | 50 | 52.50 | 49.59 | 15.62 | 165 |
| Two parity questions, same output pair | 50 | 240.49 | 238.79 | 26.24 | 151 |
| Any quadratic | 59 | 12.61 | 10.79 | 6.04 | 165 |
| Two questions, free leaf labels | 67 | 309.02 | 235.74 | 24.69 | 151 |

The first filter cut affine correction attempts from 210,524 to 82,575, with all parity pairs still visited. Full witness search used 4,892 dependencies and checked 46,173 equations across 4,376 first parities. Direct algebra tried the same number of first parities and added 27,611 product columns. Direct elimination was about 2.4 times faster overall. The witness method beat raw enumeration but lost its primary comparison against conventional algebra. All 101 initial odd witnesses admitted some local repair. Only 37 extended to a global one-gate solution. A single contradiction was a weak predictor of success.

The counterexample solvers paid for 1,132 direct and 1,130 witness-based refutations across new cases. They performed 15,123 and 15,104 row inspections during their verifier loops, plus final checks. They still compiled the full specification. Across the common 37 cases the first witness plans used 170 binary XOR operations and 37 products, compared with 98 XORs along worst paths for the paired trees. These are expression costs with free output relabelling. The unrestricted quadratic evaluator used 217 XORs and 157 coordinate products on the same 37. All those interpolants could be factored to one product each.

Generation of the whole benchmark, including loading the old banks, took 18.71 ms once. New cases contain 8,640 explicit rows. Input generation, independent audit and archive work are separate shared expenses. Per-method totals include the conversion to masks, no external data collection or natural-language parsing. The audit of all 2,700 records took 3.36 seconds, including 566,016 old hidden assignments and 3,240 counterexample replays. Negative verdicts were recomputed independently by exhaustive or linear tests. The wall times measure the local implementations, including differences in evaluation code. See [cost details](README.md) and [raw summaries](aggregates.csv).

## 5 · What a second question buys

For a selector bit x and two data bits a,b, the desired output is a when x=0 and b otherwise. The equivalent fixed expression is a XOR (x AND (a XOR b)). It depends on all three inputs. The adaptive plan reads x and then just the selected bit.

More generally let K be the least worst-path read count for a two-question plan using a common output pair, and S the minimum number of bits read by a fixed one-gate expression. On nonlinear tasks in the shared class,

$$K \leq S \leq 2K-1.$$

The first question is shared by both paths. A fixed formula can use their union. A selector between two disjoint parity blocks attains the upper bound for every K from two onwards. Thus an extra operation can compress question depth while increasing acquisition.

In a [secondary exhaustive check](SECONDARY.md), the minimum totals on the 37 cases were **165 fixed and 145 adaptive**. Seventeen cases had a strict adaptive saving, all algebraic controls. There was no such saving on the five mixed successes. The initial paired tree total of 151 was improvable. A second implementation confirmed the optima on all 44 nonlinear successes including regressions.

## 6 · Can we keep the old evidence?

Keep the old independent tests and add rows that supply independent missing interactions. For each output we record a denial whenever a reading makes it unsafe. Out of 9,386 fresh denials, a degree-one basis retained 1,892. Extending to degree two retained 4,856. On **106 of 144** cases there exists a one-gate plan passing all the smaller checks and failing the full task. This is an existence test for unsafe verification. It is not an error rate of the actual engine. The main trial checked every row.

The proof note gives an exact small separation. To certify that a single output indicator vanishes everywhere on four bits, ten carefully chosen zero tests suffice for one gate, and every set of nine can be fooled. Arbitrary quadratics require eleven. A degree-two basis is safe and sometimes larger than necessary. This suggests a more precise research question about the least evidence for a restricted grammar.

## 7 · Exploratory controls after seeing the scores

The [algebra-first control](CONTROL.md) interpolates a quadratic. A contradiction supplies an explicit witness ruling out every product sum. A rank-two result gives a one-product formula by factoring. A unique higher-rank interpolant refutes that language. Otherwise the method returns to exact search. Of the 101 eligible fresh tasks, 55 produced the stronger contradiction, 37 factored immediately, eight were unique higher-rank failures and one needed fallback. The fallback rejected that case.

In a separate rotation this took **10.68 ms** across all new cases, with direct search at 27.22 ms and witness search at 62.89 ms. On mixed cases the control took 5.32 ms against 14.18 ms for direct fitting and 3.13 ms for unrestricted quadratics. This method was chosen after seeing the first results. It merits a fresh test. A separate generated [counterexample](exception.json) proves why it must keep the fallback. The first completion has rank four, yet a different completion has rank two and works.

An unrestricted lookup baseline built a checked table for all 136 feasible new tasks in 8.64 ms, including all 64 mixed tasks in 3.98 ms. Full indexing reads all input bits. It used 197 total reads on the common 37 and 2,528 logical output bits for their tables, excluding metadata. This is a useful baseline when the complete relation is already available. It makes no compactness or query-depth promise. No general speed advantage is established.

## 8 · Decision

Keep the witness as a specification for the missing information and as a checkable explanation. Use algebra as a strong construction baseline. The most useful next test asks whether the solver can recognise when to change **which answers it allows itself to give**. On the present data, forcing a common pair blocks more mixed successes than any choice among the eight equivalent gates can recover. V74 should separate this issue from the choice of operation, and test the algebra-first approach on fresh partial requirements where one completion can be misleading.

The earlier losses remain part of the record. V65 stays closed. V69's model errors, V70's ordering losses, V71's specialist controls and V72's raw-read and projected-mask comparisons stand. Qwen stays paused and the human pilot remains with the researcher. See the [claim ledger](CLAIM_LEDGER.tsv) and [continuation](CONTINUE_FROM_V73.md).
