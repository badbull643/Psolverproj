# Shape of a Problem · V74
## When a third answer changes the first question

12 December 2026 · Internal research · [Interactive example](V74_Question_Lab.html) · [Proofs](V74_THEOREMS.md) · [Reproduction](README.md) · [Sources](SOURCES.md) · [Next checkpoint](CONTINUE_FROM_V74.md)

**The strongest finding is that the permitted answers can determine the first question.** For one family of problems on p bits, allowing a third answer on exactly a quarter of the inputs cuts the optimum from p parity questions to two. There is only one successful opening question up to reversing its replies. Remove permission on one particular input and the optimum goes back to p. Remove it on any other eligible input and the optimum is three.

The result concerns parity questions. One such question can require many original readings. The theoretical example emerged from the experiment and was developed mathematically. The solver then recovered the questions from supplied constraints, with the winning coefficients and answer assignments withheld.

## 1 · The example

Take two bits a,c and a list of other bits called the tail. Use the following rules.

- If a is zero, return the first tail bit.
- If a is one and c is zero, return zero.
- If both are one, return one when every tail bit is one, otherwise zero. In this last part of the problem a third answer ★ is also allowed.

Without ★, the number of inputs requiring one is odd. Any parity tree that stops short of p questions everywhere has only even-sized leaves. It cannot realise that odd count.

With ★, ask a. On the zero branch read the first tail bit. On the other branch ask c and return 0 or ★. This solves the whole problem in two questions.

**How could a solver find the shortcut?** The odd count forces ★ at the all-ones exception for any shorter plan. Each reachable leaf of a two-question parity tree contains at least a quarter of all inputs. Exactly a quarter permit ★, so they must form one entire leaf. Every first question must be constant there. Linear algebra reduces the first question to three candidates, even after scrambling the coordinates. Checking the other obligations leaves just one.

This is an instance of the researcher's necessary-information idea. A global count forces a specific local decision. The local decision requires a large region of inputs to stay together. That requirement specifies which questions are worth trying.

## 2 · When permission is withdrawn

We derived an exact rule for **any** pattern of withdrawals in this family. Look for the largest set containing the all-ones tail that can be described by parity equations and still permits ★ everywhere. If t independent equations are needed, the optimal depth is 2+t. If the all-ones tail itself is blocked, the depth is p. The [proof](V74_THEOREMS.md) gives matching lower and upper bounds.

[Try changing permissions](V74_Question_Lab.html). With three tail bits, blocking just 111 takes the depth from two to five. Blocking 000 instead takes it to three. Equal numbers of alternatives can have different mathematical value.

A special pattern connects this to graph colouring. Each vertex gets a tail bit. For each edge, block the tail with zeros at exactly those two endpoints. A list of parity questions separates the exceptional tail from every blocked one when adjacent vertices receive different binary codes. Consequently the exact depth becomes

$$2+\lceil\log_2\chi(G)\rceil.$$

The associated subspace and colouring equivalence is established mathematics. The connection to this particular decision task is our internal derivation. It shows why finding an optimal question can itself be difficult. It supplies no new efficient colouring algorithm.

We checked all 272 withdrawal sets on tails of two and three bits against unrestricted parity-tree dynamic programming, covering 605,117 cached states. All matched. We also compared independent colouring and subspace calculations on all 1,098 labelled simple graphs on two to five vertices. All matched. Of those, the 74 graphs through four vertices also had tree checks.

## 3 · The primary experiment

V73 showed that one nonlinear operation equals a second parity question when the two final answers are fixed. V74 withheld the permissible pair on each branch. The engine was given the input coordinates, question catalogue and a set of acceptable outputs on every row. It had to choose the first question, both subsequent questions and all final answers.

For any proposed branch, one row can deny both suggested answers. Even when the pair covers the branch, the remaining forced answers can be inconsistent with every available question. The engine saves a group of rows demonstrating the failure. Any opening question that puts that entire group on the same branch is ruled out for that pair. A single opening question must work for both branches. In 52 cases each side could be solved under some opening question, yet the two sets of workable questions were disjoint under the recorded orientations.

The [primary protocol](PLAN.md) and generator were fixed before scoring. The 232 fresh instances comprise 221 distinct encoded tables, with additional related variants. Designed binary cases include planted opportunities and hard negatives. Integer cases use binary readings for interval, remainder, rounding and queue decisions. The ternary cases use thresholds of individual digits, sums and differences. They cover largest or smallest coordinate, middle value, spread, total and distance choices.

| New cases | Cases | Single-coordinate questions | One common pair | Free branch answers |
|---|---:|---:|---:|---:|
| Designed binary | 96 | 1 | 0 | 65 |
| Integer | 64 | 28 | 14 | 31 |
| Ternary | 72 | 32 | 24 | 42 |
| Total | 232 | 61 | 38 | 138 |

