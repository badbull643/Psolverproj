# The Shape of a Problem · V60

## How can a search discover a useful intermediate question?

12 December 2026 · Mathematical arguments, a finite census and exploratory follow-ups

**Finding.** A search can construct an informative question from several questions whose individual answers carry no information about the goal. It can even certify that no shorter list would tell us anything. In the most general version tested, the inputs are a table of possible answers and their probabilities under competing explanations. The search needs no description of the formula that generated the explanations.

**Limit.** The first clue can be weak, and finding the right place to look can leave an expensive proof. On the main test, combining readings located the fault in 4.906 calls on average versus 5.305 for a conventional two-step planner. Producing the required proof took 8.927 versus 8.924. Our own simpler strategy using only individual readings finished in 8.143. The precise advantage depends on the output contract and the cost of a combined reading.

[Interactive examples](V60_Question_Lab.html) · [Original plan](PLAN.md) · [Reproduction and data guide](README.md) · [Claim ledger](CLAIM_LEDGER.tsv)

### 1 · A small example of the idea

Nine fair independent bits are secretly grouped into three triples. Each triple votes by majority. We want to predict whether an odd number of triples vote yes. The search receives nine columns of answers on 512 possibilities, plus the two distributions of possibilities corresponding to even and odd outcomes. We withhold the groups, majority operation and combining rule. It selects columns 1, 4 and 7 using intersections of yes sets.

Any two readings leave at least one entire vote hidden and fair, so the odds remain exactly even. Reading one bit in each triple makes every vote agree with the observed bit with probability 3/4. The probability that the observed parity gives the correct result is

\[
(3/4)^3+3(3/4)(1/4)^2=9/16.
\]

The selected readings move the odds to **56.25% versus 43.75%**. They never settle this example by themselves. The search detects a change in distribution. The explanation by votes and the interpretation of the best predictor are our analysis. With these exact worlds, a simple exhaustive search finds the same clue faster.

The more general operation is to **intersect possible answer sets, compare their weights under competing explanations, and keep an intermediate set if it could contribute to a later difference**. Discarding everything with no immediate contrast destroys the route to the answer. This extends the previous checkpoint, where we supplied the ordering that made a binary search possible.

### 2 · The first informative experiment

This section is an exploratory extension after the main comparison. It gives the broader principle first. The primary study begins in section 3.

**Model.** A hidden world belongs to a finite set. Each legal binary question has a fixed answer on each world. Given the current history, every live target class has positive prior probability and a specified distribution on worlds. All questions remain available at unit cost. A first clue means that the distribution of the transcript depends on the class, or equivalently that some possible transcript changes the odds. It need not eliminate a class. Correlated observations are allowed. History-dependent instruments that change the world require a separate model.

**Proposition A.** The smallest maximum number of questions needed for any positive information is the smallest number of yes sets whose intersection has different probability under two live classes. If there is no such intersection, the target is invisible to all strategies. Adaptive choice cannot improve this first threshold.

**Proof.** A particular leaf of a deterministic decision tree is an intersection of yes sets and complements. Expand each complement as one minus its indicator. The leaf probability is a signed sum of intersection probabilities involving no more questions than the path length. If all such probabilities agree across classes, every leaf has the same probability across classes. Mixing over independent random seeds cannot help. Conversely ask all questions in a shortest differing intersection, in advance. Its all-yes outcome already distinguishes the distributions. For finite alphabets, use indicators of individual response values. Each factor uses one observed question. This argument can be reapplied after conditioning on any positive-probability history. ∎

**Construction without a supplied winning intersection.** Begin with the constant indicator. Multiply retained indicators by each legal yes indicator, one degree at a time. Check each resulting set's probability contrast. Retain actual intersections independent over the rationals of all those already retained. Record parent and question. When the span stops growing, no further clue exists. To see why this pruning is safe, all products of degree at most k are spanned by retained products up to k. Multiplication by another indicator is linear, so their extensions span the next degree. Repeated indicators are idempotent. By induction a differing product cannot be missed or first found late. A zero-contrast product can be essential to the span. Dependence is tested on the full world indicators, never just the vector of class probabilities.

