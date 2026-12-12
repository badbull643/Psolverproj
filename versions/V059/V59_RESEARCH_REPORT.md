# The Shape of a Problem · V59
## Which question should come first?

12 December 2026 · Controlled finite experiments, mathematical arguments and a manual olympiad transfer

**Answer.** Planning a pair of questions improved early detection of a missing operation on three of four tested domains. The largest gain came on a new grid of dependent features. Detection rose from 65.83% to 90.11% by eight questions. On binary arithmetic the result was unchanged. On subspaces, choosing both questions together in advance actually did better than letting the second depend on the first reply under our short-horizon scoring rule.

**The distinction that matters for the invention programme.** An observation can be useful solely because it tells us where to construct the next example. The final proof can omit that observation entirely. We give a family with 256 possible locations for a violation. Ten adaptive questions suffice and are necessary, while 512 questions must be specified if the entire list is fixed. Just two readings appear in the proof.

**An important negative.** A simpler method that planned to eliminate the old rule family without checking proof length produced exactly the same decision trees as the proof-aware method on sets, arithmetic and the grid. It came within 0.87 percentage points on subspaces. The evidence favours planning for a relevant diagnostic goal. It gives little support for paying separately for proof-length checks in these settings.

[Try the question lab](V59_Question_Lab.html) · [Frozen comparison](PLAN.md) · [Manual proofs](TRANSFER_ATTEMPTS.md) · [Official comparison](TRANSFER_REVIEW.md) · [Reproduction](README.md)

## 1 · The setup

V57 found witnesses that a list of required and forbidden features could not explain. V58 generated such witnesses from the supplied primitive operations. Its strategy of counting compatible prohibitions performed poorly. Here we ask what happens if the engine works out which examples could finish the job on *each* possible reply.

A hidden deterministic Boolean rule answers membership questions on a finite input domain. A base rule is built from a restricted collection of operations. We call a target omitted if it is outside that base family but present in the enlarged candidate catalogue. We separately test targets outside even the enlarged catalogue. The solver receives primitive tables, possible repairs, the catalogue and a reliable oracle in simulation. It does not receive the correct target, answer branch or an operation hint for an individual problem.

### Four complete finite populations

| Domain | Inputs | Base | First addition only | Second addition only | Both | Total |
|---|---:|---:|---:|---:|---:|---:|
| Sets of six letters | 64 | 64 | 192 | 1,351 | 22,746 | 24,353 |
| Subspaces of binary dimension four | 67 | 67 | 240 | 1,765 | 33,265 | 35,337 |
| Four-bit arithmetic | 16 | 16 | 16 | 1,008 | 1,008 | 2,048 |
| Downward-closed sets on a 3 × 5 grid | 56 | 56 | 420 | 420 | 48,607 | 49,503 |

The first three populations are reused from V58. The fourth was chosen in advance and run with the same solver. A grid input is a set of positions such that including a position also includes all positions weakly above and to its left. The three row lengths form a nonincreasing sequence from five down to zero. This gives 56 legal shapes. An independent check examined all 32,768 masks. This is a fresh structured domain within the inclusion framework, not an independently curated real-world test.

On sets, subspaces and the grid the base asks whether the input contains every required feature. The first extension permits a forbidden feature per term. The second permits two alternative terms. A subspace is represented by its nonzero vectors. Requirements may be closed under the domain's dependencies without changing their meaning. On arithmetic the base is homogeneous linear over two elements. The first option adds a constant and the second permits the six pairwise products of original bits as extra columns. All populations are quotiented by complete truth tables, with a simplest expression stored for each.

### What success means

On a chosen set of up to three inputs, restrict each primitive column to those inputs and close under the supplied gates. Every pattern in this closure has a construction from the primitives. Every legal expression yields a pattern in the closure by induction over its operations. A missing answer pattern therefore proves the base cannot fit, even with arbitrary expression length. We recomputed and minimised these prohibitions, using the unchanged V58 miner. There are 20,584 on sets, 53,911 on subspaces, 141 on arithmetic through width three and 3,591 on the grid. The arithmetic affine family also has 1,120 minimal width-four prohibitions.

