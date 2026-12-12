# The Shape of a Problem · V57
## When the available operations cannot explain the answers

12 December 2026 · Internal proofs, simulated membership queries and reproducible experiments

**Main finding.** A failed explanation sometimes tells us *which operation is missing*. Every proposed operation has consequences that hold for all rules built without it. Finding a violation can justify introducing a new operation, even when thousands of possible explanations remain. The justification depends on exactly which alternatives the language allows.

Suppose a rule accepts {A}, accepts {B} and rejects the empty set. No single list of required and forbidden letters can explain all three answers. Any requirement common to both positives has to be empty. Any exclusion compatible with both still lets the empty set through. The engine has evidence for a second alternative. Now suppose {A} passes but {A,B} fails. Adding a letter can hurt. No number of alternatives made entirely of positive requirements can explain that. Within the tested language, exclusion is necessary.

These arguments give two different diagnoses from very little information. They do not reveal the whole target. They also do not prove that unrelated mathematical languages must use these particular symbols.

[Try the six-letter experiment](V57_Operation_Lab.html) · [Experimental plan](PLAN.md) · [Exploratory extension](EXTENSION.md) · [Reproduction guide](README.md)

## 1 · The experiment

V56 identified any of 899 rooted positive graph rules under a promise that the correct rule was available. All 32 length-five words outside that catalogue led to false singletons. V57 separates four objectives.

1. **Reject** the current language by a finite contradiction.
2. **Diagnose** an operation that any repair in a specified family has to use.
3. **Recover** an actual rule that explains the entire target.
4. **Challenge the enlarged family** when its own assumptions could be wrong.

We studied two finite domains. One contains all 64 subsets of six letters. The other contains all 67 linear subspaces of the four-dimensional binary vector space. A subspace is represented by its nonzero vectors, so the zero subspace is the empty mask. Intersections remain valid inputs. A union need not be a subspace. In the latter domain, observed features obey linear dependencies, for example containing u and v forces u+v. No basis or selected target expression is given to the decision policy.

A base rule accepts X exactly when P ⊆ X for some fixed, valid but unknown P. A term can additionally exclude one point outside P. The second new operation permits two alternative terms. Each term has its own optional exclusion. Generate all such formulas, collapse identical full truth tables, and record the simplest representative. Every candidate is nonempty. An absence-only rule can require the empty set. A user of the algorithm must provide the domains, these elementary operations and a membership oracle. The solver receives no hidden formula, target index or task-specific operation hint.

| Minimum added operations | All subsets | Binary subspaces |
|---|---:|---:|
| None | 64 | 67 |
| Exclusion | 192 | 240 |
| Alternatives | 1,351 | 1,765 |
| Both | 22,746 | 33,265 |
| **Total** | **24,353** | **35,337** |

All 59,690 meanings were tested under each of ten policies. The two domains were chosen in advance. They share an inclusion structure, so the second is a test of dependence between features, not an independent test of entirely unrelated mathematics. A separate unrestricted graph argument appears in section 6.

## 2 · The calculus of missing operations

Let Y and N be the observed positive and negative inputs. Write I for the intersection of the positives, with the full universe as the intersection of an empty family. For nonempty Y let U be their ordinary union. Consider a finite family of legal inputs closed under intersection and containing the full universe. We assume a consistent deterministic transcript.

### Required information

**One positive term exists exactly when no negative contains I.** Any P common to the positives is contained in I. If a negative contains I it contains every such P and would be accepted. In the other direction I itself is a legal requirement. This decides whether the starting language has failed without search over all future repairs. A negative answer on the full universe suffices even before any positive appears.

**A positive disjunction is impossible exactly when some positive is contained in a negative.** Upward closure proves one direction. For the converse use every observed positive as an alternative requirement. With no positives, allow the empty disjunction for this unrestricted argument. A violation witnesses the need for an operation that can break upward closure. The available such operation in V57 is exclusion.

**For nonempty Y, a single term with arbitrarily many exclusions is impossible exactly when some negative Z satisfies I ⊆ Z ⊆ U.** Every required point must lie in I and every forbidden point outside U. The strongest rule allows just this interval on legal inputs. It can be written by requiring I and forbidding every point outside U. U need not be a legal input, since it serves only as an upper bound. A negative in the interval proves a need for branching even if we remove the one-exclusion limit.

