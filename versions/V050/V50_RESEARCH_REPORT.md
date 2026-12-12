# V50 | Intervening in Qwen’s next-token decisions

The Shape of a Problem · 12 December 2026

**The project already had token-level intervention.** My earlier answer missed V3–V5 by comparing V7 and V49 alone. I recovered the V3 runner, protocol, raw local generation records and manifest from the V8 ancestor, reran the original analysis and matched all 15 traces. The new kit uses the same direct digit-logit interface for a different purpose. It controls an assignment and a proposed proof of its optimality, then optionally asks Qwen to write a standalone proof.

No new Qwen output is reported here. Windows execution, GPU compatibility, real V50 logits and model outcomes require the user's working local environment. The offline tests and historical replay are distinct from live inference.

## What the older notes actually establish

| Source consulted | What mattered for the design |
|---|---|
| V2 empirical checkpoint | Feedback and fresh attempts often repeated the same failure. Only ten tasks had complete matched data. |
| V3 results report, v3_safe.py and analyse.py | Binary grammar, persistent search, hard prefix exclusions, lower-bound logit bias and best-first expansion were already implemented. |
| V4 local argument-planning report and controller | Redundancy masking improved the receipt-only arm from 2/5 to 4/5. A later audit found a missed stopping opportunity. Check the proposed witness directly. |
| V5 results and v5.py | Masking duplicates could not prevent unproductive single-variable proposals. No method solved any of five unreachable cases. A legal next step need not be useful. |
| V7 and the V8 continuation notes | Strong symbolic lookahead beat Qwen’s ranking. Preserve the successful CUDA environment and count model-free work. |
| V49 pilot results and corrected P4 analysis | 1/18 internally accepted proofs, 13 length stops. Both complete assisted prompts already contained a tight disjoint bound on all six tasks. Separate proof construction from writing. |

In V3, grammar-only restart and persistent frontier each solved 0/3. Prefix pruning, biased pruning and best-first search each solved 3/3 in 96, 69 and 63 queries respectively. Of those 228 decisions, 167 had only one admissible child. At 83, the forced digit differed from Qwen's preferred digit. Independent enumeration checked 247 exclusions. The no-model solver solved all three in 51 decisions. That is evidence of restricted decoding control. It leaves the contribution of the neural model unresolved. The historical test involved sparse invariant coefficients and allowed backtracking. V50 uses single-pass commitments without backtracking. Their scores cannot be pooled.

## What the new program does

The local Python process reads the same Qwen2.5 7B GGUF directly using llama-cpp-python 0.3.4. The V7 fingerprint is checked against the file bytes. The V49 Windows environment path is preferred. No web requests, model updates or weight changes are made.

At each structured position, the controller reads raw next-token logits for IDs 15 and 16 after checking their tokenisation. It excludes invalid choices, adds the method's score adjustment to surviving digits, selects the larger adjusted score with ties to zero and feeds that exact token through model.eval before proceeding. This is an external decoder with direct control of the token stream. It does not edit network parameters. An override is relative to the preferred binary digit, not the unrestricted vocabulary winner. Forced tokens are scored to expose when the constraint disagrees with the model. The log stores both raw scores, exclusions, adjusted scores, prefix and choice. Replay recomputes the controller from recorded logits. It cannot independently establish the origin of the logits.

A draft contains eight assignment digits followed by five five-digit masks. A mask selects original equations to add modulo two. For instance 10100 adds E1 and E3. Every structured method gets the same format, so the effect of writing a structured draft is measurable separately from mathematical masking. The optional proof run re-prefills the exact draft token IDs, including fixed field separators, after resetting the context. It adds no correctness verdict. The 1,247-token prose section can correct the draft, use another proof or contradict the draft. Natural-language tokens are unrestricted. Judges see only the final prose. The free baseline has up to 1,280 prose tokens and no draft.

## Which interventions are justified?

**Assignment.** Each bit proposal fixes an additional coordinate. Add all 31 nonempty subsets of the five equations. Reject a proposed digit if some sum has no remaining variables and an unsatisfied right side. This is precisely the inconsistency test from binary Gaussian elimination. Any such contradiction invalidates the prefix. Conversely, elimination on the remaining variables of an inconsistent system produces a row 0 = 1, which is a sum of original rows after substitution. Thus the hard controller preserves every feasible assignment and guarantees feasibility on these consistent inputs. It does not guarantee minimal weight.