The primary outcome is a contradiction on **at most three recorded input-answer pairs by question eight**. Each of the three omitted operation groups gets one third of the score. Rules within a group have equal weight. The search prior has group masses 4:2:2:1 in table order and equal weight within each group. It was fixed without fitting. These weights differ from the scoring distribution, so a globally best score under one need not be best under the other.

We also measure rejection by any number of observations, identification of the exact operation group, number of surviving rules, complete recovery, point cost, premature use of an extra operation and prediction error on unasked inputs. Once eight questions have been asked, every strategy changes to the same uniform generalised binary search. A singleton ends the run earlier. Observation cost counts every query, including those whose answer the expanded catalogue regards as certain.

## 2 · Matching planners by what they can see

Every one-step policy evaluates all unused inputs. Every two-step policy examines all unused input pairs. It works in blocks of two questions and replans after the block. An **adaptive pair** can have different second questions on the two replies. A **fixed pair** uses the same second question on both replies. The next block in either policy still depends on the answers received.

For a particular record let A be its candidate set and w(A) its unnormalised prior weight. Consider terminal leaves after one or two questions. For the first two objectives minimise the total weight of leaves still unsuccessful. For probability balance minimise the sum of squared leaf weights. This equals the expected surviving mass up to a fixed factor. Uniform balance uses leaf cardinalities as weights. For the edge-cutting strategy let e(A) count unordered pairs of candidates in different operation groups. Minimise the sum of |A| e(A) over leaves, proportional to expected remaining cross-group weight under a uniform table prior. This extends the noiseless EC² objective to the same two-question budget.

| Objective | What the planner tries to achieve |
|---|---|
| Short proof | A base contradiction involving at most three recorded answers |
| Any rejection | No base rule survives the entire record |
| Prior balance | Low expected remaining prior mass |
| Uniform balance | Few remaining truth tables on average |
| Edge cutting | Eliminate pairs of explanations needing different repairs |

Primary ties use balance under that method's weights. For a first input, further ties use immediate objective and immediate balance and finally the smallest input index. Secondary questions use the smallest input index after objective and balance. This matters. V58's weighted rule used counts of laws as tie breaks and switched objective at the first short contradiction. Comparing V59's paired policy directly to V58's scores would confound those changes with planning. The clean horizon comparison here is between V59's own one-step and two-step variants.

All methods build the tree offline without a target label. At most 85 states at depths 0, 2, 4 and 6 can be reached for a pair strategy. With at most 67 inputs this caps the enumeration at 187,935 unordered input-pair tables in any one tree. We used the same cap and candidate access for the five objectives. Wall times are measured separately, since evaluating proof flags costs more than merely partitioning candidates.

### Avoiding cubic search over question triples

For each unordered pair of inputs, compute the four cells of the joint answer table by survivor group. For a proposed first question x and reply a, the best continuation minimises the sum of the two child scores conditional on a. Those choices can be made separately. One joint table supplies both possible orders of the two inputs. In this model all optimal two-question choices can therefore be obtained in quadratic many pair tables per state, even though a fully specified plan names a first action and two possibly different follow-ups. Group bit masks, intersections and population counts implement the tables. Time per table still depends on the size of the represented candidate set.

For short proofs, discard a forbidden pattern if an already observed answer disagrees with it. A pattern with one unasked input becomes a one-input test. A pattern missing two becomes a cell in a pair table. If more than two inputs are missing it cannot finish in this block. An already witnessed violation remains a success. This is the direct implementation of the necessary-information test.

## 3 · Results of the frozen comparison

### Short contradiction by question eight

