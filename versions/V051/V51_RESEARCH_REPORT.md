# V51 · When the witness and the proof disagree

12 December 2026 · Shape of a Problem · Qwen2.5 7B development study

**A draft can fail in two different ways.** It can prove the right minimum while proposing a solution that costs too much. Or it can find an optimal solution while its proof language cannot explain why it is optimal. We now have one executable procedure that handles both situations and produces checkable evidence. All new results here come from archived V50 decisions or symbolic computation. Live V51 inference and proof grades are pending.

## What changed in the engine

The input is five independent binary linear equations on eight bits. Minimise the number of ones. The engine starts from a feasible assignment of cost U and a verified lower bound L. The old certificate format adds subsets of the five equations modulo two. Each sum with odd right side requires a one somewhere in its support. Disjoint supports require different ones. This yields a lower bound even when the packing is suboptimal.

V51 asks one question when L < U. **Can any solution attain L?** It tries the draft's bits first. At each prefix, substitute the chosen bits into all 31 nonempty equation sums. An empty odd equation contradicts the prefix. Otherwise, greedily pack disjoint odd supports among the remaining bits. Cut the branch if the ones already spent plus this count exceed L.

- Finding a solution of cost L preserves the existing proof and replaces the assignment.
- Excluding both values of each unresolved bit gives a tree proving cost L impossible. Since costs are integers, raise L by one. Keep the tree and continue if needed.
- Stop after 32 visited prefixes across all targets, counting pruned nodes. On interruption retain the last verified interval. Discard incomplete exclusions.

The checker reconstructs each sum from the original matrix, checks disjointness after substitution, requires both children at every split and verifies the final assignment. It need not trust the heuristic, the draft or the token scores. A separate enumerator checks all 256 possible bit strings and computes the best unconditional packing for comparison. The search never gets this answer key.

### General principle and limitation

For a finite minimisation problem let B(S) be any sound lower bound on a set of feasible completions S. Suppose an available question partitions S into children Sᵢ. Set B₀ = B and define

$$B_{d+1}(S)=\max\left(B_d(S),\ \max_{q}\min_{i} B_d(S_{q,i})\right).$$

Use positive infinity for a proved empty set and omit the second term if no question is available. Each feasible completion lies in some child, so the weakest child bound holds for its parent. Induction gives a sound nondecreasing hierarchy. If questions can isolate every completion within depth d and leaves are exact, B_d is exact. No linearity assumption is needed. The number of questions, branches and leaf checks may be exponential. V51 implements a fixed bit order and threshold checks, without optimising over questions.

