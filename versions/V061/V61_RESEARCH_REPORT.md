# The Shape of a Problem · V61

## When does a clue earn its cost?

12 December 2026 · Finite experiments, internal proofs and a reproducible handover

**A positive result for discovery.** V60 needed the full probability table. Here the learner sees random labelled examples. On a problem with twelve anonymous clues, it recovered the useful triple in all twelve encodings at the larger sample size. Each individual clue and every pair carries zero information about the target. The confirmed strategy took **14 readings instead of 18** to produce a verified witness. A conventional tree search that looked three steps ahead also succeeded.

**A negative result for superiority.** Across all eight families, the confirmed portfolio averaged **16.790** readings against **16.706** for the validation-selected entropy tree. Lower is better. With the same independent confirmation test applied to the conventional tree afterwards, their means tied at **16.790**. We have useful evidence for searching combinations and checking them on fresh data. There is no evidence here that the project's proof-cost score is indispensable.

**The mathematical distinction.** A clue may change what we believe while leaving every worthwhile next action unchanged. For the proof search studied here, a free clue can save work exactly when some possible answer strictly reverses the preferred order of a pair of checks relative to a chosen optimal initial order. A paid clue must also save more than its price. Extending this idea to the timing of questions gives a sharp bound in section 6.

[Interactive lab](V61_Question_Lab.html) · [Original plan](PLAN.md) · [Exploratory extensions](EXTENSION.md) · [Reproduction](README.md) · [Claim ledger](CLAIM_LEDGER.tsv)

### 1 · A concrete discovery

Imagine eight sealed rows of four binary digits. Exactly one row has an odd number of ones. To finish, we must show all four original digits of that row. We can first buy up to three binary clues from a list of twelve. Every clue and every exposed digit costs one. Which clues should we construct a joint test from?

For the first shuffled triple instance, the selected learner asked **9, 10 and 12**, numbered from one. The planner received sample records with twelve bits and the odd row's identity. It did not receive the three positions, an XOR instruction, the target grouping or the probabilities. It separated examples by answers, compared the resulting checking bills and retained a depth-three tree. One particular leaf, three zero replies, gave these fitted counts including one pseudocount per row.

| Row | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 36 | 25 | 1 | 1 | 4 | 22 | 3 | 39 |

The learned order begins 8, 1, 2, 6. Under the simulator these four rows together have probability 15/16 at this leaf. For each of the eight possible replies, checking the favoured group first gives an expected rank of \( (15/16)2.5+(1/16)6.5=2.75\). Four digits per check plus three clues costs 14. Without clues every row is equally likely and the expected rank is 4.5, costing 18. The extra clue columns depend only on nuisance bits, so no pair can bypass the hidden triple.

The learner discovered the useful partition and how to act on it. The XOR explanation comes from auditing the generator. The program did not invent a symbolic formula or learn the parity proof rule. Its elementary operations were to intersect and complement answer sets, count, compare, reorder and recurse. This is discovery in a supplied finite question language.

### 2 · From information to changed decisions

**Setting.** At any history, let \(p_i\) be the current probability that row i is the unique witness. Opening it costs \(c_i>0\) and reveals whether it wins. Even the final row must be checked. A negative opening carries no side information beyond exclusion. Once the clue stage ends, a checking policy is an order along the path of successive failures.

**Known rule and useful identity.** Check in decreasing order of \(p_i/c_i\), with any fixed tie convention. For two adjacent rows i then j, the contribution from waiting for the other check is \(c_i p_j\). Reversing them replaces it by \(c_j p_i\). Sorting simultaneously minimises each such pair cost. The optimal expected remaining work is therefore

\[
R(p)=\sum_i c_i p_i+\sum_{i<j}\min(c_i p_j,c_j p_i).
\]

The same formula applies to unnormalised masses. The first sum is unavoidable witness work. The second is the cost of trying wrong candidates. We tested the identity against all 24 orders in each of 4,096 small integer configurations.

**Proposition A · Exact price of a clue.** Let Z be any available signal, including a whole adaptive transcript. Put \(w_{iz}=P(i,Z=z)\). Fix an optimal order before observing Z. Sum over pairs i before j in this order. The best expected reduction in checking work before paying for Z is