| Strategy | Sets | Subspaces | Arithmetic | New grid |
|---|---:|---:|---:|---:|
| Short proof, one step | 75.38% | 66.22% | 96.30% | 65.83% |
| **Short proof, adaptive pair** | **79.35%** | **81.32%** | **96.30%** | **90.11%** |
| Short proof, fixed pair | 78.93% | 84.94% | 96.30% | 89.51% |
| Any rejection, one step | 75.38% | 65.76% | 96.30% | 65.83% |
| Any rejection, adaptive pair | 79.35% | 80.46% | 96.30% | 90.11% |
| Prior balance, one step | 77.12% | 70.14% | 96.30% | 87.76% |
| Prior balance, adaptive pair | 76.15% | 71.87% | 96.30% | 88.51% |
| Prior balance, fixed pair | 80.01% | 69.73% | 96.30% | 87.74% |
| Uniform balance, one step | 65.72% | 59.96% | 96.30% | 66.95% |
| Uniform balance, adaptive pair | 62.15% | 60.35% | 96.30% | 62.37% |
| Edge cutting, one step | 76.92% | 73.14% | 96.30% | 67.43% |
| Edge cutting, adaptive pair | 78.15% | 73.19% | 96.30% | 71.09% |

**Planning effect.** With the short-proof score held fixed, adaptive pairs improved on the one-step strategy by 3.97, 15.10, 0 and 24.28 percentage points in table order. The fixed-pair control accounts for most of the gain in sets and the grid. On subspaces it led by 3.62 points over adaptive pairs. The class-weighted endpoint is a predeclared census score, with no sampling confidence claim.

**Conventional comparison.** Among conventional strategies that did not explicitly optimise rejection, fixed prior balance led on sets. Adaptive short-proof planning exceeded the best such method on subspaces and the grid and tied it in arithmetic. The comparison most damaging to a claim of special advantage is any-rejection planning. On three domains it generated byte-equivalent decision node lists to short-proof planning at both horizons. On subspaces, the adaptive short-proof variant added 164 short witnesses and lost none versus adaptive any-rejection, out of 35,270 omitted rules. The simpler choice needed no precomputed law list to select its questions.

**Why this can happen.** For any rejection, a second question can rule out the base on a branch where the base remains possible only if every surviving base rule predicts the same answer. The probability of the opposite reply then measures the opportunity to falsify the base. If the data causing that unanimous prediction already fit into two observations, a third answer will supply a short proof as well. This gives a sufficient local explanation for agreement of the objectives. Their equality is not a theorem for arbitrary transcripts.

### The most important qualification about averages

The table above gives the same influence to each kind of omission. Weighting all individual omitted rules equally changes the picture. The following is a secondary analysis of the same stored trees.

| Domain | One step | Adaptive pair | Only the pair succeeds | Only one step succeeds |
|---|---:|---:|---:|---:|
| Sets | 82.41% | 82.08% | 568 | 648 |
| Subspaces | 75.72% | 86.56% | 4,289 | 466 |
| Arithmetic | 94.49% | 94.49% | 0 | 0 |
| Grid | 91.56% | 93.10% | 1,881 | 1,121 |

On sets the apparent gain reverses under equal individual weights. On the grid a large part of the primary change comes from the 420 rules needing alternatives alone. The one-step strategy exposed 22 and the adaptive pair exposed 324. For the much larger group of 48,607 targets needing both additions, the counts were 44,833 and 45,291. Both comparisons are useful. Neither distribution is an estimate of the natural frequency of mathematical ideas. The grid has two small groups and one enormous one.

### Detecting an omission still differs from solving

| Domain | Mean labels to identify omitted rule, one step → adaptive short pair | Best mean among all 12 policies | Exact operation group at eight, adaptive short pair | Mean survivors at eight, adaptive short pair |
|---|---:|---:|---:|---:|
| Sets | 16.26 → 15.99 | 14.95, fixed prior balance | 6.77% | 239.03 |
| Subspaces | 18.57 → 17.25 | 16.86, adaptive edge cutting | 2.18% | 339.75 |
| Arithmetic | 11.00 → 11.00 | 11.00, all policies | 59.26% | 8.00 |
| Grid | 20.05 → 18.02 | 17.90, one-step edge cutting | 5.94% | 293.86 |