These last two tests are independent. We checked that on the complete truth table of every generated rule the two violation bits equal its minimum-operation group. With a partial transcript, a test can already prove the need for one operation while the other remains uncertain. The score called “witnessed” below checks for proofs of every operation the true rule needs. This is a retrospective scoring criterion. A learner that has one proof cannot infer that no additional operation is necessary.

### How many alternatives are needed?

The previous argument extends to a precise minimum. Make a vertex for every positive example. Mark a group of vertices as a conflict when no one permitted term can accept them all and reject every observed negative. For a positive term this happens when a negative contains the group's intersection. For a term with arbitrary exclusions use the group's interval. For a bounded exclusion count, test the allowed terms directly or solve the associated hitting problem.

**The minimum number of terms is the minimum number of colours that can be assigned to the positives without making a conflict monochromatic.** Given a fitting disjunction, assign each positive to one term accepting it. Its colour group has no conflict. Conversely construct a term for every nonempty colour group by the definition of conflict. Their disjunction fits. A conflicting singleton means no such disjunction exists. This is a hypergraph formulation of the standard consistent formula cover problem. It provides an exact description, with no claim of efficient general colouring.

For m ≥ 3 let the positives be the m sets obtained by deleting a different point from an m-element universe. Let the only negative be empty. Every proper nonempty group of positives has a common point, so one positive term covers it safely. All m together have empty intersection and the negative lies inside their interval. Thus a single conflict can require arbitrarily many witnesses. Two terms still suffice, by splitting into two nonempty groups. **The amount of evidence needed to force an operation can grow while the number of operations needed to repair the rule stays small.**

We enumerated all 3⁸ − 2⁸ = 6,305 partial labellings with a positive among the eight subsets of three points. A dynamic program covering positives by explicit terms and another covering them by conflict-free blocks agreed on every minimum, in both languages.

| Allowed terms | One | Two | Three | Four | Impossible | Every pair fits but one term fails |
|---|---:|---:|---:|---:|---:|---:|
| Positive | 1,210 | 434 | 20 | 0 | 4,641 | 2 |
| Arbitrary exclusions | 2,657 | 3,058 | 572 | 18 | 0 | 16 |

The last column overlaps preceding counts. The family above was also tested for m from 3 through 10. The argument covers arbitrary m. A limit on observations can completely hide the need for an operation. On inputs containing at most one letter, “requires A” and “requires A and excludes B” agree everywhere. No adaptive strategy can separate them there. The pair {A,B} does so immediately when allowed.

## 3 · Planned policy comparison

All strategies can use a noiseless yes/no answer to the question “does this input pass?” Both branches were generated in advance. The learner keeps the surviving truth tables. Each policy terminates at one remaining table. A stored index is used only for deterministic tie breaking or reconstruction. None of the external challenges entered policy selection.

- **Law first** asks about the universe and then the maximal proper inputs, called coatoms. These are the six sets missing one letter or the 15 hyperplanes. Stop the prefix if the base is contradicted. Otherwise probe the intersection of the positive coatoms if unasked. At this point at most one base rule survives. While it survives, challenge it where agreement would eliminate the most extended competitors. After rejection balance the surviving full catalogue.
- **Base first** balances only base candidates until at most one is left and then balances all survivors.
- **Wide GBS** uses ordinary generalized binary search from the outset, splitting the surviving truth tables as evenly as possible.
- **Prior GBS** balances surviving probability mass. Initial group masses are proportional to 4, 2, 2 and 1 in table order with uniform weights inside each group. This is a fixed simplicity assumption with integer numerators, not learned calibration.
- **EC²** uses equal weights per table and cuts edges between different operation groups. For a group-count vector a let E(a) be the sum of pairwise products across different groups. For a split with counts y and z minimise |y| E(y) + |z| E(z), proportional to expected remaining cross-group weight. Break ties by ordinary balance.
- **Short** takes the smallest informative input. **Random** samples uniformly among informative inputs with four seeds. Except in the specified law prefix the strategies skip redundant questions. Ties favour smaller inputs then numeric index.