This separates three elementary operations of mathematical construction. Combine existing facts, condition them on a smaller question, then join proofs that cover all possible answers. The familiar precedents are [branch and bound](https://see.stanford.edu/materials/lsocoee364b/17-bb_notes.pdf) and [independently verifiable optimisation certificates](https://arxiv.org/abs/1611.08832). There is no claim of novelty for these rules. We supplied the parity representation and rules. The program constructs particular witnesses and proofs automatically. Discovering a useful representation from an unstructured problem remains open.

## A strict improvement in what can be proved

On F02, the assignment **01010101** satisfies the equations below, in order from x₁ to x₈. Each line is modulo two.

| Row | Left side | Right side |
|---|---|---:|
| E1 | x₁ + x₂ + x₅ + x₆ | 0 |
| E2 | x₁ + x₂ + x₃ + x₆ + x₈ | 1 |
| E3 | x₂ + x₃ + x₄ + x₅ + x₆ | 1 |
| E4 | x₁ + x₃ + x₆ + x₈ | 0 |
| E5 | x₁ + x₂ + x₄ + x₆ + x₇ | 1 |

The largest unconditional disjoint packing has size **two**, checked by enumerating all row sums and all disjoint extensions. One question raises the proved minimum to **four**.

| Case | Row sums used, in order | Disjoint groups that each require a one |
|---|---|---|
| x₁ = 0 | 2+4, 1+3, 1+2+4, 1+2+3+5 | {2}, {3,4}, {5,6}, {7,8} |
| x₁ = 1 | 2+4, 3+5, 1+3+4 | {2}, {3,5,7}, {4,6,8} |

In the second case x₁ already costs one. Either way the cost is at least four, and the assignment attains it. The implementation stores this same three-node tree twice to rule out costs two and three separately. Its six visits include that redundancy. A stronger checker could propagate the minimum leaf bound in one pass.

## Results and costs

### Archived V50 decisions

| Source of initial draft | Initial certificates | After repair | Total prefix visits |
|---|---:|---:|---:|
| Qwen with hard constraints H | 3/12 | 12/12 | 110 |
| Qwen with local weighting C | 6/12 | 12/12 | 66 |
| Qwen with structural weighting D | 9/12 | 12/12 | 38 |
| Structural D without Qwen | 12/12 | 12/12 | 0 |

P3, P5 and N5 required 12, 12 and 14 visits. The original proof masks survived unchanged. This reproduces a retrospective repair, with no new inference. The original 9/12 stands. D and C both scored 5/6 on the newer V50 tasks. Their difference came entirely from retests. Format alone and format with hints each scored 0/12 and were outside the feasible-draft repair comparison. The V49 exploratory prose result remains one internally judged structural pass. Earlier negative weaker-model results remain in the history.

### New symbolic tests

| Systems | Local C before → after | Structural D before → after | Visits C / D |
|---|---:|---:|---:|
| 12 unfiltered development systems F | 6 → 12 | 11 → 12 | 66 / 6 |
| Two selected proof gaps S15 and S76 | 0 → 2 | 0 → 2 | 6 / 6 |
| 512 additional systems Z | 346 → 512 | 509 → 512 | 2,145 / 9 |

No cutoff occurred in these runs. The three Z failures of D each had optimal cost three and a maximum unconditional packing of two. All three needed a stronger proof only. All 512 systems come from the same small generator. These results have no direct implication for larger systems, new domains or Qwen.

| Operation across 512 systems | Elapsed time in one Python run |
|---|---:|
| Row reduction, enumerate eight solutions, verify and minimise | 34.7 ms |
| Local C draft, repair and check | 201.5 ms |
| Structural D draft, repair and check | 222.4 ms |
| Enumerate all 256 strings and compute maximum packing | 356.8 ms |

Direct algebra wins on speed here. Enumeration also computes an extra diagnostic. The measurements exclude instance generation, program startup, file I/O and the independent audit of the other methods. There is no language model cost in this table. Full row closure grows as 2^m for m independent equations. Direct enumeration after elimination needs 2^(n−m) candidates for n bits. Symbolic drafting scores 33 digits with repeated packing and eligibility tests. A prefix budget limits search visits, leaving the cost per visit and the cost of constructing the representation. The live runner logs model setup, forward tokens, policy, per-request elapsed time, search and checking. Historical inference is reused in the prose pilot. The live totals must include failures and restarts. No end-to-end speedup is claimed.

## What the live experiment can tell us

V51 obtains Qwen's current logits for digits 0 and 1, excludes illegal choices, selects a digit and evaluates that digit before the next decision. **C** adds a local preference. **D** adds a structural preference. **T** gives strict priority to the structural score and uses Qwen only for equal scores. The additive scale is 1.5. All see the same hints. A separate deterministic policy chooses zero first on ties. The bounded repair runs after the draft and receives no model scores.

An exploratory audit after freezing the plan enumerated every permitted T trajectory. The 14 live problems allow 630 distinct drafts in total. The 12 historical tasks allow 426. On each task all tie choices have identical assignment cost, proof bound and certificate outcome. On the 512 Z tasks the same holds across 24,756 drafts. The Z audit factors the enumeration into assignment choices and mask choices because mask scoring never reads the assignment bits. All reported counts are task-specific sums, without probabilistic assumptions about Qwen.

Thus T is predicted to score 11/12 on F and 0/2 on S before repair, then 12/12 and 2/2 if all requests run correctly. A T advantage over D here could come entirely from forbidding strict mathematical overrides. **This set cannot demonstrate a benefit from Qwen choosing among ties.** The live comparison remains a useful implementation check. Preserve any discrepancy and audit it before interpretation.

A second pilot asks Qwen to write standalone proofs on the 12 archived tasks. Compare no notes, reduced equations, the original D draft, the repaired D draft and the purely symbolic draft. Nine original and repaired prompts coincide. There are 51 unique requests for 60 method-task entries and only three informative original-versus-repaired contrasts. Equal output limits of 1,280 tokens allow at most 65,280 generated tokens. Input lengths differ. Blind grading hides labels but content may reveal the method. A complete draft can supply the solution, so this tests proof reconstruction. Grade first, freeze the file, then analyse. No human experiment or formal N155 evaluation was performed.

## Transfer and reproduction

The separate [mixed transfer record](TRANSFER_ATTEMPTS.md) covers all three problems of IMO 2010 Day 1, followed by a [comparison with published solutions](TRANSFER_REVIEW.md). The implemented language supports none. The manual number theory attempt used a conditional split after a simpler valuation argument failed. No comparative or official score follows.

Run `python replay.py` from the extracted checkpoint with Python 3.12. It checks the original plan and archive hashes, extracts the Windows kit, exercises the controller and grading pipeline offline, and compares every non-timing field of the three experiments. See [the handover](CONTINUE_FROM_V51.md) for the next decision.