The adaptive short-pair policy had no unique omitted target by eight labels in any domain. It nevertheless detected most omissions. On the grid its provisional prediction error on unasked points fell from 17.47% to 11.13% relative to the one-step strategy. Uniform two-step search reached 9.27% with worse short-proof detection. Predictions use the first surviving table in increasing order of minimum repair group and then catalogue order. The CSV includes extra operations selected in that provisional output. A rule is fully recovered when its truth table alone survives, not when its printed syntax is unique.

**Stress beyond the enlarged grammar.** All 12 methods produced false singletons on all 68 set, 73 subspace, 54 grid and 63,488 arithmetic outside tables tested. They never emptied their catalogue on this stress set. A strong early rejection score for the first language cannot establish the adequacy of the enlarged one. These are deliberately selected external functions. They supply no estimate of real-world failure rates. V58's two law policies had detected empty catalogues for 2,048 of the outside arithmetic functions. The change here is a regression on that diagnostic.

## 4 · Why adapting the second question can help

The following arguments and synthetic tests were developed after the locked comparison. They isolate general mechanisms and make no claim of priority.

### A sharp two-question bound

Fix a current record and first input x. For reply a and second input z let u(a,z) be the unconditional prior mass routed through a that reaches the desired certificate after z. Count successes already obtained by x too. Assume a nonnegative success measure. Adaptive value is

    A(x) = max_z u(0,z) + max_z u(1,z).

Using a fixed second question gives

    F(x) = max_z [u(0,z) + u(1,z)].

For this x, equality holds exactly when the sets of best second actions on the two replies intersect. A zero-mass reply places no constraint. Since F(x) is at least either individual maximum, F(x) ≤ A(x) ≤ 2 F(x). Maximising over x gives the same factor-two bound for one block. This is about attainable success mass, not a bound on expected search time or on many successive blocks.

**Sharp example.** A nondecreasing binary sequence is the base. Give equal probability to the two violations 101 and 010. Query the middle bit. If zero, read the first bit. If one, read the last bit. Both branches now contain an earlier one followed by a later zero. No fixed pair witnesses both violations. Success is 100% versus 50%. A common mathematical operation is being tested, but the two branches need different witnesses.

### Why the fixed pair can still win after eight questions

A locally optimal adaptive policy can always copy the fixed pair. It cannot be worse on the current block's own objective at a common state. Its chosen split may lead to harder states two questions later. Our planner optimises the next block only. The reported distribution also weights the omission groups differently from the decision prior. It is therefore invalid to conclude that information from the first answer has a negative inherent value.

The code compares the best adaptive and fixed objectives at each reached adaptive block state. Of 85 such states in each domain, only 6 on sets, 3 on subspaces, 0 on arithmetic and 11 on the grid showed a strict improvement in the immediate short-proof objective. These are unweighted node counts, including states where a contradiction already exists. More often distinct second questions changed only the secondary balance score. Counting how often a policy branches on the first answer overstates the benefit for the actual objective.

### A question that never appears in the proof

Consider m possible defective pairs in a row of 3m−1 bits, with one separator between consecutive pairs. Index positions from zero. Pair i occupies positions 3i and 3i+1. The proposed base grammar is every nondecreasing bit string. It includes the two constants.

The promised alternatives have one defective pair. All positions before pair i are zero, its two values are 1 then 0, and every later bit is one. The goal is to display a contradiction to the base using actual readings. Inferring its location from the promise alone does not meet this requirement.

The only inversion is the defective pair itself. If the record does not include both those readings, its observed bits can be extended to a nondecreasing sequence. Thus each possible defect needs two particular questions, and these pairs are disjoint.