For N explicit worlds and p questions, at most N retained vectors generate at most pN trial extensions. Dense elimination costs up to order pN³ field operations with order N² basis storage plus the input and contrasts. Rational bit costs matter. The implementation uses integer elimination and divides out common factors, with no fitted tolerances. The world table may already be exponentially large in the original input. It contains substantial information, including which worlds support each explanation. We have not learned this model from samples.

**Checks.** For all 32,385 unordered pairs of distinct nonempty subsets of the three-bit cube, use the uniform law on each subset, allowing overlap. The basis method, direct intersection enumeration and direct marginal comparisons agreed for every pair. The minimum was one for 32,081 pairs, two for 301 and three for 3. These are counts within an artificial census.

| Exploratory table | First clue | Basis extensions | Direct subsets | Basis / direct time, ms |
|---|---:|---:|---:|---:|
| Nine bits, majority votes | 3 | 100 | 61 | 6.45 / 1.23 |
| Seven-bit parity | 7 | 442 | 127 | 2.35 / 0.32 |
| Same with shuffled complements | 7 | 1,285 | 6,486 | 20.71 / 5.59 |
| Withhold one of seven bits | impossible | 192 | 63 | 1.26 / 0.19 |
| Replace one bit by full parity | 1 | 1 | 1 | 0.03 / 0.01 |

The last row is an invertible recoding deliberately supplying the useful answer. Its purpose is to refute invariance under changes of the physical reading alphabet. Relabelling questions preserves the minimum. Replacing questions with new combinations need not. Restricting the alphabet can destroy every possible clue. The method reduced trial counts on redundant input while losing on elapsed time. The direct baseline also uses the intersection identity. A final control compares probabilities of yes of zero and one in a million. Its first clue costs one. With equal priors, the optimal success probability is only 0.5000005. Neither minimum degree nor an arbitrarily small nonzero contrast is an adequate score for practical utility.

### 3 · Frozen main experiment

**Problem.** A known binary matrix H has m independent rows and n columns. An unknown binary vector x has exactly one failed check, so Hx is a vector with a single 1 at the unknown row i. We use arithmetic modulo two. Each row is equally likely and, conditional on it, every compatible x is equally likely. The engine is given H and the promise. Row order and column names are shuffled. It receives no graph, separator, ordering of locations, recommended combination or hidden values. It is given the linear language and the permitted measurements.

A call reads one bit or the exclusive OR of two bits. Each costs one answer. A combined call touches two positions. We track three obligations separately.

1. Refute the hypothesis that all checks are even, using the observed answers and H alone.
2. Locate the bad row using the one-failure promise.
3. Supply individually observed values for every position in that row and check odd parity. This is the primary endpoint.

A combined answer may help with the first two obligations. It is inadmissible in the specified raw proof, even when algebra would allow a missing bit to be inferred. This is a deliberately demanding output condition. On other tasks an algebraic proof may suffice. V60 does not prove that all mathematics requires raw witnesses.

We used eight instances of each of six families. Three are binary incidence matrices with one vertex row omitted. One is a cycle of length nine, one a wheel with eight rim vertices and one a three-by-three grid. Two families are independent random matrices before rank and row-size filtering, with inclusion probabilities one half and one quarter. The last has four rows with all fifteen distinct nonzero binary columns. This is the simplex example. The first five have eight rows. There are 4,528 matrix entries in total. The original [plan](PLAN.md) and [generator](data.py) specify the sampling. Permutations stress tie-breaking. They do not constitute independent evidence about a population.

**What the engine constructs.** Combine rows by symmetric difference of their supports. For an incidence matrix, an edge internal to a chosen vertex set occurs twice and vanishes. The remaining bits form its boundary. No graph procedure is supplied. More generally a coefficient vector λ produces a question about the hidden site because

\[
(\lambda H)x=\lambda_i .
\]

