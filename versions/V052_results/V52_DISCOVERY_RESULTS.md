# V52 live results · What the token intervention changed

The Shape of a Problem · 12 December 2026 · Qwen2.5 7B

**The controller helped Qwen produce more usable answers in this run. The main bottleneck was choosing a good first measurement.** On the 16 unfiltered problems the intervention rescued four answers and spoiled one. Neither Qwen condition produced a shortest answer. Guided Qwen lost every shortest route during its first measurement on 14 of 16 problems. Conventional maximum-coverage greedy found a shortest answer on all 16.

## What was measured

The sender sees four bits. For each of the 16 possible states the problem supplies a set of acceptable answers. The sender must choose a short, fixed list of yes/no measurements. Two or more states producing the same message must share at least one acceptable answer. A **valid** list works on every state. An **optimal** list is valid and uses the fewest measurements among the 34 available expressions. Emitting four raw inputs always works, so validity alone is a low bar.

Each measurement takes three model-selected digits. The first two specify inputs. The third chooses an operation. Both conditions enforce legal syntax, distinct measurements and automatic stopping on success or after four measurements. The guided condition additionally picks a group still lacking a common answer, shrinks it to a minimal conflict and allows only prefixes that can finish a measurement separating that conflict. Qwen sees the table, objective and grammar. The controller supplies neither the winning expressions nor the target length. The engine builds the decoder. The syntax arm is already assisted. Neither condition tests unaided prose reasoning.

## Registered comparisons

Each cell gives **valid / shortest** counts. Shortest is a subset of valid. All entries precede any repair. The primary set contains four records per family. The challenge set was selected for consequential first choices and contains only networks. Stress is a separate exploratory selection of four distinct ordinary-greedy misses.

| Method | Primary · 16 | Challenge · 8 | Stress · 4 |
|---|---:|---:|---:|
| Qwen with syntax | 7 / 0 | 3 / 0 | 0 / 0 |
| Qwen with obligations | 10 / 0 | 5 / 1 | 2 / 0 |
| Shortest expression first | 16 / 0 | 8 / 0 | 4 / 0 |
| Shortest expression with obligations | 16 / 2 | 8 / 2 | 4 / 0 |
| Maximum coverage greedy | 16 / 16 | 8 / 8 | 4 / 0 |
| Maximum coverage with obligations | 16 / 16 | 8 / 8 | 4 / 0 |
| Exact search, direct enumeration and exact cover, each | 16 / 16 | 8 / 8 | 4 / 4 |

| Uniform whole-measurement selection | Primary · 1,024 | Challenge · 512 | Stress · 256 |
|---|---:|---:|---:|
| Syntax | 324 / 26 | 59 / 8 | 34 / 0 |
| Obligations | 592 / 71 | 183 / 20 | 84 / 1 |

Random counts include 64 fixed trials per record. They are repeated selections on the same tables. Whole-measurement sampling weights choices differently from uniform digit sampling.

- On primary, guidance rescued choice01 and exclude01, exclude02 and exclude04. It spoiled choice02. Six were valid in both conditions and five failed in both.
- Challenge gained network08 and network09 with no losses. Only network08 reached minimum length. Stress gained network18 and exclude27 with no losses. All four stress optima were missed by both live arms.
- Across the main schedule the descriptive totals were 10 versus 15 valid and 0 versus 1 shortest. The 24 records represent only 21 different tables. Network01 repeats as network12 and network03 repeats as network10 and network11. Retaining the first occurrence gives 8 versus 13 valid and 0 versus 1 shortest on 21. The groups have different selection rules. No population effect is estimated.

## What happened inside generation

This was a token-level intervention. At each digit, the runner read the five scores for 0 through 4, applied the mask, selected the highest permitted digit and fed that token back before continuing. The model's later scores can therefore change. The audit compares the two masks at the **same observed prefix**. A change counts only when the syntax winner at that prefix would have differed. We cannot reconstruct unrecorded neural continuations from these scores.

| Guided trajectory | Primary | Challenge | Stress |
|---|---:|---:|---:|
| Digits emitted | 174 | 93 | 45 |
| Allowed set narrowed | 104 | 49 | 25 |
| Already forced by syntax | 10 | 12 | 4 |
| Newly forced by the obligation | 18 | 15 | 5 |
| Chosen digit changed from syntax winner | 32 | 20 | 9 |
| Changed and forced | 8 | 6 | 3 |
| Different from highest of all five digits | 45 | 33 | 13 |