**Fixed list.** All 2m pair positions are necessary and sufficient. For a uniform defect, any fixed list of h questions succeeds on at most min(m, floor(h/2)) / m of the targets, and this bound is attained by reading complete pairs.

**Adaptive search.** For m = 2^d, read the separator between the two halves. If its value is one, the defect is earlier. Otherwise it is later. Repeat on the surviving half. After d separators, read the two positions of the surviving pair. This achieves worst cost d+2. Conversely a binary tree of depth at most d+1 has at most 2^(d+1)−1 = 2m−1 internal nodes. Every one of the 2m necessary positions must occur at some node, so that depth cannot suffice. Hence d+2 is exact.

| Possible pairs | Adaptive worst case | Fully fixed list | Best fixed-list success using the adaptive budget |
|---:|---:|---:|---:|
| 4 | 4 | 8 | 50% |
| 16 | 6 | 32 | 18.75% |
| 256 | 10 | 512 | 1.95% |
| 1,024 | 12 | 2,048 | 0.59% |

A separator can never belong to an inversion on these alternatives. Its entire value is in choosing the next subproblem. This is an explicit mechanism by which a direct search for the final proof can underrate a useful intermediate idea. The separation is between a single fixed list and full adaptation. It is distinct from the fixed-pair control which replans every two answers. It concerns observation complexity with a specified access model, not a separation for unrestricted algorithms.

## 5 · Mixed olympiad transfer