A useful combination separates live rows into two nonempty groups. Remove any part already known, partition the rest into singletons or pairs, observe those values, and combine the replies. Recompute the live set and repeat. A partial construction stops early if a constituent question itself splits the live set. The implementation compares every row combination with branch sizes a and b using ab divided by the required additional calls, then prefers smaller support and earlier coefficient mask. This score is a heuristic. It ignores future verification work.

**Proposition B.** With previous measurement rows Q and live locations I, set

\[
d_*=\min_{\lambda\ \mathrm{nonconstant\ on}\ I,\ \mu}
                |\operatorname{supp}(\lambda H+\mu Q)|.
\]

If every parity of up to r coordinates is available, the exact further cost of the first location information is \(\lceil d_*/r\rceil\). With forbidden coordinates, restrict the residual support to the accessible positions, allowing infinity.

**Proof.** Conditional on a live location, the world is uniform on a translate of the common kernel of H and Q. A reading outside their joint row span has a fair answer in every class, by translation by a kernel vector flipping it. A reading in the span equals a function of the known answers plus λ evaluated at the location. Before the first split, replies are either fair in all classes or fixed and common. At the first split the new question, some earlier new questions and old Q therefore express a combination λH distinguishing live sites. At most rt coordinates can occur in t new questions. Conversely, break the minimum residual into groups of size at most r and XOR their answers with the known correction. This forces a split by the last answer. ∎

**How the minimum is implemented.** Earlier two-bit queries connect coordinates whose relative values are known. A singleton pins its whole connected component. Each unpinned component with odd intersection with the desired support needs at least one representative. A spanning tree lets us replace all others by the least-index representative with a known correction. This achieves the minimum for that λ. Reading those representatives in groups costs exactly the rounded-up support divided by the capacity. The method still enumerates \(2^m\) combinations per catalogue. This proof establishes a minimum for first information. Achieving the best complete proof requires additional choices.

**Comparators.** Scan visits checks in supplied order, reading missing bits until the location is determined, then finishes the certificate. Full balance bisects the possible assignments as evenly as possible. Site balance maximises immediate information about the location. Rejection maximises the chance to exclude the all-even model while live, then uses site balance. Two-step planning minimises expected remaining location count after two adaptive observations, breaks ties by the immediate gain and replans after one. All use the same individual and paired actions except scan and the singleton synthesis ablation. Equivalent readings under earlier observations are represented once. Ties favour singletons and then smaller masks. This equivalence holds for localisation, while the particular physical singleton chosen can affect later verification. No claim of two-step optimality for proof cost is intended.

### 4 · Results

All seven policies returned the correct location and complete raw values on all 88,512 compatible matrix–assignment pairs, for 619,584 executions. Every cost in this section weights families equally, then instances and locations equally within family. The extra column counts verification calls after localisation. Touches include both positions in each paired call and all final checks. Worst is the largest complete cost in the census.

| Method | First split | Exclude all-even | Locate | Extra | Complete | Touches | Worst |
|---|---:|---:|---:|---:|---:|---:|---:|
| Scan | 3.917 | 8.083 | 9.234 | 0.281 | 9.516 | 9.516 | 16 |
| Full balance | 6.521 | 7.492 | 8.526 | 0.888 | 9.414 | 9.612 | 15 |
| Site balance | 2.458 | 5.221 | 6.094 | 3.201 | 9.294 | 12.563 | 17 |
| Rejection | 2.813 | 4.195 | 6.487 | 3.201 | 9.688 | 13.349 | 18 |
| Two-step | 2.542 | 4.401 | 5.305 | 3.620 | 8.924 | 12.529 | 16 |
| Synthesis, single | 3.438 | 5.932 | 7.253 | 0.891 | **8.143** | **8.143** | **14** |
| Synthesis, paired allowed | **1.875** | **4.042** | **4.906** | 4.021 | 8.927 | 13.096 | 16 |

The gain over two-step planning in location cost was 0.3984. The additional verification cost was 0.4010. Across the 352 matrix–site combinations, synthesis with pairs finished sooner in 97, tied in 157 and took longer in 98. Weighting these combinations equally gives 8.392 versus 8.438 for two-step. Weighting every compatible assignment equally across matrices gives 13.247 versus 12.922 because simplex has many nuisance assignments. The tiny aggregate difference has no robust direction.

