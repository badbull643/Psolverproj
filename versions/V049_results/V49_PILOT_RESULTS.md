# Qwen V49 | First completed local proof pilot

12 December 2026 · Internal blind grading, six preformalised development problems

**The only accepted proof was P2 with structural assistance.** It was also the only problem whose optimum was one. Its original fourth equation already rules out zero. The experiment therefore gives no clear evidence that a distinctive structural hint caused the success.

## Results as graded before unblinding

| Method | Complete | Output limit reached | Prompt tokens | Generated tokens | Model seconds |
|---|---:|---:|---:|---:|---:|
| Minimal | 0/6 | 4 | 960 | 7,241 | 231.37 |
| Conventional | 0/6 | 5 | 1,663 | 7,329 | 237.09 |
| Structural | 1/6 | 4 | 1,648 | 7,451 | 242.60 |

All 18 requests returned text. The primary paired comparison was one structural win, zero conventional wins and five joint failures. The 18 outputs represent six paired tasks. With one discordant pair, even an exact two-sided sign test gives p = 1. There is no reliable ranking of methods here.

I matched the uploaded summary to the paired rows, the shuffled schedule, the problem text in each anonymous file and the previously recorded SHA-256 of grades.csv. The submitted logs do not verify the actual model bytes or runtime independently. This was an internal assessment. Independent grades remain desirable. There was no change to the frozen scores after seeing the method labels.

## What counted as a proof

Three responses stated the correct minimum. The structural P2 response derived x2 + x3 + x5 = 1 modulo two, excluding zero. Setting only x3 to one works. I accepted the unused x6 as implicitly zero from the stated total. A heavier case omitted from the listing cannot defeat this lower bound. A literal requirement to assign every bit explicitly would leave all arms at zero.

The conventional P2 response gave the right value but incorrectly removed x4 from E5 and inferred x1 = x2. The conventional P4 response found the correct value and one valid assignment but also claimed a second invalid assignment and failed to establish minimality. It reached the output limit. All notes are in grades.csv. These distinctions matter when diagnosing a failed proof.

## Correction to the earlier V49 report

The earlier report understated the conventional P4 hint set. It contains both x1 = 1 and x6 + x7 + x8 = 1. Their variable sets are disjoint, so they force two different ones. The original audit log recorded two. I transcribed one in the report. This correction does not change a prompt or grade.

For any equation with right side one, some listed bit must be one. Each disjoint such equation needs its own one. The table shows the largest count of disjoint odd equations visible directly, with no further algebra. The last two columns include the original equations as each assisted prompt did.

| Problem | Minimum | Originals | Conventional hints | Structural hints | Full conventional | Full structural |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 2 | 1 | 2 | 2 | 2 | 2 |
| P2 | 1 | 1 | 1 | 1 | 1 | 1 |
| P3 | 2 | 1 | 2 | 2 | 2 | 2 |
| P4 | 2 | 1 | 2 | 2 | 2 | 2 |
| P5 | 3 | 1 | 3 | 3 | 3 | 3 |
| P6 | 2 | 2 | 1 | 2 | 2 | 2 |

The conventional hints alone match five minima and structural hints match six. On P6 the original E3 and E4 already have disjoint supports. Consequently **both assisted prompts expose a tight lower bound on all six problems**. This retrospective check concerns one proof technique. It does not show that the prompts are equally easy to use, or that either supplies a feasible assignment.

## What failed and what to test next

Thirteen of 18 generations reached the 1,280-token ceiling. All 13 failed grading. Four of the five that stopped earlier also failed. Reaching the limit cannot tell us whether more tokens would have produced a valid proof. For example, the structural P1 response stopped normally and claimed three. Setting only x4 and x7 to one satisfies every original equation. In P5 all three responses made a sign error after setting x1 to one in E3. Its remaining parity must be one. Increasing the limit alone does not address those mistakes.

Model calls took 711.05 seconds combined. Setup added 21.53 seconds. Reported preparation and tokenisation overlapped setup. The logs do not measure the entire user workflow.

For V50, preserve these results and separate feasibility from lower-bound reasoning. First ask for a short assignment and a set of equation references. Check the assignment against every original equation, verify each referenced sum and check disjointness. Return only the first failed obligation for one bounded repair. Compare with an equally budgeted conventional check and a no-feedback attempt. Keep any grant of extra tokens separate. Record complete proofs, feasible assignments, valid bounds, time and tokens separately. Retests on these six are diagnostic. Freeze fresh tasks before assessing transfer. Do not use this pilot to claim general reasoning amplification.