Every column of solutions uses at most two questions. Single-coordinate questions allow different branch labels. The common-pair comparator uses the full question catalogue. These restrictions are independent.

**What explains the 100 additional solutions?** In 82 cases no two labels even covered the input. In 16 more a pair covered everything but the two-question optimum required three labels. Another two had a three-label cover but needed four at depth two. The latter 18 cases were all designed controls. The integer and ternary gains over a common pair were ordinary coverage gains. This is a major limit on transfer of the stronger effect.

Of the 138 solved cases, 20 were constant, 14 needed one question and 104 needed two. Ninety-four had no valid two-question plan. On the 270 prior V73 cases all general tree and shared-pair verdicts matched. Two old cases independently exhibit the two-to-three label gap. They were already known and are regression examples.

## 4 · Does learning from failure pay?

| Exact method | Roots tried | Pair fits | All 232 ms | 138 successes ms |
|---|---:|---:|---:|---:|
| Packed scan of second questions | 7,486 | — | 426.10 | 130.03 |
| Elimination on bits, catalogue fitting on trits | 7,486 | 28,082 | 62.51 | 24.93 |
| Direct intersection of possible questions | 7,486 | 28,082 | 58.98 | 23.38 |
| Learn from conflicts without prescreening | 1,802 | 3,304 | 51.46 | 22.64 |
| Screen by pair coverage | 1,858 | 2,119 | 48.89 | 21.88 |
| Screen then learn conflicts | 774 | 1,010 | 46.95 | 21.36 |

All six methods solved exactly the same tasks. The last two are the main comparison. Further learning saved about 52% of pair fits and 4% of total time. Computing and applying the conflicts cost much of what they saved. In 20 supplementary matched blocks, the combined procedure was faster on 18 overall. The median paired saving was 1.50 ms. Designed controls accounted for most of the gain. Integer tasks lost 0.15 ms at the median, while ternary tasks gained just 0.08 ms. The repeated blocks reuse the same inputs and provide a timing stability check only.

On the 138 successes, the combined plans used 412 raw readings summed across worst paths. The optimum was 410, attained by the first packed scan. Giving more answers than the minimum needed at depth two never reduced the optimal reading price on these solved tasks. Direct lookup solved all 232 in 4.34 ms when allowed a full table and unrestricted access. On the common 138 it used 633 input readings. The point of this experiment is the effect of a strict query budget. There is no general speed advantage over table access.

## 5 · Compact trial after the initial results

We supplied shuffled affine regions with mixed equation bases, transformed coordinates and permuted outputs. The solver receives the region partition. It has no access to the original variable names, winning split, designated exception or chosen answers. It infers which label pairs can work together. Every region denying a proposed pair must be routed to the other side. These obligations become simultaneous equations for the unknown root.

Across 48 cases from 4 to 96 bits, the solver found all 24 two-level plans and rejected all 24 paired withdrawals. On the 24 small cases, direct root enumeration tried 1,000 roots and took 18.21 ms. The compact method tested 28 candidate roots across assignments in 2.27 ms. Expanding the rules and applying the earlier combined method took 9.65 ms. A subsequent specialised implementation used the quarter-size observation to narrow each positive instance to three roots. Exactly one worked in every case.

At 96 bits a case used 98 regions containing 4,755 binary equations. Across six cases the compact procedure took 262 ms including setup and positive plan verification. Its three positive plans read 74, 60 and 71 original bits on their most expensive paths. They did not need a table of 2^96 rows. **Two questions can still require many measurements.** These are deliberately structured cases. The full game of inventing a representation from a problem statement was outside the experiment.

## 6 · V73 follow-up on ambiguous formulas

On 144 fresh partial binary tasks the algebra-first solver and both same-language alternatives each solved 94. Ordinary unrestricted quadratics solved 116 under a broader operation budget. The algebra-first solver took 10.00 ms against 28.71 ms for direct elimination and 43.76 ms for full witness fitting. It was faster at each tested input width and each density. It first tries a quadratic fit, factors a suitable one and falls back to exact search if another completion might change the verdict.

There were four ambiguous cases. In three the fallback found a valid formula that the first polynomial would have missed. The fourth was truly impossible for one product. This verifies why the fallback matters. The counterexample found in V73 still reproduces.

## 7 · Interpretation

Keep the new frequency and region argument as a constructive example of necessary information. Retain cheap coverage screening. Use the extra conflict machinery selectively until its gain transfers. Keep V73's algebra-first method as a tested comparator for binary one-gate synthesis.

The strongest open question is whether the solver can derive a useful forced local decision **without a specially arranged exceptional row**. V75 should test this on independently specified examples and take the scheduled mixed Olympiad challenge. The [handover](CONTINUE_FROM_V74.md) preserves earlier negative results and pauses. The [reproduction notes](README.md) distinguish primary and exploratory work and give the full cost accounting.
