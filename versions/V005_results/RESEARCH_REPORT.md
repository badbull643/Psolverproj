# Shape of a Problem — V5 results and obstruction audit

## Frozen experiment
All 35 scheduled real-model runs completed, each with 16 proposals. The four uploaded files are retained byte-for-byte under `frozen/`. Protocol, runner, engine and expected model fingerprints agree with the manifest. Stable-cache mode, llama-cpp-python 0.3.4, 4096 context. No independent neural inference was performed in this audit; model logits are supplied by the logs. The frozen replay verifies 35 controller traces and 427 model-free planner runs. All 14 unrestricted search records reproduce excluding timings. Both reachable reference paths are checked by the original analysis. The submitted summaries reproduce exactly.

| Arm | Negative solved / 5 | proposals (all 7 tasks) | duplicates | distinct columns | mean required support recall (5 negative tasks) |
|---|---:|---:|---:|---:|---:|
| A | 0 | 112 | 16 | 96 | 49.77% |
| B | 0 | 112 | 3 | 109 | 46.65% |
| C | 0 | 112 | 0 | 112 | 46.65% |
| D | 0 | 112 | 0 | 112 | 46.65% |
| E | 0 | 112 | 0 | 112 | 44.83% |
| S | 2 | 102 | 0 | 102 | 70.29% |

Uniform (U), structural stochastic (H), residual-guided stochastic (R) each achieve 0/100 negative trials. Mean support recalls respectively 11.94%, 29.69%, 27.02%. Unrestricted degree and structural search each solve 5/5 negatives, with no separator in either reachable control dictionary. No false separators are recorded. Unknown on the controls is not a proof of reachability; known paths independently establish that. No model run generates even a nonseparating conserved relation. These are synthetic problems, one seed per task and model arm; not a general statistical claim.

## Retrospective diagnosis
532/560 proposals are single variables, 28 nonlinear. 15/35 trajectories enumerate exactly a through p. For 545 sampled stop decisions with a legal extension available, the raw stop logit exceeds every legal continuation in 543. Mean stop-minus-best-extension gap by arm is 18.13, 19.22, 19.27, 19.10, 19.28. The soft prior changes the argmax on 11/227 D and 7/226 E queries. This is a character-level grammar-specific bias, not evidence of inaccessible neural representations. C/D/E masks override raw legal argmax 3/3/2 times, respectively (relative to grammar without duplicate exclusion). Their mean removed mass is 1.46%, 1.45%, 0.96%. Suppressing duplicates does not suppress enumerative strategies. All full dictionaries were exhausted offline: each has nullity one over GF(2), excluding constant terms. Therefore the reference invariant is the unique nonzero invariant in this bounded language, and every constituent is necessary for a separator on each negative task. This conclusion is stronger than comparison to a planted reference alone.

## New post-hoc result: certified zero-column-coefficient peeling
Let A be the residual matrix, with one column per monomial in the full degree-bounded dictionary and rows indexed by rule and square-free monomial. A conserved expression is a coefficient vector c with A c=0. If a row has exactly one live column m, after all already removed coefficients have been established zero, that row implies c_m=0. Inductively delete m; repeat. This preserves the full kernel after embedding surviving coordinates back with zeroes. A row with no live columns imposes no further restriction. The residual core may still contain impossible coefficients; exact elimination on the core is required. This is ordinary singleton constraint propagation applied to polynomial conservation obligations, not a claim of a novel general algebra theorem.

| Task | full dictionary | surviving columns | nullity | separator |
|---|---:|---:|---:|---|
| K1 | 2516 | 7 | 1 | yes |
| K2 | 4047 | 17 | 1 | yes |
| K3 | 6195 | 9 | 1 | yes |
| K4 | 9108 | 14 | 1 | yes |
| K5 | 12950 | 7 | 1 | yes |
| K6 | 4047 | 7 | 1 | no |
| K7 | 6195 | 11 | 1 | no |

44,986 of 45,058 columns eliminated (99.84%); all forced-zero steps independently replayed against the original row supports and all seven core kernels equal full-dictionary kernels. Does not use planted expressions or target path for elimination. All nonzero relations independently verified by polynomial expansion. This is post-hoc and builds the full residual matrix before elimination: it is not a 16-feature-budget comparison and does not demonstrate a speed advantage. It suggests investigating local exact row-support queries and dependency-driven symbolic closure with accountable work, rather than soft bonuses alone.

## Costs and next design
Recorded 108.2807743 seconds model run wall time, of which 0.1157613 seconds measured engine work. Excludes model load/preflight. Original degree-ordered solver 0.6763717 seconds total for five negative tasks on user machine (controls separate); it is not matched in proposal count but is the relevant unrestricted computational baseline. No hybrid advantage. Do not simply increase the 16-proposal budget or retune guidance on these five negatives and claim generalization. V6 should use held-out problem families with meaningful symbolic cost, canonical semantic action generation rather than forcing character tokens, automatic cheap deductions, and matched end-to-end resource budgets. Investigate on-demand row-support inference with explicit work bounds, plus an ablation against direct symbolic search. Need a baseline with the same grammar and candidate space; real Qwen evaluation remains future work.