**Lower bound.** An equation of odd right side needs a one in its support. Pairwise disjoint supports require distinct ones. A proof mask prefix survives if it can still name an odd equation disjoint from those already chosen. Continue until no further row fits, then pad with zeros. This enforces a maximal family, which need not be maximum. Every maximum family remains expressible. Nonempty disjoint supports are linearly independent, so the rank-five system needs at most five slots. The checker independently adds original coefficients, evaluates all five original equations, and checks disjointness and equality between the count and the weight. A shorter bound is inconclusive. An optimum may have no proof in this language.

**Steering.** A local conventional preference penalises each extra one and scores each viable row prefix by the shortest compatible support. The structural version penalises the proposed bit plus a greedy disjoint odd-row bound after substitution. For a proof prefix it rewards the largest greedy count of future disjoint obligations among compatible next rows, capped by remaining slots. Greedy packing sorts distinct supports by size and integer mask. These are heuristics. Only mathematical contradictions and proof-format constraints are hard. The factor 1.5 follows V3. No solution table, optimum or graded output enters the controller. All methods receive a human-designed proof language, and all assisted methods receive the same five V49 structural hints. This does not measure invention of a new language.

## Conditions and measurements

| Code | Condition |
|---|---|
| F | Free proof only, optional long trial |
| A | Binary format only |
| B | Same format plus five checked context hints |
| H | B with hard assignment and row constraints |
| C | H with local weight and short-row preference |
| D | H with residual and prospective packing guidance |

The primary comparison is certificate completion for D versus C, paired by task. B, H, C and D have byte-identical initial prompts per task. C and D share every hard constraint. Historical P1–P6 retests and new N1–N6 are reported separately. The new tasks are unfiltered seed 500071 draws from the same designed generator, not independently curated holdouts. The 12-task programme is diagnostic. There is one greedy attempt per condition. For each cohort record D-only and C-only successes. Separately compare forced and unforced changes, assignment validity, optimality, proof format and free proof grades. No repeated attempts count as independent problems.

The short route makes 60 drafts, 1,980 scored binary positions, plus one startup check per invocation. The optional long route makes 72 separate requests, including 12 free baselines, and up to 92,160 selected output tokens in total. Do not pool the routes. The runtime counts calls to the backend eval function by tokens, including re-prefill. Fixed labels are extra model inputs. Timings separate setup, controller and full attempt costs. Policy time is included in digit time. Interruptions before saving may repeat work. File writing and independent grading are separate. No new inference timing is available here.

## Offline findings

The independent checker compared 8,274 next-digit alternatives with assignment enumeration or direct row reconstruction over reachable proof states. Equivalent proof histories were merged by row count and occupied variables. Every tested exclusion agreed. A regression test gives the wrong digit a large preference at prefix 1001000 on V49 P4. The controller rejects zero for x8, as x4 = 1 and E4 requires x4 + x8 = 0. A separate wiring fixture confirms that the digit fed to the next evaluation is the controller choice. These are software tests, without simulated study responses.

| Model-free policy, ties to zero | V49 retests | New systems | Total time across 12 |
|---|---:|---:|---:|
| Hard constraints only | 2/6 | 2/6 | 3.90 ms |
| Local sparsity | 3/6 | 4/6 | 4.07 ms |
| Structural guidance | 6/6 | 6/6 | 5.16 ms |
| Exhaustive optimum and exact disjoint capacity | 6/6 tight | 6/6 tight | 10.62 ms |

Times are single local Python observations. The first three include constructing and verifying a code. The exact reference computes all solutions and the largest available packing. These are different workloads. The structural policy already saturates the pilot. Qwen can match it or hurt certificate quality here. Its potential additional contribution is turning valid steps into a readable proof. The V50 tasks are a poor test of neural superiority for discovery.

**Exploratory stress check.** After observing saturation, I generated 256 additional systems at seed 500073. Without model scores, H, C and D obtained 120, 170 and 254 matching certificates in approximately 84, 89 and 110 ms respectively. They found optimal assignments on 172, 172 and 256. Exact enumeration and maximum packing took 188 ms together. Even the best disjoint proof could close only 254. S15 for example has optimum three but packing capacity two. The gap exposes a limit on the proof representation. This is the same small problem family. There is no general optimality or efficiency claim. The controller enumerates exponentially many row combinations in the number of equations. The independent reference tests all 256 assignments and uses a disjoint-packing recursion. Direct symbolic solution is inexpensive at this size.

## What to run next

Start with the short token experiment. Inspect whether raw preferences undo useful mathematical choices, particularly on unforced digits. If the objective is proof writing, the long comparison should distinguish a verified draft from the final proof. A future control should give Qwen the purely symbolic draft under the same prose budget. Do not credit forced feasibility to learned reasoning. Keep the human trial separate. The independent N155 evaluation remains pending.
