# V51 · What happened when Qwen wrote the proof?

12 December 2026 · Final analysis of the local Qwen2.5 7B development run

**Two of the 51 distinct answers passed blind grading.** Qwen solved P2 unaided and P6 with the symbolic engine's draft. Neither the original weighted Qwen draft nor its repaired version led to a complete written proof. The symbolic and unaided methods each passed one problem and failed the other's success. This sample shows no overall proof advantage for any assisted method over unaided Qwen.

## Results by method

P1–P6 were the older retests. N1–N6 were the newer V50 problems. Both sets had already been used in development. All five methods used the same 12 problems and one greedy response per distinct prompt. Each response had to give an attaining assignment and a valid argument excluding every cheaper assignment.

| Information given to Qwen | P proofs | N proofs | Total proofs | Explicit optimum seen | Hit length limit |
|---|---:|---:|---:|---:|---:|
| Problem alone | 1/6 | 0/6 | 1/12 | 2/12 | 3/12 |
| Row-reduced equations | 0/6 | 0/6 | 0/12 | 3/12 | 11/12 |
| Archived V50 weighted Qwen draft | 0/6 | 0/6 | 0/12 | 3/12 | 5/12 |
| Repaired version of that draft | 0/6 | 0/6 | 0/12 | 5/12 | 6/12 |
| Symbolic engine draft | 1/6 | 0/6 | 1/12 | 8/12 | 3/12 |

The fourth numerical column is an exploratory check recorded during blind grading. It counts when a response contains an explicitly recoverable optimal vector anywhere, even if copied, contradicted or miscounted. It is a conservative detection measure. Across 51 distinct answers, at least 18 contained an optimal vector, including the two passes. This measure cannot establish independent discovery. The last two columns count method entries, including shared outputs.

Nine original and repaired prompts were identical. Their responses were generated and graded once each. The 60 method entries therefore represent 51 actual calls on 12 problems. The freeze was one internal review with anonymous IDs and a known study design. Text could hint at the source. There was no external adjudication. No grades were changed after seeing method identities.

## What the paired evidence shows

**Original versus repaired.** Only P3, P5 and N5 had different prompts. The two conditions had identical equation references and differed in the candidate assignment. All six corresponding answers failed. P3 and N5 gained an explicit optimum after repair. P3 still tested only one singleton without justification. N5 stopped during the lower-bound argument. On P5 the response failed to retain the supplied optimum. Three informative comparisons are too few to establish a general effect.

**Repaired versus purely symbolic.** The exact same eight-bit optimal assignment was supplied in both conditions on all 12 problems. The list or order of equation references changed in every pair. Both sets of references certified every optimum when evaluated exactly. For a sum of k rows, counting k−1 pairwise additions without sharing, the symbolic notes required 21 additions overall versus 29 for repaired notes. This descriptive difference does not isolate the effect of complexity. For explicit optimal vectors the symbolic method gained P2, N1, N2 and N3, and lost N5. Its sole complete-proof gain was P6. Symbolic versus row reduction also gave one win and no losses on complete proofs. All comparisons tied at zero complete proofs on N.

### P6 illustrates the missing step

Both drafts gave **01001000**. The symbolic notes pointed to two original equations. Qwen checked the assignment, then used the fact that each of the following disjoint groups must contain a one.

- E3 involves x3, x5, x6 and x7 and has odd parity.
- E4 involves x1, x2 and x8 and has odd parity.

That proves two ones are necessary. The other draft gave an equally sound route through the sums E1 + E3 and E1 + E4. These reduce to x1 + x5 = 1 and x2 + x3 + x6 + x7 + x8 = 1 modulo two. Again the variable sets are disjoint. Qwen instead made a false general claim about four-bit sums and tested only one singleton. Both answers ended normally. This is a concrete example where changing the presentation coincided with a change in proof quality. It does not establish a general preference for shorter derivations.

**P2 was solved without notes.** The response reduced the system to a case split, found 00100000 and excluded zero. It reached the length limit during a repeated conclusion, after the argument was complete. This follows the original cutoff rule.

## A separate check of what was supplied

After grading, I implemented a small deterministic renderer. It reads the candidate and row numbers in the original repaired prompt, evaluates every substitution, adds the selected rows modulo two, and requires odd, nonempty and pairwise disjoint supports. It prints a proof only when the number of groups equals the assignment weight. It uses no optimum table or model calls.

All 12 repaired prompts yielded checked examples. It rejected the three deficient original drafts, a damaged assignment and a duplicated support. See [the worked proofs](CHECKED_EXAMPLES.md). This is a post-hoc demonstration of the information already present in the prompts. It is separate from the blind grades. It is specific to the supplied certificate format and does not discover row combinations or solve arbitrary problems. The time in replay.log covers parsing, checking and rendering only. Search, the earlier V50 run, inference and grading are excluded.

## Costs, limits and audit

Qwen consumed 12,441 input tokens and generated 60,665 output tokens. The backend logged 73,082 forward tokens across the 51 attempts. On each of the 24 length-limited calls the counter was one below input plus output. The other 27 matched. Attempts summed to 1,920.01 seconds, about 32 minutes. Startup took another 30.38 seconds and 691 forward tokens. This excludes original draft construction, user handling, grading and export. No failed calls were recorded.

The cap was 1,280 generated tokens. Of 24 capped responses one passed. Of 27 responses that stopped normally one passed. In particular, 26 failures ended before the limit, so increasing it alone would leave a substantial problem. The concentration of cutoffs in the reduced-equation condition makes that comparison sensitive to the output budget.

The submitted grades exactly match the frozen file. All 51 output texts and problems match their anonymous versions byte for byte. All request hashes and the schedule agree with the locked kit. The archived arithmetic check independently enumerates all 256 assignments per problem. The startup check, manifest and both the paired table and summary passed replay. These checks establish record consistency, without independent neural inference or hardware verification.

## Decision for the research programme

The earlier step 03 used 14 different problems and controlled 33 binary digits per draft. Step 04 generated free prose from historical V50 material, with no intervention during the prose. Step 03's repaired certificate scores and this proof success rate cannot be compared as a before-and-after test on the same questions.

The next useful test is whether Qwen can **choose** a useful derivation when genuine alternatives exist. Keep a deterministic renderer for verified arithmetic. Compare raw references with already evaluated equations under the same budget on fresh problems. Separately measure selection of the right facts from a broader candidate set without revealing the winning combination. Compare with elimination, a simple shortest-first selector and symbolic search at matched cost. Keep cases where every choice is equivalent visible as controls. Claims of autonomous invention require a broader representation search and independent validation.
