# V48 | From a proposed plan to a checkable answer

The Shape of a Problem · 12 December 2026

**Return to the engine now.** V48 delivers a first interactive decision module. It takes a Boolean expression, a truth table or a set of parity equations. It finds a strategy, lets the user play against it and exports a proof of optimality. This is a new standalone module. The earlier Qwen harness and the human study remain separate. The broader aim is an engine that chooses mathematical representations and explains its reasoning across domains.

## What changed

V47 paid to construct one-visit prices throughout a residual search space before checking proof obligations. V48 replaces those prices with feasible strategies constructed when needed. It receives no visit limit, block, target price, decision tree or lower bound. The input language and task type are still selected by a person. All input assignments are enumerated. This is a test of strategy discovery within a formal language.

Try **False equation** in Shape_Decision_Lab_V48.html. The V37 example asks for any false line among seven parity equations on six bits. The engine converts each assignment into the set of lines it falsifies. It may stop when the intersection over remaining assignments contains a line, even if the complete patterns differ. It starts with a plan costing six, finds a plan costing four beginning at d, and proves no strategy costing three works. The user can pick either answer at each step. The solver received the equations and prices alone. This is a historical regression example.

## How the engine works

There are n independent bits with positive integer prices. Each full assignment permits a nonempty set of answers. The task is to return any valid answer at minimum worst-case total price. A residual fixes some bits. If it has no common answer then every tree must make a read.

1. Construct an upper bound. Mark a bit active if changing it can change the permitted answer set. Reading all active bits suffices, since any two assignments agreeing on them are connected by flips preserving the set. Call their total price C. Rank reads by price plus maximum child C, then sum of child caps, then index. Build a feasible strategy recursively using the first active read. Its price T is at most C by induction. No full family of subproblems is required.
2. Challenge that plan. To prove the cost is at least b > 0 at a nonterminal, every first read of cost c < b must have an answer requiring at least b−c more. Reads costing at least b need no child proof. For Boolean functions, any monomial of nonzero real multilinear coefficient supplies a lower bound equal to the price of its variables. This follows by expanding the indicators of accepting leaves. For general relations the cheap substitute is minimum remaining read price.
3. Either give a proof or construct a better tree. Try the reply with larger constructed plan cost first, or in the comparator the larger lower bound. When that reply fails, exact search tries the other. If both fail, both returned child plans cost strictly less than b−c. Joining them gives a strategy cheaper than b. A terminal gives a zero-cost strategy. The plan-guided mode can also stop a challenge early when C < b. A greedy ablation abandons the challenge on a failed first reply and reports only the feasible upper bound.
4. Rechallenge at the improved price. Recursions remove one bit, and successful improvements strictly decrease a nonnegative integer. Thus exact search terminates with a matching feasible tree and lower certificate. Only the successful reply for each affordable read needs to be exported. The checker evaluates every assignment against the tree and checks the lower proof separately by direct alternating sums and recursive obligations. It verifies the encoded table, not the correspondence to a user's intended meaning.

This uses conventional minimax, degree and threshold reasoning. The tested design choice is using an executable upper strategy to order lower-bound proofs. V47's scalar theorem still requires all its constraints. V48 never treats a sample of them as a global lower bound.

## First batch, frozen before implementing the solver

The 160 distinct priced records use six to eight bits, 40 each of graph reachability, weighted threshold, indexed lookup with possible parity and random decision trees. Half use equal prices. The first three groups all had optimal initial plans. The last had 24 of 40. In tree1 the price fell from 22 to 16. Of 160 final lower proofs, **154 closed at the root by degree**. This makes the batch relatively easy for conventional algebra.

| Exact mode | States built | State and target pairs | Median batch ms | Separate check ms |
|---|---:|---:|---:|---:|
| Plan-guided | 34,700 | 758 | 14.88 | 43.84 |
| Degree-first | 30,203 | 1,587 | 14.73 | 43.17 |
| Direct minimax | 63,263 | — | 31.76 | 44.11 |

All three agreed on every cost. There were 495,720 possible partial assignments in total. Plan guidance cut the number of proof obligations relative to degree-first, but constructed 4,497 more states. Their timings were close. The greedy modes certified 144 and 142 plans respectively. Neither gave a false certificate.

The unchanged V41 Python engine agreed on every case in raw and dynamic block modes. They visited 11,242 and 10,435 recursive states, taking 0.288 and 0.734 seconds respectively inside the solver. The dynamic mode found 885 binary blocks across states. Its state representation prunes irrelevant variables and merges equivalent residual tables. Those counts and language runtimes are not directly comparable with JavaScript. The old plans were cost cross-checks, outside the new proof format.

## Follow-up, selected after seeing the first batch

We then froze 40 inconsistent parity systems on six or seven variables. The first n rows form a random binary basis. The last is their sum, with an odd parity of right sides. Thus all odd violation patterns occur. The solver gets the output masks and prices. It ignores the generator's stored coefficients. These are constructed stress cases, not independent holdouts.

| Exact mode | States built | State and target pairs | Median batch ms | Separate check ms |
|---|---:|---:|---:|---:|
| Plan-guided | 43,569 | 14,333 | 35.35 | 96.02 |
| Minimum-price first | 31,543 | 18,675 | 27.86 | 92.23 |
| Direct minimax | 51,685 | — | 23.56 | 93.06 |

**Neither greedy method proved a single optimum**, even though four starting plans were optimal. All three exact methods agreed on all 40. Exact search improved 36 starting plans. The plan-guided method constructed 33,984 feasible subplans against 1,340 in the minimum-price comparator. It built 75% of the 58,320 possible residual states. Here direct minimax won on time. Reduced proof obligations alone are a poor performance metric.

Across both batches, the Python verifier checked 1,000 first-pass records, including upper-only outcomes. The three exact methods supplied 600 complete certificates. Another 674 small cases compared search modes over all three-bit Boolean functions and all two-bit relations with two possible answers under two price schedules. The V37 transfer and three other demonstrations passed separately. Replay matched all saved deterministic results.

## Costs and limits

Node 24.24.0 and Python 3.12.16. Timings are medians of five warm batch sums in rotating method order, covering setup, feasible targets, search, extraction and JSON serialization. Verification is one separate batch excluding JSON decoding. No timing includes human encoding. Replay logs wall times for generators, running all methods, comparison, checks and compilation of the HTML, including process startup. Peak child RSS across the replay was 118,020 KiB. Browser interaction time was not measured.

There are at most 3^n residuals and up to sum of prices positive thresholds per residual. Constructing active sets scans at most n times 2^k entries for k remaining bits. Degree calculations use exact small integer coefficients with magnitudes bounded by 256. The full input table, strategy and proof may grow exponentially. The interface caps n at eight, prices at 99 and answer labels at 16. It does not handle continuous variables or free-form proofs.

The assembled page logic was exercised with simulated controls, including export, validation and answer paths. The Chromium launcher lacked its executable. Visual layout and real browser download behaviour remain unverified. The independent verifier and the embedded solver were exercised directly.

## Engine direction

Make V49 an engine integration checkpoint. Bring a genuinely different earlier capability, such as V25 affine separation and obstruction witnesses, under the same input, candidate, failed obligation and independent check workflow. Require a conventional comparator, explicit unsupported cases and counterexamples where the first language fails. Keep problem translation separate from solving. Use the next mixed olympiad day around V49–51 to record which steps the tool can actually execute. A human translating a key observation deserves credit for it. Controlled model evaluation still requires the frozen endpoint, independent tasks and grading. No research priority or general amplification claim.
