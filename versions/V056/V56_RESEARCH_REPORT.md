# The Shape of a Problem · V56
## Inventing an example that resolves uncertainty

12 December 2026 · Internal mathematical study and reproducible finite experiment

**Main result.** The same 899 possible rules require exactly **44, 13 or 10** yes/no questions in the worst case, depending on whether the engine may put four, five or six arrows in each example. Six already attains the best possible binary decision tree, even if larger examples were free. The numbers concern the size of a question. The space of answers stays fixed throughout.

The most useful idea for the invention programme is to work backwards from a distinction we need to make. Specify which rival explanations should disagree. Try to build a mathematical object that forces the disagreement. Then check whether each possible reply leaves a solvable problem within the remaining budget. Here all three steps can be made exact.

The sharp limits were found in an **exploratory extension**. The frozen comparison gave a sobering result. Simply adding a random pool of examples to a conventional balanced search did as well on average as our two-piece construction, within one question in total over 899 targets. The evidence favours studying which questions are possible. It does not establish a general advantage for our particular construction heuristic.

## 1 · What the engine knows

V55 fitted rules to supplied positive and negative cases. V56 gives the engine an additional ability. It can submit its own finite example and receive one noiseless answer from a hidden rule. There is no source of such answers assumed for arbitrary open problems.

An example consists of a root 0 and two directed relations A and B on finitely many points. Each labelled arrow is one fact. A rule consists of one to four different arrows between variables, all forward reachable from the root. For instance, `0A1 1B0` asks whether some point reached by an A step has a B step back to 0. A rule accepts an example if some assignment of variables preserves 0 and every required arrow. Variables may coincide. There are no inequalities, negations or requirements on absent arrows. This is a rooted homomorphism test.

The engine is given the language and generates its entire bounded catalogue. For every proposed example it can compute the predictions of all survivors. It receives no target ID, target-specific recipe or labelled holdout during policy design. We build both branches of every decision, then simulate each possible target. The true rule is guaranteed to have a representative in the catalogue in the primary study. This assumption is substantial. The engine can invent an informative example here. It has yet to learn an adequate language of rules from scratch.

### What counts as the same rule

Regard a pattern P as an example D(P) on its variables. It satisfies itself. Two patterns agree everywhere exactly when each maps into the other's example. Necessity follows by testing those two examples. Sufficiency follows by composing maps into any new example. The same argument shows that equivalent examples have identical answer columns for all positive patterns.

Starting at 0, grow a new arrow from a reached vertex to an old or fresh vertex. Every reachable pattern has such an ordering by taking a spanning out-tree first. Minimise over all renamings fixing 0. This yields 1,392 syntaxes through four arrows, reduced by mutual maps to 899 distinct meanings. The prior is uniform over meanings. The most repeated meaning has 19 syntaxes. Counting syntaxes equally would change the experiment. Since 0A1 and 0A1 0A2 can reuse one witness, they are indistinguishable. Conversely, 0A1 and 0B1 agree on all pairs of total maps but are separated by one A arrow in the unrestricted domain. The choice of legal examples matters even before costs enter.

## 2 · How to construct a requested distinction

Suppose S is the current set of rules and Y is the subset we would like to answer yes. Make a fresh copy of D(P) for each P in Y. Identify their roots, keep other vertices separate and remove duplicate facts. Call the resulting example G(Y). For the empty subset use an isolated root. Let C(Y) be the members of S that accept G(Y).

**Realizability criterion.** Some finite example has exactly the requested yes set if and only if C(Y) = Y.

Every P in Y embeds into G(Y). If another example E makes all of Y true, the witnessing maps agree at the root and combine into a map G(Y) → E. Consequently every pattern accepting G(Y) must also accept E. Any extra yes is forced. Conversely if there are no extras, G(Y) itself works. This proves the criterion. The same reasoning gives extensivity, monotonicity and idempotence of C. It works for positive relational patterns of any finite signature with common distinguished constants and otherwise freely renameable variables. Extra restrictions on domains or example size can invalidate the sufficiency argument. G(Y) need not be smallest.

**Why the answer is not a simple union of prediction lists.** Take an A loop alone and a B loop alone at the root. Neither satisfies the rule requiring both loops. Gluing them at the root does. This is one way a composition creates an interaction. To compute it, assign each rule arrow to one of the two pieces. Variables touching both pieces must map to 0. Pin them there, test the two residual rules separately and accept if at least one assignment of arrows works. Every map gives such an assignment, and the residual witnesses join along the pinned variables. There are at most 16 assignments for four arrows. The implementation compiles these tests and checks selected questions by separate backtracking.

