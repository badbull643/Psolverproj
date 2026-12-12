# V50 | What changed when mathematics controlled Qwen's next digit?

12 December 2026 · Local Qwen2.5 7B pilot · 60 structured drafts, 1,980 logged digit decisions

**Structural guidance with Qwen produced 9 verified certificates out of 12. Conventional guidance with Qwen produced 6. The structural engine alone produced all 12.** The hybrid advantage over conventional guidance was confined to the six familiar problems. On the six new problems both hybrids solved the same five.

This was the short token run. A certificate consists of an assignment satisfying every original equation and a set of disjoint odd consequences proving that no assignment can use fewer ones. It is possible to get either part right while missing the other. There was no free-text proof generation. V49's prose scores are not comparable.

## Frozen comparison

| Condition | Retests | New | Feasible assignments | Optimal assignments | Tight verified lower bounds | Certificates |
|---|---:|---:|---:|---:|---:|---:|
| A · format alone | 0/6 | 0/6 | 0 | 0 | 0 | 0 |
| B · format and hints | 0/6 | 0/6 | 1 | 0 | 0 | 0 |
| H · hard constraints | 1/6 | 2/6 | 12 | 4 | 7 | 3 |
| C · conventional guidance | 1/6 | 5/6 | 12 | 7 | 11 | 6 |
| D · structural guidance | 4/6 | 5/6 | 12 | 9 | 12 | 9 |

Retest and new columns count complete certificates. Other columns count outcomes out of 12. Each condition had one greedy attempt per task. The comparison of D with C was fixed before the run. Both see identical hints and use the same permitted digits. C favours locally sparse assignments and short equations. D estimates how many independent requirements will remain after a choice. The hard mask guarantees feasibility on these systems, so perfect feasibility under H, C and D cannot be credited to model reasoning.

The three D-only wins were P1, P2 and P6. On P1 both used the same optimal assignment. C proved only one necessary bit, D proved two. On P2 both proved one necessary bit, and D found the one-bit solution. On P6 C spent five ones while D needed only two. There were no C-only wins. With three discordant pairs on retests the two-sided exact sign-test p-value would be 0.25 under equiprobable independent signs. There were no discordances on new tasks. These small constructed cohorts do not establish a general advantage.

## What Qwen contributed

The exact same policies can be applied without logits by taking the higher mathematical score and breaking ties toward zero. Their complete certificate counts were H 4, C 7 and D 12. Adding Qwen to H gained two cases and lost three. Adding it to C gained one and lost two. With D the model gained none and lost three. D already had perfect coverage without Qwen, so improved certificate accuracy was impossible on this sample.

| D decisions | Total | Forced by mask | Forced against raw preference | Soft change to raw preference |
|---|---:|---:|---:|---:|
| Assignment | 96 | 60 | 26 | 8 |
| Proof masks | 300 | 243 | 71 | 4 |
| Combined | 396 | 303 | 97 | 12 |

The engine changed 109 preferred digits in D. Raw preference means the higher score between the two digits at the actual prefix, not the entire vocabulary or a counterfactual unconstrained run. Of 36 unforced assignment decisions, eight had equal structural scores. In the other 28, Qwen's combined decision disagreed with the structural preference three times. Each such choice removed the last optimal continuation for its task. In the proof portion Qwen broke 16 structural ties differently from zero-first ordering but never overrode a strict structural preference. All 12 resulting lower bounds were tight.

## Where each structural failure began

At the first digit of P3 and N5, the controller favoured 1. At digit four of P5 it favoured 0. Both candidate bits were feasible. The mathematical score advantage was 1.5 in all three cases. The raw logit gap was larger in the wrong direction. Independent enumeration located the first prefix that excluded every optimum.

| Task | First lost optimum | Raw preference margin | Original assignment | Cost / lower bound | Repaired assignment |
|---|---:|---:|---|---:|---|
| P3 | 1 | 4.925 | 00011001 | 3 / 2 | 10001000 |
| P5 | 4 | 1.730 | 10011001 | 4 / 3 | 10001100 |
| N5 | 1 | 5.052 | 00100110 | 3 / 2 | 11000000 |

By contrast, on P6 after a leading zero, Qwen preferred another zero by 3.003. The controller's adjustment favoured one by 4.5. The selected one preserved an optimal continuation. This demonstrates direct intervention on recorded scores. Changing the coefficient on a recorded prefix cannot tell us what the model would have produced on a different trajectory.

## Post-hoc repair test

After inspecting failures, I tried a separate, deterministic search. Keep the verified lower bound and all five recorded proof masks. Search only for an assignment costing at most that bound. Try the original digit first. Reject a prefix when a parity contradiction appears or the ones already spent plus a greedy disjoint bound exceed the target. If neither child completes the target, backtrack. An exhausted search means this particular target is unattainable. The original problem can still have a solution at higher cost.

The search took 12, 12 and 14 prefix visits respectively, including pruned nodes. It used the original equations, draft and verified bound, with no optimum or answer key. All three repaired assignments passed verification with the original proof masks, without further inference. This retrospective result does not change D's 9/12. The search is exponential in general and the purely symbolic baseline already scored 12/12. The useful mechanism is to preserve correct proof work while revisiting an earlier commitment.

## Integrity and cost

The submitted ZIP SHA-256 is 61d5991e261bcade54e7f2dc9e1b4d5d46ed1c3104365b8ae9cc724c2811013c. The plan digest, expected model fingerprint, backend 0.3.4 and schedule matched the frozen kit. The manifest reported Python 3.12.10 and GPU setting −1. The startup test reproduced the forced prefix and recorded zero reset difference. All 60 rows completed. Replaying 1,980 choices reproduced the controller traces and the submitted CSV byte for byte. Across shared prompt-prefix pairs, all 952 repeated individual logit values matched. A separate enumerator checked every assignment, proof and legal choice set. This tests the records' internal consistency, without attesting to the local hardware or independently reproducing neural scores.

The records cover 26,235 evaluated tokens in the 60 attempts, 111.788 seconds of attempt time and 24.331 seconds of setup. Recorded controller time was 0.070 seconds inside the attempt time. C and D each evaluated 5,466 tokens and used 22.658 and 22.697 seconds respectively. This is a single run. The model-free D timing in the earlier offline audit was about 5 ms for all 12 on another machine, so no controlled speed ratio is inferred.

I found and fixed a missing closing bracket in the optional summarise_tokens.py reporting script. The original runner and controller were unaffected. The original kit and uploaded ZIP are retained unchanged. The corrected reporting script is applied to a temporary copy for replay.

## Recommendation

Use Qwen next for proof explanation from independently verified drafts. If measuring the contribution of neural search, freeze a new set where model-free guidance has headroom. Compare a symbolic draft, a hybrid draft and a repaired draft with the same prose budget and blinded grading. Score the drafts separately from the proofs. The existing optional long run can test prose after hybrid drafts, but it lacks a purely symbolic draft arm. Preserve these pilot results before tuning anything.