The exploratory proofs in sections 4–6 use weaker promises or different query budgets. PLAN.md and the selection code were hashed before the two main runs. The scoring and independent checks were written afterwards. These are internal integrity records with no third-party timestamp. An initial scoring assertion caught double counting of the root as a final observation when the termination budget was encoded as zero. We corrected that bookkeeping before producing the tables. An initial verification assertion also incorrectly assumed every path needed at least eight labels. Verification now scores short paths at their actual end. Neither fix changed the policies.

### Primary outcome

Each omission group gets equal weight, then every distinct truth table inside a group gets equal weight. Thus a high-volume group cannot bury the behaviour on rarer operations. The unit for detection is a transcript that rules out every base explanation by eight labels. The rightmost columns report mean labels until a unique answer in the enlarged language. Smaller is better there.

| Policy | Sets detected by 8 | Subspaces detected by 8 | Sets to recovery | Subspaces to recovery |
|---|---:|---:|---:|---:|
| Law first | **93.27%** | 74.22% | 15.99 | 16.91 |
| Base first | 62.10% | 43.42% | 15.12 | 17.44 |
| Wide GBS | 66.90% | 61.07% | 15.23 | 16.89 |
| Prior GBS | 80.79% | **77.71%** | **14.43** | 16.60 |
| EC² | 81.26% | 76.29% | 14.80 | **16.52** |
| Short | 4.12% | 2.95% | 47.09 | 49.25 |
| Random, mean of four trees | 40.37% | 31.06% | 24.24 | 31.74 |

Law first wins the fixed eight-label set comparison. The same prefix spends more time on subspaces with 15 maximal tests. The prior and EC² both beat it there. Even on sets, EC² reaches the first contradiction in 4.412 questions on average versus 4.432 for law first. Reporting one deadline alone would disguise this reversal.

| Law-first result at 8 | Sets | Subspaces |
|---|---:|---:|
| Detect exclusion-only targets | 100% | 100% |
| Detect alternative-only targets | 100% | 42.44% |
| Detect targets needing both | 79.82% | 80.22% |
| Detect, weighting every omitted truth table equally | 19,699 / 24,289 | 27,673 / 35,270 |
| Have direct proofs for every needed operation, equal group weights | 66.54% | 45.59% |
| All survivors agree on the exact operation group, equal group weights | 11.47% | 4.00% |
| Unique full rule, omitted groups | 0% | 0% |

No base target was falsely rejected. This is a consistency property of noiseless membership and the exact starting language. It offers no error protection under noise. By termination all in-catalogue targets were identified under every method. This is guaranteed by the construction and the separating finite truth tables. Law first needed at most 24 labels on each domain. It still lacked a direct unbounded-language proof of all needed operations on four omitted set targets and 1,361 omitted subspace targets. A catalogue conclusion can be stronger than what the observed answers alone justify about larger families.

### Cost of early diagnosis

On the three omission groups the law policy spent respectively 4.43 and 4.71 labels on average obtaining a contradiction, then 11.56 and 12.21 additional labels recovering a rule. At 16 labels it had recovered 73.20% of set targets, compared with 91.52% for prior GBS. On subspaces these rates were 45.52% and 49.51%. Fully certifying an unchanged base target cost law first 18.38 and 15.84 labels respectively.

For partial prediction we output the first surviving rule by number of operation types, breaking ties by catalogue order. Among inputs that had not been queried after eight labels, mean error across the three omission groups was 16.13% on sets and 14.01% on subspaces for law first. Base first gave 13.66% and 8.89%. The candidate tie break affects these figures. A question useful for falsification need not be the best for prediction. All remaining inputs were scored exactly. These are unseen labels on known finite domains, with no claim of generalisation to other domains.

Here over-expansion means that the current simplest output invokes an operation absent from the true minimum group. At eight labels the rate was zero for law first in both domains, 1.06% for prior GBS on sets and 1.96% for wide GBS on subspaces. A zero value may hide an inadequate provisional base rule. All methods maintained enlarged candidates in memory. These figures do not represent memory saved by delaying expansion.

## 4 · What can be learnt without an enlarged catalogue?

This exploratory result removes the assumption of a known number of alternatives. It assumes instead that the hidden rule is nonempty and **upward closed**. Whenever an input passes, every larger legal input passes too. The task is to identify P if the rule is “contains P” or to prove no such P exists. The procedure must return the actual P for a base rule. This is a smaller output task than identifying an arbitrary disjunction.