\[
G(Z)=R(p)-\sum_z R(w_{\cdot z})
     =\sum_{i\ \mathrm{before}\ j}\sum_z
        [c_i w_{jz}-c_j w_{iz}]_+ .
\]

**Proof.** Continuing to use the original order after every answer costs exactly its original expectation. In each answer cell the optimal order reduces each pair term to its smaller alternative. The amount removed is the displayed positive part. The witness terms cancel on summing over z. ∎

Thus the clue has strictly positive gross value exactly when an answer of positive mass makes at least one earlier row strictly worse per unit cost than a later row. Initial ties are allowed. The net value is G minus expected acquisition cost. For example, suppose two equal ten-reading checks have priors 80% and 20%. A symmetric clue with accuracy 65% changes both probabilities. Even when it points to the second row, the first is still more likely. Gross value is zero. At equal priors and 90% accuracy it saves four readings in expectation, before the one-reading fee.

**Corollary · First useful free experiment.** With a fixed menu of questions, the least maximum depth giving positive gross value is the shortest feasible conjunction of specified answers producing a strict inversion. Any useful adaptive tree contains such a leaf. Conversely ask the questions on that path as a fixed list. The event still occurs and acting optimally on other replies cannot hurt. This generalises to any finite decision problem with a fixed action set and expected losses. Replace an inversion by a cell where the initially optimal action is strictly suboptimal. It does not settle the best net value of adaptive acquisition. For arbitrary truth values of clues the conjunction may need both yes and no answers.

The ordered control is a particularly sharp distinction from V60. The odds move at depth one. Even complete access to every clue cannot strictly reverse the ranking. A statistical signal and a saving in necessary work have different thresholds.

### 3 · Frozen experimental design

The [plan](PLAN.md) was hashed before data generation. We then hashed the generator, data and learner before training, the selected and confirmed policies before full-law scoring, and the scoring script before evaluation. These are local integrity records, without an external timestamp or preregistration. The benchmark is synthetic and designed by us. The learner is isolated by its input interface. The simulator's laws were known to the experiment designer.

**What is supplied.** Eight disjoint rows with one odd row and lengths known to the learner. Each row is uniform conditional on its parity and independent of clues and other rows conditional on the target. A proper subset of its positions reveals nothing about parity. Opening a row exposes all its bits, even when its identity is already deduced. The original comparison allows at most three one-bit clue purchases before any row is opened. A prediction alone is never a certificate.

There are ten independent fair latent bits, one redundant complemented column and a rare AND column. Display order, bit polarity and row names vary. The target distribution generally places 7/8 of the mass uniformly on a selected group and 1/8 uniformly over all eight rows. The [generator](sim.py) and plan specify the exceptions. Costs are four per row except as indicated.

| Family | Hidden dependence or control |
|---|---|
| Braid | XOR of three bits selects one half of the rows. |
| Fork | A selector determines which two other bits name the target together with it. |
| Votes | XOR of two three-bit majorities selects a half. Each check costs eight. |
| Triangle | Presence of a triangle among four vertices selects a half. Six anonymous clues are edge indicators. |
| Mixed | An XOR and two individual bits select a row. Four checks cost two each and four cost ten each. |
| Ordered | A weak signal shifts mass between the most and least likely rows, preserving an optimal order. |
| Rare | One of 64 trigger patterns enables a clue about the target half. |
| Null | No combination has information about the target. |

Each family has twelve independently shuffled encodings and sample draws. We fit using 128 or 1,024 examples, select with a separate 64 or 512 and confirm with a further 64 or 512. Smaller samples are prefixes within each stage. The larger confirmed strategy therefore consumes **2,048 labelled examples per encoding**. Neither sample size is a count of unique worlds. Each labelled example contains all twelve clue values and the odd index. Sampling is with replacement. The two sizes and methods are paired. Re-encodings are not new mathematical domains.

For scoring, enumerate all 1,024 underlying clue assignments and eight target weights per encoding. Each joint mass is an integer multiple of 1/65,536. The population mean for each frozen policy is computed exactly, apart from decimal reporting. Each encoding and each family gets equal weight. Variation across the 12 training draws remains. There is no generalisation claim to other problem populations.