**Breakdown.** The fourth and fifth result columns provide a retrospective reference, the exact best individual-only method for each endpoint optimised independently. The last column is the frozen singleton synthesis. All entries are mean calls.

| Family | Paired locate | Paired complete | Two-step complete | Optimal single locate | Optimal single complete | Single synthesis complete |
|---|---:|---:|---:|---:|---:|---:|
| Cycle | 3.000 | 5.000 | 5.000 | 4.000 | 4.125 | 4.125 |
| Wheel | 6.188 | **8.500** | 8.859 | 9.000 | 9.125 | 9.125 |
| Grid | 4.828 | 7.219 | 7.203 | 6.125 | 6.250 | 6.250 |
| Dense | 4.531 | 10.938 | 10.891 | 6.344 | 9.359 | 10.281 |
| Sparse | 4.078 | 7.094 | 7.313 | 5.703 | 6.375 | 6.578 |
| Simplex | 6.813 | 14.813 | 14.281 | 12.000 | 12.250 | 12.500 |
| Equal family | 4.906 | 8.927 | 8.924 | 7.195 | 7.914 | 8.143 |

**A strict positive example.** On the shuffled wheel, the paired policy beats the exact minimum average number of individual calls for a complete proof. So some combined readings excluded from the final proof can be worth buying even after charging for verification. This is an access-model advantage. On the wheel the conventional planner also beats the raw-only minimum. On every other family the paired synthesis loses to the raw optimum for proof completion. At per-position cost any paired strategy can instead be simulated by reading the positions, so there can be no such advantage against an optimal individual observer.

**Why the raw reference is exact.** For a known coordinate set D, sites are equivalent precisely when all row combinations supported inside D agree on them. Necessity follows from reading those combinations. Sufficiency follows by eliminating the unread columns, since all compatibility obstructions are linear combinations cancelling those columns. Each live site has the same number of completions. A new raw coordinate either gives a common or independent answer, or partitions the live class V deterministically. The resulting classes depend on D and V, independent of the nuisance answers. Any independent answer could at most randomise a choice, which cannot improve the minimum average. The Bellman cost summed over sites is |V| plus the sum of optimal child costs, minimised over every unread coordinate. When V is a singleton, the terminal cost is zero for localisation and the number of unread row entries for proof. Induction on remaining coordinates proves the recurrence. The implementation reconstructs both paths using separate direct row tests. This solves only the one-bit action space. Computing the joint optimum with both actions remains open here.

### 5 · Reusing a question across several obligations

This follow-up was motivated by the simplex result. In the first shuffled example the paired greedy planner spends seven calls to locate the failure. Planning two distinguishing parities together needs six. Label the locations 0 through 3. For each coordinate, record which of the two binary digits of the location need that coordinate in their parity sum. Pair coordinates with identical nonzero signatures.

| Pair of readings, with positions numbered from 1 | Where their XOR is used |
|---|---|
| x1 ⊕ x2 and x3 ⊕ x8 | High digit |
| x4 ⊕ x5 and x13 ⊕ x15 | Both digits |
| x9 ⊕ x11 and x12 ⊕ x14 | Low digit |

Each of the first three readings can remove half the assignments and leave the probability of every failure site unchanged. Reading four completes the first digit. The middle pair of readings is reused to complete the second digit at reading six. All eight original entries of the failed row are still due. The lab filters all consistent assignments after each actual answer.

**Proposition C, exact simplex localisation.** Let m be a power of two, at least two, and let H contain each nonzero m-bit column once. For capacity r equal to one or two, the optimal worst-case and uniform mean number of calls to locate the failed row both equal

\[
\frac{2^m(1-1/m)}{r}.
\]

**Lower bound.** Along any path, k informative splits recover k independent row combinations. A dependent combination would already have a fixed value on the live set. The union of supports of k independent combinations has size \(2^m-2^{m-k}\), because the common annihilator has dimension m−k and the omitted zero column would never count. The queried positions must cover that union. Thus any such path costs at least \(2^m(1-2^{-k})/r\).