### Exact worst-case labels

| Domain | Optimum | In the test domain |
|---|---:|---:|
| All subsets of n points for n ≥ 2 | n + 1 | 7 for n = 6 |
| All subspaces of a d-dimensional space over a field with q elements, d ≥ 2 | (q^d − 1)/(q − 1) | 15 for d = 4, q = 2 |

**Upper bound by intersection.** The universe passes by promise. Ask all maximal proper inputs. Intersect the ones that pass to obtain P, taking the universe if there are none. Every legal X is the intersection of its maximal proper supersets, allowing equality. For sets this follows by deleting one absent point at a time. For vector spaces any vector outside X is separated from X by a linear functional vanishing on X. If a negative maximal input contains P, reject the base. Otherwise ask P if its answer is still unknown. A no rejects it. If P passes, any X containing P passes. Any X not containing P is contained in a maximal input missing P, which must have failed. This proves the rule everywhere.

For sets this costs at most n + 1 labels. There are 2^n distinct base rules plus a possible rejection, for example “contains either of two particular letters”. These require more than n bits. This proves optimality. It excludes the top probe used in the main mixed experiment because upward closure and nonemptiness are now promised.

**Saving the final question on subspaces.** There are c = (q^d − 1)/(q − 1) hyperplanes, since nonzero functionals define the same kernel exactly up to nonzero scalar multiple. If zero or one hyperplanes pass, P is already known to pass. Once two hyperplanes pass, their intersection has codimension two. It lies in q + 1 hyperplanes by taking the two-dimensional quotient. A third such hyperplane must pass under any base explanation. If it has already failed, reject. Otherwise at the first two positive answers every other previously tested hyperplane has failed, so at least one implied hyperplane is untested unless there is already a contradiction. Skip one implied hyperplane and continue. The final P lies in the skipped hyperplane. If P passes, upward closure justifies its predicted answer, so no further probe is needed. This uses at most c labels.

For the lower bound take the rule that accepts only the whole space. For every hyperplane H the alternative base rule “contains H” differs on H alone. Every one of those c inputs must be queried on the first target's path. This proves the stated optimum. The code tests the binary case. The proof uses the existence of a third hyperplane and works over any finite field.

**What this says about relationships between operations.** On subsets, knowing that two maximal examples passed need not imply a third maximal answer. Linear dependence can supply such a forced consequence for free. Nevertheless, the number of hyperplanes grows exponentially in binary dimension. The tactic that gains a label can coexist with a large absolute cost.

### Recovering as many positive alternatives as necessary

A second procedure needs no formula list. Keep the already discovered minimal positive inputs. Test a maximal input outside their upward closure that is still unclassified. A negative rules out everything below it. From a fresh positive, descend through smaller legal inputs while retaining a yes. At a minimum, add that input as an alternative and repeat. Cached implications allow reusing a positive already known. When every input is covered or ruled out, the discovered minima are exactly the unique generating antichain of the upward-closed target. Every minimum must occur in any equivalent positive disjunction, since it must contain an accepted requirement no smaller than itself.

The unseeded procedure is a conventional monotone search. We compared it with the same learner prefixed by querying maximal proper inputs, propagating all known answers. On full domains we used every one- or two-minimum target plus all distinct higher-minimum rank thresholds. The first two groups overlap the main catalogue. The following means count distinct oracle questions, with uncompressed input scanning and inference work separate.

| Domain and number of minima | Targets | Ordinary descent | Maximal inputs first | Full scan |
|---|---:|---:|---:|---:|
| Sets, one | 64 | 9.02 | 8.03 | 64 |
| Sets, two | 1,351 | 14.29 | 14.61 | 64 |
| Sets, three or more | 5 | 35.20 | 36.20 | 64 |
| Subspaces, one | 67 | 16.58 | 16.03 | 67 |
| Subspaces, two | 1,765 | 18.19 | 17.00 | 67 |
| Subspaces, three or more | 3 | 47.67 | 52.33 | 67 |

Both search orders recovered all targets. The maximal-input prefix often cost more on the rank thresholds. The smaller exhaustive checks covered all 167 nonempty monotone rules on four letters and 459 on the subspaces of binary dimension three. The larger domains were not exhaustive over all upward-closed rules. The learner scans an explicit finite domain and can require many tests. There is no claim of scalable oracle-free invention.