**Methods.** At a leaf use the row counts plus one per row for forecasts and order by those weights divided by check price. Rank ties use the displayed index. No clues uses the fitted prior. The earliest association rule takes the highest empirical information gain at the smallest positive depth, which was one throughout. Sampling noise creates apparent single-column effects even on Null. Fixed-list methods exhaust all 298 subsets of size one to three, by either empirical information or expected checking cost. Greedy splitting uses immediate information. The global entropy tree minimises the sum of leaf sample sizes times empirical entropy across a bounded tree, allowing steps of zero immediate value. Select the depth of these methods from zero to three by validation cost.

The proof-cost tree compares stopping with trying each remaining question, recursively adding both child costs and one unit for every example reaching the node. The stop bill uses unsmoothed sample frequencies with the stated smoothed order. A split-sample variant estimates the order on the first half and charges work on the second. These are optimisations of defined sample objectives. The cost tree need not give the true optimum. Empty-child splits are skipped in tree construction, and entropy ties within numerical tolerance favour stopping. A fitting-only greedy policy does not force zero-improvement splits. The portfolio picks the best of 16 stored candidates by mean validation bill, preferring no questions on a tie. All search arms have the same clue menu and depth cap. Computation and use of additional labels differ.

**Independent confirmation.** Compare the selected strategy to the fitted prior, on each fresh example, by the savings D including clue costs. Set \(B=3+\sum_i c_i\). For each \(t\) in \(\{1/8,1/4,1/2,3/4,1\}\) form the product of \(1+tD/B\) over the confirmation cases. Use the selected strategy only if the mean of those five products reaches 20. Otherwise retain the no-clue order.

Conditional on fitting and selection, under the null of nonpositive mean savings the factors are nonnegative with mean at most one. Independence gives each product expectation at most one. Their average has the same bound. Markov's inequality gives release probability at most 1/20 under that null. This is per selected policy under independent, identically distributed confirmation and future data. It provides no simultaneous guarantee over a research programme or under distribution shift. The matched audit independently checked threshold decisions using integer products.

### 4 · Results

The primary outcome counts clue readings plus every row bit needed to exhibit the witness. These are deployment costs. Section 5 adds training and computation costs. “Losses” compares exact conditional performance with the fitted no-clue order on each of 96 settings at that size.

| Method | Total at 128 fit | Total at 1,024 fit | Clues at 1,024 | Proof at 1,024 | Losses at 1,024 |
|---|---:|---:|---:|---:|---:|
| No clues | 19.573 | 19.477 | 0 | 19.477 | 0 |
| Earliest empirical association | 18.927 | 18.794 | 1.000 | 17.794 | 72 |
| Greedy entropy tree | 17.678 | 17.172 | 0.865 | 16.308 | 1 |
| Fixed list by information | 17.399 | 17.012 | 1.094 | 15.918 | 1 |
| Fixed list by checking cost | 17.303 | 16.897 | 1.250 | 15.647 | 1 |
| Global entropy tree | **17.147** | 16.706 | 1.333 | 15.372 | 3 |
| Proof-cost tree | 18.347 | 16.743 | 1.667 | 15.077 | 6 |
| Split-sample proof tree | 18.473 | 16.770 | 1.628 | 15.143 | 13 |
| Selected portfolio | 17.194 | **16.657** | 1.448 | 15.209 | 2 |
| Confirmed portfolio | 17.295 | 16.790 | 1.021 | 15.769 | 0 |
| Known-law prior | 19.473 | 19.473 | 0 | 19.473 | 0 |
| Known-law optimum | 16.590 | 16.590 | 1.500 | 15.090 | 0 |

**The primary comparison failed.** The confirmed portfolio was cheaper than the global entropy comparator on four settings, equal on 82 and more expensive on ten at the larger sample size. The disadvantage was 0.084 readings per case. At the smaller size it won more often than it lost, 21 versus 12, but the larger losses made it worse on average by 0.148. Against the fitted prior, the confirmed policy saved 13.8% at the larger size. It recovered about 93.1% of the difference between that prior and the known-law optimum. This latter comparison includes the value of knowing the exact prior.