### Recursive obligations

For survivors S and legal question q, write S₁ and S₀ for its two answers. Excluding uninformative questions, exact worst depth obeys

    D(S) = 1 + min_q max(D(S₁), D(S₀)).

For uniform targets, minimum total leaf depth obeys

    L(S) = |S| + min_q (L(S₁) + L(S₀)).

Both vanish on singletons and are infinite for an unresolved set with no split. These objectives can choose different questions. With other priors one replaces the immediate |S| by the surviving probability mass in the weighted total. A label is one bit at most. Under the uniform prior the probability of yes is |S₁|/|S|. Greedy balance maximises one-step answer entropy. Future possibilities still depend on *which* alternatives survive.

**An equivalent path test.** Pick any reference rule r. Follow the answers that r would give. At question j let Bⱼ be the previously surviving rivals that first depart from r there. A depth-t policy exists exactly when such a sequence of at most t questions covers all rivals and each nonempty Bⱼ admits its own policy of depth at most t−j. Necessity is read from the tree. For sufficiency attach each of those policies to the relevant off-path branch. In particular |Bⱼ| ≤ 2^(t−j). Covering the rivals is a useful lower bound. Having a cover alone can leave an impossible final branch. The five-arrow search used this distinction.

## 3 · Exact limits for the 899 rules

| Maximum arrows in a question | Proven minimum worst labels | Mean labels of exhibited tree | Mean total arrows | Maximum total arrows |
|---|---:|---:|---:|---:|
| 4 | 44 | 11.1146 | 41.26 | 176 |
| 5 | 13 | 9.9956 | 41.11 | 64 |
| 6 or more | 10 | 9.8610 | 41.13 | 52 |

The first two rows establish worst-case optima only. The last row also minimises mean labels under equal class weights. No claim of minimum arrow cost. These are deterministic adaptive strategies with guaranteed correct identification.

### Why four costs 44

Rule 4 requires both loops at 0. If present, every rule can collapse onto 0, so the answer column is universal. If absent, rule 4 says no. Thus every informative question along this target's path must eliminate alternatives by a yes they would have given.

Delete unreachable facts from any proposed example. For a nonempty example of at most four arrows the remainder is itself an allowed rule up to renaming. Hence the canonical columns exhaust all possibilities apart from the empty column. Among proper canonical yes sets there are 44 maximal ones by inclusion. For each such D(P), take P as a rival. If another proper column contains P, composition puts the entire column of D(P) in it. Maximality forces equality. Each informative question can therefore eliminate at most one of those 44 rivals. The canonical balanced tree attains 44 on its longest path.

### Why five costs 13

The same 44 rivals still have to go. Enumeration gives 12,974 nonempty reachable structures through five arrows up to renaming and 7,407 distinct answer columns. Remove universal columns, project each remaining column onto those 44 rivals and keep inclusion-maximal projections. There are 34. If R is the uncovered set, pick any i in R. The minimum number of further sets is

    F(empty) = 0
    F(R) = 1 + min over projected sets A containing i of F(R minus A).

Every cover contains such an A, whose order in a cover is immaterial. Both implementations return 13. The first uses a constrained pivot and 50,385 memoised states. The second uses the lowest remaining bit with dominance checked after projection and 39,969 states. The second census also grows all vertex discovery orders and independently computes the columns via a trie of variable bindings. Full lower-bound data are in five.json and bound.json.

A first construction reached worst depth 14. We then selected up to 11 projected sets to leave at most three distinguished rivals, tested the full residual space and recursively solved every side within its remaining allowance. The successful strategy in optimal_five.json reaches 13. Its successive numbers of survivors following rule 4 are

    899 → 315 → 170 → 95 → 66 → 49 → 35 → 26 → 18 → 13 → 8 → 4 → 2 → 1.

The search was heuristic. The explicit tree plus the exhaustive lower bound certify the result.

### Why six suffices

Nine bits allow only 512 leaves. A binary tree for 899 equally likely targets needs total depth at least 8,865. To see this, an optimal full tree has depths differing by at most one. Otherwise replace a deepest sibling pair by its parent and split a shallowest leaf, decreasing total depth. At depths 9 and 10 the counts must be 125 and 774, respectively.