On the main schedule, 52 of 267 guided choices changed relative to the same-prefix syntax winner. Of those 52, 38 still offered multiple digits. All 24 pairs diverged, only six at a forced choice. Fourteen kept the same first measurement. Syntax alone overrode the highest of five scores 31 times in 288 digits on the main schedule and six times in 48 on stress.

**Where the optimum disappeared.** We enumerated every shortest set. Given earlier commitments, a partial word remains viable if it can finish an allowed unused member of a shortest set containing those commitments. This test also works under repeated conflict masks. Any sufficient remaining set must split the current conflict somewhere, so one such member can be moved next. Induction gives an order for the rest. The argument assumes fixed, reorderable measurements and unit cost. It guarantees existence under branching. A single greedy continuation can still fail.

| Group and condition | Lost at measurement 1 | At 2 | At 3 | Reached optimum |
|---|---:|---:|---:|---:|
| Primary syntax | 15 | 1 | 0 | 0 |
| Primary guided | 14 | 2 | 0 | 0 |
| Challenge syntax | 5 | 2 | 1 | 0 |
| Challenge guided | 5 | 2 | 0 | 1 |
| Stress syntax | 4 | 0 | 0 | 0 |
| Stress guided | 3 | 1 | 0 | 0 |

In the primary guided arm, the first input digit lost four optima, the second input digit four and the operation digit six. Two survived into the second measurement. Every guided first digit was 0 on all three sets. This is a descriptive pattern under the supplied ordering. A permutation test on new instances could distinguish position bias from useful selection. All first losses occurred when another permitted digit preserved an optimum.

### A real success on network08

The terminal connection is present precisely when \(x_1\land(x_0\lor(x_2\land x_3))\). Qwen received the allowed labels, without that formula. Guided Qwen emitted **011, 120, 231**, giving

\[
A=x_0\land x_1,\qquad B=x_1\oplus x_2,\qquad C=x_2\land x_3.
\]

The automatic decoder is equivalent on reachable messages to \(A\lor(C\land\neg B)\). Indeed, if \(C=1\) then \(x_2=1\), so \(\neg B=x_1\). This formula explains the decoder after the fact. Qwen selected measurements only. Enumeration rules out all 596 sets of zero, one or two measurements and finds 30 shortest triples. Greedy independently found 011, 121, 330.

The two live paths first differed at digit six. The syntax winner would have completed 123, meaning \(x_1\land\neg x_2\). States 0111 and 1011 need opposite answers and would both send zero for that expression. Guidance excluded digit 3 and Qwen chose 0 from 0, 1 and 4. The syntax path still had a shortest route after 123 but lost it at digit seven. Its final four measurements left that same pair indistinguishable.

**A regression on choice02.** Syntax returned a valid four-measurement list. The guided list 010, 120, 230, 033 maps 0010 and 1101 to the same message. The first state allows only label 2 and the second only label 0. The unique shortest pair is 022, 132. Under the guided ordering only 132 can come first. Choosing initial digit 0 already missed that route, before the two live paths diverged.

## Exploratory checks after seeing the runs

**How much can the controller do alone?** Replace Qwen with one fixed ordering of the five digits at every step, always taking the first permitted one. With obligations, the simple order 0, 1, 2, 3, 4 gave 16 / 1, 8 / 0 and 4 / 0 valid / shortest. Without obligations that order gave zero valid on each set. Among all 120 fixed orders with guidance, 102 matched or exceeded Qwen's primary validity, 110 did so on challenge and 70 on stress. Median valid counts were 12, 6 and 2. No fixed order solved a stress case optimally. These orders are related deterministic controls. Their distribution is not a significance test. The results give little reason to credit Qwen for the validity gain.

**Could the proposals still contain good parts?** On primary, two syntax lists and three guided lists contained an optimal subset. On challenge those counts were three and five, including the live success. Neither stress condition contained an optimal subset. Exhaustively deleting measurements is a separate search costing up to 16 subset tests per list. No repaired answers enter the live scores.

**What if Qwen only chooses the first measurement?** Freeze the recorded first word, then use ordinary maximum uncovered conflict coverage with the frozen tie order until valid or at four words. This uses recorded choices with new symbolic continuations. It adds no model calls. The original runs still incurred their full costs.

| First choice, followed by ordinary greedy | Primary shortest | Challenge shortest | Stress shortest |
|---|---:|---:|---:|
| Ordinary greedy | 16 | 8 | 0 |
| Syntax Qwen | 1 | 3 | 0 |
| Guided Qwen | 2 | 3 | 1 |
| Uniform among conflict splitters, expected count | 5.62 | 2.04 | 0.38 |
| Try all first choices tied for maximum coverage | 16 | 8 | 2 |
| Try every first choice splitting the chosen conflict | 16 | 8 | 3 |
| Try all 34 first choices | 16 | 8 | 4 |