## 5 · The enlarged grammar fails too

The independent stress definitions used rank thresholds, exact ranks, odd rank and comparability to each fixed domain element. Rank is cardinality on sets and vector-space dimension on subspaces. We generated 79 named tasks on sets and 78 on subspaces. An exact truth-table comparison left **68 and 73 distinct rules outside** the enlarged catalogue.

All ten strategies still terminated at wrong singletons for all 141 omissions. Each stored transcript has a separating input that was not queried. The checker finds it by comparing full truth tables after the run. That information was unavailable to the selector. In the demo, odd cardinality gives a false singleton after 14 questions. The set {A} exposes it.

This is a deliberately adverse test. Most policies only ask questions on which current candidates disagree, making both answers compatible with some survivor. Even the law prefix did not empty the catalogue on these tasks. An in-catalogue certificate of uniqueness cannot by itself establish the adequacy of the enlarged language. With arbitrary Boolean targets on a finite domain, an unqueried input can always be flipped without altering the transcript.

## 6 · Returning to V56 without listing five-step rules

We replayed the exact saved V56 six-arrow decision tree. Then we added a separate structural test. It knows the old bound of four arrows, the labels A and B and the assumption that the hidden rule is an arbitrary forward-reachable rooted positive pattern. It receives neither the length-five answer catalogue nor the right sequence. This test uses **larger input examples** and is exploratory.

Let L(k) have vertices 0 through k and both possible labelled arrows from j to j+1 at each level. A pattern Q admits a rooted map to L(k) exactly when its vertices can be assigned depths from 0 through k with every arrow raising depth by one. All vertices are reachable, so any such depth assignment is forced by path lengths.

1. Ask L(4). If it passes, this particular test is inconclusive.
2. If it fails, ask L(8). If that also fails, stop as inconclusive. Cycles, inconsistent levels or greater depth are possible.
3. If L(8) passes, binary search for the smallest passing depth d. Passing L(d) while failing L(d−1) proves the existence of a path of length d. Every vertex has the depth of a path from the root. If no vertex reached d the pattern would fit L(d−1). Hence the old four-arrow grammar is impossible whenever d > 4.
4. At each level j, delete just the A arrow from L(d). If the rule still passes choose B, otherwise choose A. Submit the resulting single labelled chain for verification. If it fails, report the depth result alone.

**Why a successful chain check proves equivalence.** Acceptance gives a map Q into the proposed chain. The established path of length d inside Q must map onto the chain in order and with the same labels. That path induces a reverse rooted map from the chain into Q. Composition proves identical answers on every finite input, including inputs not used in the test. This conclusion holds for any reachable positive pattern satisfying these tests. It does not assume that the hidden target was itself written as a word.

| Probe outcome | Cases | Additional labels per case | Additional arrows per case |
|---|---:|---:|---:|
| Old rules, inconclusive immediately | 96 | 1 | 8 |
| Other old rules, inconclusive at second probe | 803 | 2 | 24 |
| Previously missed length-five paths, recovered exactly | 32 | 10 | 96 |
| Branching control, depth proved and chain declined | 1 | 10 | 96 |

The control requires the five successive A steps and also B from the root to the same first point. Every single chain fails this shared requirement. The depth evidence still holds. No old target was wrongly flagged. “Inconclusive” leaves the original inference unverified by this audit. It is not a proof that the rule language is adequate.

The largest new example has **16 arrows**, compared with six in V56. A strong alternative given the entire list of 899 old rules and all 32 length-five paths can use the old leaf to restrict the candidates and then balance tests on their catalogue's canonical examples. This needed only one extra label on 22 paths and two on 10 paths, averaging 1.3125 labels. It needed no further question on 875 old rules. The structural algorithm is costlier. Its benefit is a proof from a broader assumption and a recovered representation without enumerating the winning words. The control's target list and the structural algorithm's choice of a depth test are both human-specified information.

## 7 · Accounting, checks and provenance

Times below are single-process elapsed readings on the execution host, Python 3.12.16 using the standard library. The runs build complete reusable policies. Timing files store nanoseconds. They do not measure a real external oracle's latency.