Add 426 six-arrow draws to the 7,407 columns. These are the six-arrow members of 5,000 seeded draws with sizes 1–12. Search balanced subtrees by backtracking, retaining splits that permit optimal leaf depths. At k survivors with h = ceiling(log₂ k) and k > 2, each child must have between 2^(h−2) and 2^(h−1) leaves to support depths h−1 and h at the parent. For two survivors split one each. Deduplicate equal partitions and prefer balance, then low cost. Search found a tree in 1,407 internal search states. Only 15 of its 898 questions use six arrows. The 125 and 774 counts are achieved exactly. No exhaustive list of six-arrow examples is needed for an upper bound.

The hard target gives a concrete comparison. The six-arrow tree leaves 450, 212, 108, 54, 31, 15, 8, 4, 2 and 1 possibilities after successive no answers. Its path uses 52 arrows in total. The gain is in grouping exclusions that previously had to be made separately.

## 4 · Frozen experiment and conventional controls

PLAN.md specified the study. The nested three-arrow development run contained 171 syntaxes and 123 meanings. PANELS.md was added before the main comparison. FREEZE.sha256 records the plan, code and development output. The hashes are internal integrity records without third-party timestamps. EXTENSION.md separates the subsequent boundary investigation. The larger greedy controls, transfer and omitted-rule stress test below are retrospective.

| Strategy | Mean labels | Worst labels | Mean arrows | Maximum arrows | Mean survivors after 8 | Prediction error after 8 |
|---|---:|---:|---:|---:|---:|---:|
| Random informative canonical, 16 runs | 36.7451 | 110.875 | 143.34 | 437.875 | 553.68 | 11.97% |
| Smallest informative | 28.3382 | 81 | 79.86 | 276 | 568.14 | 11.62% |
| Branch product per arrow | 11.7286 | 44 | 39.68 | 176 | 16.93 | 6.96% |
| Balanced canonical | 11.1146 | 44 | 41.26 | 176 | 13.71 | 5.05% |
| Balanced plus random pool | 9.8877 | 13 | 46.69 | 64 | 3.65 | 5.28% |
| Balanced plus glued pairs | 9.8888 | 14 | 48.44 | 100 | 3.72 | 5.93% |
| Combined | 9.8676 | 11 | 48.09 | 69 | 3.60 | 5.64% |

Random row entries average the corresponding statistics over seeds, including the individual maxima. The finite catalogue is fully enumerated. The random comparison pool uses one seed with an extra 899 draws, 626 distinct numbered examples and 370 answer signatures. Both pool and glued examples can have up to eight arrows. For gluing, the anchor is the first canonical example with the largest yes count at most half. When current balance is imperfect, try every single canonical partner. If balance is already perfect we skip gluing, even if a cheaper tie might exist. Combined adds both options. At three arrows the means for canonical, pool, glued and combined were 9.1301, 7.0000, 7.0976 and 6.9837. The two catalogues overlap.

Over all 899 targets the glued strategy used 8,890 labels versus 8,889 for the random pool and 8,871 combined. Combining helped 105 targets, hurt 92 and tied 702 relative to the pool. The per-arrow method spent fewer mean arrows than any of these. A claim of general superiority for hand-constructed joins would be unjustified.

**Same example library, different planning.** Greedy balanced search over all 7,407 columns achieves mean 9.9177 and worst 15. The 13-depth strategy trades away some average performance. Adding the same 426 draws as the exact six-arrow construction gives greedy mean 9.8765 and worst 11. Planning reduces that total by 14 labels across 899 targets. Much of the gain comes from having useful examples available in the first place.

**Small panels.** On 48 possibly overlapping nine-rule panels we enumerated all 511 nonempty proposed yes subsets each and the empty case. Dynamic programming optimised total and worst depth separately. Using only the panel's own canonical examples cost 4.0556 labels on average at the optimum for mean, with optimal worst depths ranging from four to eight. The full 899 canonical pool, the augmented pool and all unrestricted realizable examples each attained the binary limits of 29/9 mean and four worst on every panel. Greedy over all realizable splits attained them too. A rule already excluded as an explanation can still supply an excellent experiment. This test gives no evidence that unrestricted synthesis adds value over the full canonical catalogue on these panels.

## 5 · How certainty fails