| Family at 1,024 fit | No clues | Entropy tree | Selected | Confirmed | Known-law optimum | Released / 12 |
|---|---:|---:|---:|---:|---:|---:|
| Braid | 18.000 | 14.000 | 14.000 | 14.000 | 14.000 | 12 |
| Fork | 18.000 | 8.750 | 8.750 | 8.750 | 8.750 | 12 |
| Votes | 36.000 | 35.055 | 34.826 | 35.875 | 34.500 | 1 |
| Triangle | 16.031 | 16.180 | 16.027 | 16.031 | 15.844 | 0 |
| Mixed | 19.000 | 10.880 | 10.880 | 10.880 | 10.875 | 12 |
| Ordered | 12.781 | 12.781 | 12.771 | 12.781 | 12.750 | 0 |
| Rare | 18.000 | 18.000 | 18.000 | 18.000 | 18.000 | 0 |
| Null | 18.000 | 18.000 | 18.000 | 18.000 | 18.000 | 0 |

**Where discovery worked.** In Braid at 1,024, the greedy tree averaged 17.625, while fixed three-clue enumeration and the global tree both achieved 14. At 128, the portfolio selected the hidden triple on every path in all twelve encodings, but confirmation allowed only six. In Fork, knowing the first answer changes which two questions to ask next. The entropy tree attained 8.75 against the best validation-selected cost-based fixed list at 10.5. These tasks distinguish deep search from adaptation. Conventional methods explain both successes.

**Where discovery struggled.** Votes admits a cheaper proof after one reading from each of two hidden groups. The 1,024-example portfolio found such two-question paths throughout ten of twelve policies. Confirmation passed just one. The graph problem's maximum saving over the known prior was only 0.1875, too small to justify adoption under our confirmation rule on the observed samples. Ordered permits no strict improvement over its true optimal order. A learned policy can still improve over a misordered sample prior. Rare has a genuine signal but no profitable three-question plan even with the true law. In Null the unvalidated proof tree spent 21 instead of 18 at the smaller sample size. Ignoring the cost of sampling error would reverse the lesson.

**Selection error.** At 128 fit the portfolio appeared to save 3.090 readings on its selection cases. The independent estimate was 2.421 and the exact saving 2.380. At 1,024 these numbers were 2.961, 2.856 and 2.820. The smaller portfolio selected 64 alternatives to the reference, of which 23 failed to improve it strictly. It released 29 useful policies and missed 12 useful ones. The larger selected 66 alternatives, of which 11 failed to improve the reference strictly. It released 37 useful policies and missed 18. Neither batch released a non-improving policy. The zero count is a finite observation.

**Probability quality.** Multiclass Brier is the mean sum of squared errors against an eight-entry one-hot outcome. TV is the mean total variation between forecast and actual conditional row probabilities at a leaf. The confidence gap averages the absolute difference between the declared probability of the most likely row and that row's true frequency within the leaf. All three are lower when better. Comparing TV across trees of different depth also changes the target being estimated. A trivial prior is easy to calibrate.

| Method at 1,024 | Brier | TV | Top prediction accuracy | Mean top confidence | Leaf confidence gap |
|---|---:|---:|---:|---:|---:|
| No clues | 0.870 | 0.033 | 14.25% | 15.65% | 0.015 |
| Global entropy | 0.738 | 0.049 | 29.70% | 30.94% | 0.025 |
| Proof-cost tree | 0.735 | 0.056 | 30.10% | 31.79% | 0.029 |
| Selected | 0.737 | 0.056 | 29.91% | 31.12% | 0.029 |
| Confirmed | 0.740 | 0.046 | 29.32% | 29.98% | 0.024 |

Every method continues until a raw witness is checked. A first guess near 30% accuracy is compatible with eventual certainty. The promise makes this possible. Absent that promise, a verified odd row would still establish its own oddness, without establishing uniqueness.

**Matched confirmation, exploratory.** The preselected comparison makes one method prove a positive saving while allowing the other to deploy from validation alone. We subsequently applied the same guard to the entropy tree. It gave 17.311 versus 17.295 for the portfolio at 128, and **16.78971354 for both** at 1,024. At the larger size only two encodings differed in cost and their differences cancelled. Replacing the conservative bound B by the largest possible downside over all answer leaves and target rows, floored at one, gave 17.226 versus 17.210 at 128 and no change at 1,024. The exact [paired results](matched.csv) are retrospective. Reusing those cases for analysis does not create another independent trial.