To average this bound, pre-sample a tape of independent fair bits to answer every blind reading in sequence. Common definite answers are forced. For each fixed tape the separating nodes give a binary tree with one leaf per location, since all blind answers have the same conditional law at every live location. For any finite correct strategy, suppress the nonseparating nodes. The leaf depths \(k_i\) obey \(\sum_i 2^{-k_i}\le1\). Average the support bound over locations and then over the tape. This proves the mean lower bound and hence a worst-case lower bound.

**Construction.** Use the d binary digits of the locations, where \(d=\log_2 m\). These are independent combinations of H. Every nonzero signature occurs \(2^{m-d}\) times, divisible by r. Group equal signatures in blocks of size r and XOR each block once. This achieves the bound for every location. With m equal to 4, 8 and 16, the optimal paired costs are 6, 112 and 30,720. The latter two are analytic counts with signature checks, without enumerating the enormous assignment spaces. No conclusion about optimal raw verification follows. ∎

**A general joint cost observation.** For any prescribed collection of parities, give each coordinate the column signature of its uses. Ignore zero signatures. Let N be the remaining count and Z the maximum number of disjoint nonempty subsets whose signatures XOR to zero within each subset. Under unrestricted binary input values, singletons and two-bit XORs, the exact minimum to compute all requested parities is N−Z. Connect coordinates by queried pairs and ground components with singleton queries. A component without a ground can be flipped as a whole while preserving all observations, so its signatures must XOR to zero. A connected component of size s costs at least s−1 calls if ungrounded and s if grounded. Zero-signature vertices cannot improve this bound. Conversely, a tree of pairs on each selected zero-sum set determines all coordinates up to a common flip, enough for every requested parity. Read all remaining coordinates individually. This argument even applies pathwise to adaptive exact recovery on unrestricted inputs. It gives a characterisation, with no efficiency guarantee for finding Z. The one-failure promise may admit cheaper ways of identifying a site.

The follow-up program only pairs equal signatures and reads leftovers individually. It does not optimise Z or row encodings. It achieves the optimum on simplex, where greedy synthesis averaged 6.813 to locate. Across all six families the full fixed list costs 7.167 before verification and 10.820 after. On cycle it spends 6.5 just on the list, compared with 3 for adaptive paired synthesis. It is a poor universal policy. These follow-ups reuse the original matrices and are exploratory.

### 6 · Wrong assumptions and uncertain replies

On the 19,256 all-even assignments paired synthesis always reached a row and failed its raw check. Among 889,608 assignments with multiple failures it produced a valid odd-row witness 752,000 times and failed the check 137,608 times. It never established uniqueness there. Misusing the promise gives unjustified certainty even when a local witness is genuine. The [stress table](stress.csv) records empty branches as well as failed checks and valid witnesses for every method.

For a separate one-corrupted-answer test, repeat each logical call twice, requesting a third on disagreement. With at most one false reply across the entire run, every decoded answer is correct. A path of length L costs 2L when honest and 2L+1 with a flip. For paired synthesis these means are 17.854 and 18.854. We tested each possible first or second copy flipped on one canonical assignment per matrix and site across the seven policies, 42,898 protected trials. All passed. This is a simple sufficient scheme. There is no claim of optimality or tolerance of repeated systematic errors.

Without protection the same paired policy on 2,954 single-flip trials rejected 2,775 by the final check. In the remaining 179 it accepted erroneous raw values. Merely checking oddness does not make the report trustworthy. See [fault counts](fault.csv).

### 7 · Costs and audit

The times below are one local CPython 3.12.16 run, summed across construction of 48 full compressed policies per method. They exclude data generation, file output and the separate exhaustive audit. Every policy includes common catalogue-building instrumentation, even scan, so these are implementation costs. A direct scan could be cheaper. Compressed policies branch only on site distinctions and retain algebraic corrections for nuisance replies.