Expectations sum each table's successful fraction over its own permitted first choices. Multi-start scores retain the shortest valid result found. They spend extra work. The last three rows use respectively 26, 266 and 544 starts on primary, 8, 110 and 272 on challenge, and 12, 60 and 136 on stress. These are retrospective diagnostics on reused inputs. No general guarantee follows from 34 starts succeeding here.

- **Network18** has a unique shortest set, 011 and 231. Guided Qwen chose 011, then began the second measurement with 1 when only 2 kept the optimum. Its actual four-word list was valid. Greedy after 011 recovered 231. Trying all eight tied top starts also recovered the pair, and branching over top ties additionally solved choice28.
- **Choice16** shows why a necessary condition can hurt a limited solver. The unique shortest set is 013, 124, 330. Of these only 330 separates 1100 and 1111, the initial conflict. After 330, ordinary greedy chooses 220 and ultimately uses four words. Starting with either 013 or 124 lets greedy complete the optimal triple. Both starts are forbidden by the initial conflict. Even trying every permitted first choice fails with this fixed continuation. Full recursive search can start with 330, keep both other measurements and succeed. This separates preserving an optimal ordering from preserving the order a heuristic needs.

## Cost and verification

| Recorded work | Main | Stress |
|---|---:|---:|
| Scored attempts / technical failures | 48 / 0 | 8 / 0 |
| Prompt, label and decision tokens | 13,956 + 1,062 + 555 | 2,316 + 178 + 93 |
| Setup forward tokens | 636 | 636 |
| Setup seconds | 24.195 | 23.867 |
| Scored wall seconds | 53.811 | 9.028 |
| Inside model evaluation, seconds | 41.353 | 6.942 |

Combined recorded setup and attempts took 110.901 seconds and 19,432 forward tokens. This excludes separate launcher checks, file saves between attempts, export, subsequent analysis and any unlogged work. Each run includes two matching startup canaries. The recorded Python version was 3.12.10, backend 0.3.4, GPU setting −1. Both manifests matched the expected model fingerprint. The maximum score discrepancy across 895 main and 40 stress repeated scalar comparisons at equal prompts and prefixes was zero. These are consistency checks of uploaded records. No local rerun of the weights is claimed.

| Group | Syntax signals / operand uses / gates | Guided signals / operand uses / gates | Exact minimum total signals |
|---|---:|---:|---:|
| Primary | 64 / 120 / 56 | 58 / 111 / 53 | 32 |
| Challenge | 32 / 59 / 27 | 31 / 56 / 25 | 15 |
| Stress | 16 / 29 / 13 | 15 / 28 / 13 | 9 |

Attempts include invalid lists, so these totals measure proposed work. Every live list touched all four inputs. Each two-input primitive costs one gate in this grammar. Even the 10 valid guided primary lists used 34 signals against 18 needed for those same tables.

On the analysis machine, whole-batch median selection plus decoder time and separate scalar verification time were as follows, in milliseconds. Python 3.12.16, one warmup and ten timed passes, given tables, excluding generation and file handling.

| Method | Primary | Challenge | Stress |
|---|---:|---:|---:|
| Ordinary greedy | 18.33 + 4.13 | 8.11 + 2.10 | 4.65 + 1.04 |
| Recursive exact | 4.70 + 4.35 | 1.66 + 2.13 | 2.57 + 1.06 |
| Explicit exact cover | 18.85 + 4.42 | 8.52 + 2.09 | 5.05 + 1.09 |

The recursive implementation avoids eagerly building every conflict. The implementations, hardware and timing boundaries differ from the live run. These measurements establish practical cost on tiny instances only. Full input tables already require exponential space in the number of bits. Smaller messages do not guarantee fewer reads or lower implementation cost.

## Decision for V53

Keep exact symbolic search as the reference. Test whether useful measurements can be **derived from compact constraints without listing all states**, with independent counterexamples for invalid answers. Compare full recursive search with conventional elimination, functional decomposition and branching on tied choices. Account for the cost of constructing and checking measurements as well as sending them. Before a further Qwen run, require a fresh comparison with room for improvement and cheap controls that use the same masks. The unresolved question is whether model choices contribute useful structure beyond the controller. This pilot does not establish general mathematical invention, proof ability or model-independent benefit.

The original V52 symbolic results, including greedy regressions, the linear counterexamples and lack of aggregate raw-read savings, remain in force. The human experiment remains separate.