### 5 · What did it cost?

**Buying examples.** If each example requires all twelve clues and checking all rows to assign the training label, the average bill is 12 + 38 = 50 readings. This is an explicit high-cost collection scenario. The synthetic generator samples labels directly and historical labels may be free. The no-clue prior in this scenario uses only the n training labels at 38 readings each. The portfolio uses 1.5n examples for selection and 2n if confirmed. The proof tree alone uses n. For equal numbers of future cases per encoding, amortisation is incremental collection work divided by mean savings over the prior, rounded up.

| Method | Extra readings at 1,024 | Future cases to break even at 128 | At 1,024 |
|---|---:|---:|---:|
| Proof-cost tree | 12,288 | 1,253 | 4,496 |
| Global entropy tree | 37,888 | 1,953 | 13,674 |
| Selected portfolio | 37,888 | 1,991 | 13,436 |
| Confirmed portfolio | 63,488 | 3,484 | 23,630 |

For the larger confirmed strategy, 102,400 collection readings in total would take 38,112 subsequent cases to cover if the comparator's labels already existed at zero extra cost. On a family where the guarded strategy never changes the plan, there is no recovery of new training costs. These are scenario calculations, excluding CPU time, under stable reuse. They argue strongly against building a large labelled table solely to solve one new problem.

**Computing the plans.** The full sample contains 196,608 independently drawn records across all encodings and stages, with smaller training runs reusing prefixes. A table of depth at most three has \(1+24+264+1760=2049\) potential answer cells. Across 192 fits, 393,408 such cells were tabulated. Both fixed searches together scored 114,432 subsets. The information, cost, split-sample and greedy tree routines respectively considered 547,041, 494,479, 489,341 and 22,471 nonempty transitions. The split-sample arm uses the second half to decide whether a branch is nonempty.

One local CPython 3.12.16 run used 0.75 seconds to generate samples and laws, 7.08 seconds for fitting, selecting, confirming and associated output, and 5.51 seconds for scoring including full-law policy construction. Component totals for learning were 3.65 seconds for shared tables, 0.96 for cost trees, 0.42 for split-sample trees, 0.47 for entropy trees, 0.015 for greedy trees, 0.14 for both fixed-list methods, 1.23 for validation and 0.165 for confirmation. Timing depends on the order of calls and shared computation. This is an equal clue-budget comparison with explicit compute accounting. There was no equal CPU race. Some comparator arms do not need all the shared tables.

Bitsets grow with the number of examples. With p candidate questions and cap d, the cell count is \(\sum_{j=0}^d 2^j {p\choose j}\), which is expensive as d grows. Counts, rank comparisons and true expected bills use integer arithmetic with exact binary denominators. Information scoring uses floating point logarithms and stated tie tolerances. The guard's threshold was rechecked with integer arithmetic. Simulation, intermediate results and machine-dependent timings are retained.

**Verification.** All 3,072 stored model validation totals were recalculated using independent cross-product ordering. A second implementation rechecked both primary arms in every encoding and size across all weighted worlds, 384 exact means. Eight full-size sample cost trees were compared with an independent list-based recurrence. The scorer tested 110,912 reachable leaf–target pairs using actual binary rows and a deterministic orientation per pair, across candidates and full-law references. It checked parity, raw values, identity and price. Other orientations give identical costs because the plans use only the parity at the end of an opening, and the unique odd location determines the result of each check. This is an argument about every orientation plus representative execution, not brute-force enumeration of every digit string. The independent audit took about 16.23 seconds. Reproduction instructions and file formats are in [README.md](README.md).

### 6 · Could we buy a clue only when needed?

This section is a follow-up prompted by the confirmation losses. It changes the observation contract. A full-law observer may interleave the original three clue purchases with whole row checks. For compatible target masses w at a clue transcript and remaining rows S, put \(M=\sum_{i\in S} w_i\). In unnormalised units, opening row i costs \(Mc_i\) plus the continuation on S without i. Buying a clue costs M plus both child continuations with the same S. Zero mass has zero cost. Take the minimum. Recursion terminates because each action consumes a row or a question. We also independently recomputed the original two-stage optimum using the pair formula in section 2.