| Method | Decisions planned | Projected rows generated | First candidates scored | Second entries examined | Build ms |
|---|---:|---:|---:|---:|---:|
| Scan | 686 | 148,736 | — | — | 27.63 |
| Full balance | 587 | 123,392 | 26,455 | — | 31.08 |
| Site balance | 513 | 106,368 | 26,986 | — | 25.02 |
| Rejection | 533 | 111,008 | 26,962 | — | 26.18 |
| Two-step | 483 | 6,309,136 | 29,368 | 3,046,108 | 963.78 |
| Single synthesis | 304 | 128,000 | 72,064 | — | 118.51 |
| Paired synthesis | 304 | 102,864 | 72,064 | — | 88.79 |

Projected rows count all catalogue entries including zero and repeated residuals. Each method also computes one unprojected span per matrix, 10,368 entries in all. Synthesis counts the full coefficient scan including rejected candidates. Two-step counts second lookup entries before filtering by legal weight. Planning uses exact integers and rational comparisons. Matrix rows and query supports here need at most 16 bits, coefficient masks at most eight. Input generation, including rejected draws, took 2.8 ms. Sparse generation needed 21 draws for eight matrices.

The separate raw dynamic program visited 2,185,100 states and considered 9,769,350 actions in 5.39 seconds, including reconstruction. Its subset tables already scale as \(2^n\). The joint plan with simulation took 1.17 seconds. The execution, external and fault audit took 15.14 seconds. It reconstructs legal shared prefixes, independently checks algebraic corrections and uses actual simulated replies on every compatible assignment. An additional direct root check compared all 469,775 first/second mask combinations across matrices using sets of assignments, verifying the choices of full balance, site balance and two-step planning in 2.83 seconds. This second check covers roots only. The tiny three-bit census took 0.29 seconds. Timings vary by machine, action counts and full replay files are retained.

### 8 · Context and judgement

The underlying tools have substantial precedents. [Xiao and Massey on correlation immunity](https://www.isiweb.ee.ethz.ch/archive/massey_pub/pdf/BI431.pdf) give a spectral perspective on independence of low-order observations. The span search is a special case of linear reachability with diagonal indicator operators, related to [Tzeng's probabilistic automata equivalence algorithm](https://doi.org/10.1137/0221017) and [Kiefer's weighted automata notes](https://arxiv.org/abs/2009.01217). [Nowak on generalised binary search](https://arxiv.org/abs/0910.4397) motivates balancing hypotheses. [Parity decision trees](https://ohaithe.re/QueryZoo/measures/PDT.html) allow parity queries, with a separate support cap imposed here. The union-of-support argument is closely related to [generalised Hamming weights](https://link.springer.com/article/10.1007/s10623-025-01619-7). The project-specific synthesis, cost comparisons and internal proofs above carry no claim of priority or independent review.

**What changed.** V59 provided the useful split in an ordered example. V60 constructs a split from shuffled checks and, in a second model, discovers a first statistical clue from answer sets without the generating formula. It gives a precise reason to preserve some apparently useless operations. Their intersections may carry information that no constituent exposes. The search language, target distinctions and probabilities are still supplied. This remains a long way from automatic generation of mathematical representations from a natural-language problem.

**Prior results stand.** V59's adaptive advantage was mixed. Fixed pairs won on subspaces, prior balance won on sets, changing weights reversed a sets gain, and simpler rejection planning matched three short-proof trees. External cases reached false singletons. The arithmetic empty-catalogue regression, V58 counting losses, V57 omissions, V56 random-pool tie, V55 size and timing losses, V54 saturation and V53 calibration failures remain in the continuation. There is no new Qwen, token intervention, human or olympiad result.

**Next experiment.** Give the search a limited set of observations from which to estimate useful intersections. Preselect fresh nonlinear tasks with redundant columns and rare distractions. Compare the earliest clue against expected information, expected reduction in remaining proof cost, direct enumeration and conventional tree search at the same time and label budgets. Freeze selection before independent evaluation, charge model estimation and report false discoveries, calibration and complete verified proof costs. The proposal fails if a simpler method equals it once those costs are paid. This would test whether the full-distribution assumption can be weakened before considering a Qwen integration.