**Prediction and identification separate.** After the trees had been built we drew 32 examples per family with eight reachable points and more than eight arrows. Directed relations, total maps, permutations and affine maps on three binary coordinates required 51, 137, 39 and 109 draws respectively. Rejection conditions on reachability and uniqueness affect these distributions. The families are distinct generators and can overlap in mathematical properties. Each label budget was evaluated by majority vote with ties negative, across 899 × 128 target-example pairs. The error is the number of minority votes summed over survivor groups divided by 115,072. Disagreement counts all pairs in groups where both answers occur. The CSV files include all 4, 8 and 12 question results.

At eight labels, balanced canonical left nearly four times as many possibilities as the combined strategy, yet had lower prediction error. At twelve labels the pool had zero errors on all holdouts, while two targets remained unresolved. IDs 62 and 557 require respectively `0A1 1A0 1A1` and `0A1 1A2 2A0 2A2`. On the latter's own example the second succeeds and the first fails. A perfect score on these fresh structures misses a real distinction.

**The catalogue can be wrong.** As an exploratory test, give the six-arrow tree each of the 32 length-five A/B path rules. All terminate in an incorrect singleton, distributed over 24 leaves. Each path has an irreplaceable fifth step on its simple chain. The tree has no rejection branch, so this failure is built into the problem definition. A checkable separating example for every case is in misspecification.json. AAAAA follows answers 1111111100 to rule 580, the four-step A chain. Supply just four A steps and the predicted answer is yes while the truth is no. These tests deliberately violate the promise. They measure a failure mode and give no estimate of its prevalence.

More generally, a full identification tree whose nonempty leaves all name single rules cannot detect an omitted deterministic rule by its final survivor count. Every possible reply follows an existing branch until termination. To test the language itself one needs further information, for example an extra example on which every survivor agrees but a plausible extension disagrees. Such a question scores zero for discrimination inside the current catalogue. This is the most important next distinction for an invention engine.

## 6 · Two checks on generality

### Same number of possibilities, logarithmic versus linear depth

Let m = 2^d for positive integer d. List the binary words of length d. For each i take Xᵢ to mean that a path spelling word i starts at the root. Every yes subset is possible. Make the tree of prefixes of just those words, with the empty prefix as root. Binary search therefore takes exactly d labels in the worst case.

Instead let Yᵢ require all m words except word i, using separate variables on the paths. An example satisfying two different Y rules necessarily satisfies all of them. Any informative yes set is a singleton, and each singleton is realized by the corresponding prefix tree. Worst depth is exactly m−1. Mean depth for equal weights is (m−1)(m+2)/(2m), by summing depths 1 through m−2 and two copies of m−1. The same information count can conceal an exponential separation in d. Rule and example sizes grow in this family. It is a structural counterexample outside the fixed four-arrow limit. The 256 word subsets for d = 3 yield 256 and 10 answer sets respectively.

### Transfer to bounded group testing

There are m possible marked items, at most one marked, and the possibility of none. A test names at most b items and returns whether a marked item is inside. For positive b, t tests suffice in the worst case exactly when

    m ≤ sum over i = 0,...,t−1 of min(b, 2^i).

Follow the no-mark path. At step j at most b new items can depart. The yes branch has t−j tests left, so can identify at most 2^(t−j) items. Summing proves necessity. For sufficiency partition the items in order into groups within those capacities. Test each group until a yes, then use binary search inside that group. Its subsets all obey the size limit. All no means none. This recovers a classical bounded-search situation from the recursive obligation test. We claim no priority for this formula. Independent exhaustive decision recursion agrees on all 55 pairs with 1 ≤ b ≤ m ≤ 10.

With 898 items plus none, single-item tests require 898 questions. A bound of 128 gives 14 and a bound of 256 gives 11. A bound of 387 gives ten because 387 + 511 = 898. In the graph study, an arrow limit controls which groups can depart together, beyond any mere restriction on their size. This is why the actual example construction matters.

## 7 · Accounting and scope

Python 3.12.16, standard library, single process per script. Timings are observed elapsed seconds on the shared execution host, rounded and hardware dependent. They are costs of building whole reusable policies with 898 decision nodes, not per-target training times. At deployment there is one stored node lookup and one external truth response per step. No real oracle response time was measured.