**Negative result.** Across the eight families the expanded optimum never improved on the original optimum. The calculation used one encoding per family, since bijective row and question relabelling and answer flips preserve the optimum. It covered 3,904,560 transcript–subset slots and 20,958,555 action comparisons in 5.07 seconds. The independent two-stage values agreed with every shuffled full-law reference. The absence of an advantage in these examples is not a general theorem.

**Proposition B · Sharp upper bound for delaying questions.** Under the one-witness model with freely available fixed binary clues, positive opening costs and at most d unit-cost clues, the optimal expected bill with all questions upfront exceeds the optimal interleaved bill by at most d. For every positive integer d this upper bound is a supremum over instances.

**Upper bound.** Before opening anything, simulate an optimal interleaved strategy along its all-negative opening path. Supply each requested clue using the actual clue oracle. Record the opening order. When a simulated history becomes impossible, end the simulation and append unchecked rows in any order. Now actually open rows in the recorded order until success. For any real target, the simulation agrees with the interleaved run through the true positive opening, because every earlier opening was negative. It may have bought extra clues after that simulated opening. It buys at most d in total and incurs exactly the same row costs. This uses clues whose values do not change with opening history.

**Approaching the bound.** Let a common row have probability \(1-1/k\) for integer \(k\ge3\). With probability \(1/k\), the target is uniform among \(2^d\) other rows. Each opening costs \(2k\). The d clue bits name the rare row when one wins, and are fair independent bits on the common case. Asking them leaves the common probability unchanged. After j upfront bits the common row still comes first, followed by \(2^{d-j}\) equiprobable alternatives. The conditional expected total including purchases on that transcript is

\[
2k+j+2^{d-j}+1 .
\]

Its minimum is \(2k+d+2\), reached at j equal to d or d−1. Checking the common row first and buying d bits only on failure costs \(2k+2+d/k\). Thus delaying saves at least \(d(1-1/k)\), arbitrarily close to d. The proof requires only this achievable interleaved policy. An independent dynamic program verified its optimality at d in {1,2,3} and k in {3,8,64}. At d=3, k=8 the two bills are 21 and 18.375. ∎

**Why it matters.** A mathematical subproblem can appear expensive because we have charged every solution for it. A cheap earlier check may make it necessary in only a small fraction of cases. The upper bound concerns the extra price of acquiring information in this precise model. It is not a bound on open-ended mathematical invention.

### 7 · Context, inherited limits and next step

The ranking rule belongs to the literature on [guessing with unequal costs](https://arxiv.org/abs/2005.06666) and [guessing with side information](https://www.mdpi.com/1099-4300/22/1/39). The distinction between information and improved decisions is central to [value-of-information analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7034331/). Compare the bounded recursion with [optimal decision trees by dynamic programming](https://kjgm.github.io/publication/2023_streed), and the release rule with [betting tests for bounded means](https://arxiv.org/abs/2010.09686). The project contribution here is their application to remaining proof work, the explicit pairwise and timing arguments and the controlled tests. The mathematical arguments are internally checked. No claim of priority or independent review is made.

V60's paired search found a location faster and essentially tied on proof cost. Its explicit-world basis search was slower than direct enumeration, and its odd-row witness could not establish uniqueness outside the promise. V59's fixed-pair, prior-weighting, rejection and omitted-language negatives still apply. Preserve the arithmetic regression, V58 counting losses, V57 omissions, V56 random tie, V55 cost losses, V54 saturation and V53 calibration results. V61 adds evidence within a fixed synthetic language. It supplies target labels, raw verification rules and question columns. It does not learn how to translate an arbitrary problem into them. No model, human experiment or olympiad trial was run here.

**V62 proposal.** Test the need for those labels directly. Use an independently specified set of small mathematical tasks in which a valid witness can be checked without knowing which approach should succeed. Generate cheap candidate tests from the input using the elementary grammar, train on other instances, and withhold whole structures. Compare the complete cost of verification-first search, interleaved questioning, ordinary pruning and direct enumeration. Include simple problems in which learning cannot pay. A failed transfer is useful evidence. Schedule the next mixed olympiad transfer within V62–64 as planned after V59, separating manual mathematical work from evidence of engine performance.