| Computation | Work | Seconds |
|---|---|---:|
| Set catalogue and ten policies | 24,353 meanings | 5.09 |
| Subspace catalogue and ten policies | 35,337 meanings | 7.76 |
| Scoring, external tests and output | 596,900 target-policy pairs plus stress | 7.28 |
| Separate census and target-by-target verification | Direct finite-set evaluation, all policies | 7.44 |
| Monotone checks | 626 exhaustive small cases and 3,255 full-domain cases | 0.13 |
| V56 bridge including conventional comparison | 932 test cases | 0.53 |
| Conflict tests | 6,305 transcripts under two languages | 0.28 |

Main catalogue generation alone took 0.024 and 0.020 seconds. The law trees took 0.491 and 0.730 seconds, wide GBS 0.443 and 0.759, prior GBS 0.596 and 0.933 and EC² 0.513 and 0.738. These per-tree measurements include prediction packing and tree construction, excluding file writes. The law trees visited 370,609 and 562,917 candidate occurrences, including redundant prefix questions. After the prefix they considered 240,642 and 354,337 informative splits. Mean total numbers of displayed points through solution, equally weighting omitted groups, were 63.40 and 104.42 for law first versus 56.68 and 102.70 for prior GBS. A vector input is charged by the number of nonzero vectors explicitly represented, without basis compression. Timers exclude exploratory drafting, packaging, previous V56 construction and the display layer. No peak-memory or total research-compute claim is made.

Truth tables require 64 or 67 bits each. Scoring packs 32 bits per input into an integer, at most 2,144 bits. The largest possible count is bounded by the catalogue size below 2³². Expected edge scores and prior comparisons use exact integers. The prior is fixed and was never trained. Counters and trees are included. Full-domain enumeration, pair generation, and worst-case conflict checking are genuine scaling barriers. This study does not provide a complexity advantage over the best specialised algorithms.

The independent checker reconstructs the linear domain by testing closure on all 2¹⁵ feature masks, regenerates the function groups using ordinary sets, verifies every expression and both semantic flags, replays every target under every tree and checks detection, proof totals at eight, final label costs and point costs. The clean replay regenerated 35 deterministic outputs byte for byte. The interactive lab's logic was checked with Node on all 24,353 set rules and the five showcase scenarios. Its visual layout was not browser-tested.

### Related work and scope

- [Robert Nowak, Generalized Binary Search](https://nowak.ece.wisc.edu/gbs.pdf) supplies the conventional balanced selection approach.
- [Golovin, Krause and Ray, Near-Optimal Bayesian Active Learning with Noisy Observations](https://proceedings.neurips.cc/paper_files/paper/2010/file/1e6e0a04d20f50967c64dac2d639a577-Paper.pdf) supplies the EC² equivalence-class objective. Our use is the noiseless special case, with no imported performance guarantee.
- [On Exact Learning Monotone DNF from Membership Queries](https://arxiv.org/abs/1405.0792) places the subset recovery problem in classical monotone formula and hypergraph learning.
- [Minimizing DNF Formulas](https://people.cs.rutgers.edu/~allender/papers/mindnf.pdf) gives background on partial Boolean functions and covering. [Hardness of Learning DNF and Intersections of Halfspaces](https://mbraverm.princeton.edu/files/ABFKP_Proper_Hardness_08.pdf) discusses prior connections to hypergraph colouring.
- [ten Cate and Dalmau, Conjunctive Queries: Unique Characterizations and Exact Learnability](https://arxiv.org/abs/2008.06824) provides the setting for the graph part and the role of homomorphisms.

This checkpoint combines established methods with internal arguments, comparisons and counterexamples. Novelty priority and independent peer review are unestablished. V56's near tie between glued questions and a random pool, V55's size and runtime losses, V54 saturation and V53 calibration failures remain part of the record. No live Qwen inference, human experiment, new olympiad attempt or open-ended mathematics benchmark was run.

## 8 · Next question

The system was told which laws to inspect. Can it discover a useful law of the available operations and turn a violation into a new construction on its own? V58 should search a small generic language of transformations for properties preserved by the current operations, verify each preservation claim, then construct economical tests for violations. Compare against direct widening, blind property enumeration, targeted falsification and the learned or fixed simplicity prior. Include operations indistinguishable by the available law language, measure the search cost and retain the need for a trustworthy source of evidence. The most consequential unresolved step is selecting the useful test without installing it by hand.