The preselected set was the complete first day of the [2012 International Mathematical Olympiad](https://www.imo-official.org/assets/documents/problems/2012/2012_eng.pdf). The manual attempts were frozen before reading the [official solution booklet](https://www.imo-official.org/assets/documents/problems/2012/IMO2012SL.pdf), entries G1, A3 and C6. The starting questions are public and potentially familiar. All three arguments survived the internal comparison. There was no external adjudication, blind score or model evaluation.

- **Geometry.** Centring coordinates at the excircle contact point turned the desired midpoint into vector cancellation. The official argument uses an auxiliary circle and symmetry. The two-question planning idea played little role.
- **Inequality.** The product constraint suggests forcing the same exponent on each variable. Splitting the constant term into i−1 equal summands gives a telescoping AM–GM proof. This is closely related to the official method.
- **The liar's guessing game.** Tracking each possible secret's current run of inconsistent answers produces an adversarial planning problem. Repeatedly balancing every prefix of the sorted run lengths creates a candidate for which one more inconsistent answer removes it. At that point the adversary is forced to tell the truth for that candidate to avoid any elimination. The strategy puts an extra candidate on the opposite side, propagating a surplus one level at a time until two candidates are threatened simultaneously. The lower proof counts surviving answer strings by bounding forbidden continuations. The official upper strategy is simpler and the official lower bound has a stronger constant. The manual proofs and comparison are provided separately.

The game supplies a natural limitation on transferring the current engine. Under unreliable replies, answers can consume an adversary's remaining freedom while leaving every numerical candidate alive. The state must record the possibilities for future answers, not only the current list of candidates. A simulated noiseless policy cannot solve this problem simply by changing the question weights.

## 6 · Computation and checks

Python 3.12.16, standard library. Single-process elapsed seconds on the execution host. The search scores complete policies, with post-eight uniform finishing included. No external oracle, inference cost or human response latency is modelled. The common preparation columns below are separate from tree timings. Timings are observations on one machine.

| Stage | Sets | Subspaces | Arithmetic | Grid |
|---|---:|---:|---:|---:|
| Catalogue and primitive inputs | 0.022 | 0.022 | 0.043 | 0.027 |
| Base law generation | 0.278 | 0.518 | 0.006 | 0.283 |
| Shared masks, packed predictions and input read | 0.353 | 0.493 | 0.008 | 0.566 |
| Short proof, one step | 0.513 | 1.001 | 0.014 | 0.756 |
| Short proof, adaptive pair | 0.805 | 1.312 | 0.024 | 0.958 |
| Any rejection, adaptive pair | 0.741 | 0.987 | 0.022 | 0.916 |
| Prior balance, adaptive pair | 0.739 | 0.976 | 0.024 | 1.023 |
| Edge cutting, adaptive pair | 0.723 | 0.921 | 0.023 | 1.067 |

Arithmetic's affine diagnostic added 0.023 seconds. The short adaptive trees evaluated respectively 143,692, 158,899, 4,420 and 106,880 unordered input pairs. The highest candidate catalogue size was 49,503. Candidate masks are exact integers. Packed 32-bit counts cover each input, using at most 2,144 bits per packed sum with no carries. There was no prior fitting. Through full identification of omitted targets, short adaptive pairs used on average 63.13, 104.90, 16.00 and 154.55 displayed features or set bits in the four domains. This measure charges a complete vector set, rather than a compressed basis. The prefix search uses exact contingency tables and deterministic ties. Comparable branch budgets do not imply identical wall time. Any-rejection policy selection could omit the law list entirely, although our common evaluation pipeline computes it for scoring.

Scoring and external checks took 11.06 seconds. A separate verifier took 6.69 seconds. It replayed 111,241 targets under 12 policies, a total of 1,334,892 paths, checked final labels, sizes and cumulative point costs, and recomputed the primary contradiction endpoint by intersecting base-rule masks directly. An additional 4.14-second check used ordered enumeration of all follow-ups at the root and a six-answer history of each policy, verifying 96 planning decisions. This is a targeted check of the optimiser, distinct from the exhaustive replay of its output.

The theory script checked the adaptive construction through 1,024 locations, the fixed-list bound by enumeration for up to four locations, the two-question example, 291 rational geometry instances and all reply branches of the game strategy through k=10 using memoised states. This took 0.34 seconds. These finite checks are supplementary to the proofs. The question lab's JavaScript passed all 508 supported hidden locations under a minimal document stub. Browser rendering was not visually verified. The first temporary replay omitted a copy of PLAN.md needed by the freeze check. After correcting the replay wrapper, all 62 deterministic outputs matched byte for byte. No selection parameter or original observation was changed.

## 7 · Scope and next test

The comparison uses standard [generalised binary search](https://nowak.ece.wisc.edu/gbs.pdf) and [equivalence-class edge cutting](https://proceedings.neurips.cc/paper_files/paper/2010/file/1e6e0a04d20f50967c64dac2d639a577-Paper.pdf). The comparison of limited planning with batch selection is related to [Efficient Nonmyopic Active Search](https://proceedings.mlr.press/v70/jiang17d.html) and [Efficient Nonmyopic Batch Active Search](https://papers.nips.cc/paper_files/paper/2018/hash/a7aeed74714116f3b292a982238f83d2-Abstract.html). These works study related objectives. Their performance guarantees have not been transferred to our short-certificate task. The arguments in section 4 are internal derivations with no claim to novelty or peer review.

The solver still needs explicit primitives, candidate repairs, a finite oracle and a chosen objective. Earlier negatives remain visible, including V58's law-counting losses, V57's unsupported targets, V56's pool near tie, the V55 ranking trade-off, V54 saturation and V53 calibration failures. No live Qwen or human experiment was conducted.

**Recommended V60.** Test whether the engine can construct a useful intermediate question even when it cannot appear in the eventual proof. Distinguish questions that establish a fact from questions that identify where to look. Start from ordinary primitive operations, withhold the winning separator and compare discovery against fixed enumeration, conventional active search and the simpler any-rejection control. Use a known optimum to quantify the cost of finding the intermediate representation. Include a variant with limited unreliable replies to test the need for a richer state. Avoid treating this synthetic discovery result as evidence of a neural effect.