| Stage | Work or limit | Seconds |
|---|---|---:|
| Development batch | 123 meanings, 22 policies | 0.157 |
| Main class generation | 1,392 canonical structures and their answer masks | 0.437 |
| Extra pool generation and scoring | 899 draws | 0.005 + 0.192 |
| Glue compilation | All residual splits | 0.104 |
| Canonical / pool trees | 807,302 / 1,614,604 ordinary scores | 0.080 / 0.168 |
| Glue / combined trees | 106,981 / 33,263 extra pair scores on top of the corresponding ordinary scores | 0.350 / 0.306 |
| Main run total | Includes above main phases, 16 random trees, holdouts, metrics and main JSON | 3.491 |
| Panel study | 48 panels, 24,528 nonempty proposals | 30.43 |
| Five-arrow structure enumeration and scoring | 12,974 representatives | 0.487 + 2.197 |
| Lower-bound search | Five-arrow and random-pool covers | 0.375 |
| Uniform-depth search | Four libraries including two failures | 4.67 |
| First five-arrow upper tree and feasibility check | Worst 14 | 1.15 |
| Final five-arrow construction | Worst 13 | 0.83 |
| Larger greedy control trees | Excluding 0.185 preparation | 0.95 / 1.01 |
| Independent audit | Two primary batches, second census and cover, six extension trees | 11.48 |
| Group-testing DP | 16,373 cached states | 0.35 |

The primary tree timers exclude shared preparation. The glue-only and combined strategies selected 114 and 25 constructed nodes, respectively. The full pool and five-arrow attempts at the optimal binary depth profile both reached the 2,500-state search limit, with the terminating check counted as state 2,501. Hitting this cap proves nothing about feasibility. The five-arrow impossibility at depth ten follows separately from the cover. The later eight-arrow run also attained optimal depth but used more total arrows than the exhibited six-arrow tree. The logs retain these attempts. The table covers the reproducible main computations. Exploratory scratch calculations, document preparation, the demo and packaging are outside those timers. No complete project-wide compute or peak-memory figure is claimed.

Class masks use up to 899 bits, syntax masks up to 1,392. Each example on n vertices uses assignment masks with n^4 bits for four free variables. The evaluator is deliberately specialised to these rules. Semantic enumeration, variable renaming by permutations, proposed subset enumeration and decision search all face scaling limits. The per-arrow heuristic uses floating division for ordering. Bounds, certificates and counts use integers. The five-arrow lower bound is computer-assisted. The structural reasoning and census can be checked separately.

## 8 · Interpretation and next experiment

The action sequence here is copy, rename, identify roots, project, test consequences, then recurse on the possible answers. The mathematical content is the ability to say when assembling these objects *forces* an unintended consequence. A useful probabilistic ranking can prioritise legal distinctions. A ranking alone cannot supply an impossible distinction or recognise a missing language.

For V57, separate two goals. First ask which rule survives inside the current language. Then ask what experiment could refute the language itself. Test whether constructing such a challenge exposes an omitted operation, and whether a small language extension selected from the resulting counterexample repairs predictions on fresh structures. Precommit the candidate operations without handing the engine the right one. Compare to simply widening the grammar from the start, random testing and conventional query selection at equal cost. Include cases where no allowed challenge can expose the omission. Keep simulation labels separate from mathematical proof, Qwen inference and the user's independent human study.

V55's shortest-rule and runtime losses, V54 saturation and V53 calibration difficulties remain in force. This study supplies no new model result, human data, olympiad score, broad mathematical discovery claim or general complexity result.

### Prior methods and attribution

- [Robert Nowak, Generalized Binary Search](https://nowak.ece.wisc.edu/gbs.pdf) for the conventional balanced comparison.
- [Balder ten Cate and Víctor Dalmau, Conjunctive Queries: Unique Characterizations and Exact Learnability](https://arxiv.org/abs/2008.06824) for the established query-learning setting. Our finite catalogue is a much more restricted task.
- [Werner Nutt, Conjunctive Queries](https://www.inf.unibz.it/~nutt/Teaching/ODBS1314/ODBSSlides/3-conjQueries.pdf) for the database and homomorphism background.
- [Identifying defective sets using queries of small size, section 4.2](https://real.mtak.hu/70991/1/d_separable_final_v5_u.pdf) for related classical bounded adaptive search and attribution to Katona.

The closure argument, path decomposition and transfer are internal derivations using established ideas. The specific 899-rule census, witnesses and comparisons are results of this checkpoint. No independent peer review or novelty priority is asserted.
