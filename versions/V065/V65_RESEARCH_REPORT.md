# The Shape of a Problem · V65
## What did the blocking witness buy?

12 December 2026 · Frozen A and B trials · **Stop the current escalation policy and return to theory**

The guided method matched the 64-state delay on coverage in both trials and cost more. It also cost more than plain minimum-column search in both trials under the precommitted measure. Both loss flags are true. The prescribed next step is Strand A, not another round of tuning on these inputs.

**The main finding is where the loss began.** On all 15 problems that reached pair equations, constructing and checking just the first signed witness already cost more than the entire plain solution including verification. This holds even if every later operation were free. It is a measured fact about the frozen implementation on those inputs. It is not a lower bound on the price of all possible witnesses.

[Interactive results](V65_Trial_Explorer.html) · [Protocol frozen before scoring](frozen/PROTOCOL.md) · [Decision record](frozen/results65/decision.json) · [Independent audit](audit.log) · [Reproduction](README.md)

## 1 · Primary decision

Each trial has 24 anonymous exact-cover systems. Ten policies saw the same incidence data. Each answer needed a checkable exact cover or a checked refutation. Lower cost is better. The primary score is the geometric mean of work units across a trial, charging unresolved cases the greater of actual work and ten million. The comparisons use exact products before display rounding.

| Trial | Guided resolved | Delay resolved | Plain resolved | Guided cost | Delay cost | Plain cost | Guided / delay | Guided / plain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 24 | 24 | 24 | 21,215 | 5,929 | 4,552 | 3.58× | 4.66× |
| B | 23 | 23 | 20 | 71,696 | 34,678 | 54,199 | 2.07× | 1.32× |

Success required strictly greater coverage than the delay at no higher cost. Neither trial met either part. The separate stop rule required two cost losses against plain search. It fired. In A, full coverage by the delay made a strict coverage win impossible. In B, all ten methods missed the same four-set instance, 640117. The three additional resolutions by guided over plain were 640121–640123. An early parity calculation settled all three. The delay and the simpler conditional method also solved them.

### Cases both methods resolved

| Trial | Comparator | Common cases | Guided work GM | Comparator work GM |
|---|---|---:|---:|---:|
| A | Plain | 24 | 21,215 | 4,552 |
| A | Delay | 24 | 21,215 | 5,929 |
| B | Plain | 20 | 86,841 | 19,089 |
| B | Delay | 23 | 57,844 | 27,108 |
| B | Conditional | 23 | 57,844 | 20,164 |
| B | Direct supplied product | 23 | 57,844 | 57,318 |
| B | Ungated | 23 | 57,844 | 81,497 |

GM denotes geometric mean. Each row uses its own intersection. The [common-case file](common.csv) reports all 45 policy pairs per trial and family, with counts, totals and both means. Comparing only easy common cases can conceal gains in coverage. Here the plain comparison on B illustrates the effect.

## 2 · Where costs accumulated

The guided engine first tries ordinary search for 64 expanded states. If necessary it checks for simple modular contradictions. To go further, it must construct an integer weighting of available choices that satisfies all incidence equations. Negative weights are allowed. Such a signed cover certifies that an additive modular proof cannot close that state. If an attempted split also has a signed child, the engine may try a stronger proof involving pairs of choices.

| Observed route | A | B | What happened |
|---|---:|---:|---|
| Finished in initial search | 14 | 7 | No algebra bill |
| Root parity contradiction | 2 | 5 | Every guided cost win over plain occurred here |
| Integer growth stopped the attempt | 0 | 5 | Four recovered by fallback, one unresolved |
| Pair equations proved impossibility | 2 | 1 | All three cost more than plain search |
| Pair attempt exhausted the work allowance | 6 | 6 | All 12 finished by fallback |

The local work allowance and final state cap are different. An expensive attempt can hit the first while the fallback still resolves the problem. Of the 12 unsuccessful pair attempts, five came from gap-two graphs where V64 gives a proof in the full language, four from gap-four graph controls where V64 blocks that proof, two from feasible triples, and one from an impossible four-set instance. A budget exit alone makes no statement about expressibility.

| Disjoint guided cost categories | A | B |
|---|---:|---:|
| Initial and fallback search | 57,959 | 593,984 |
| Integer operations and immediate witness checks | 1,291,616 | 3,252,105 |
| Modular tests, remapping and decisions | 811,732 | 1,573,151 |
| Constructing and testing the transformation, including the gate audit | 72,247 | 88,397 |
| Building, reducing and extracting pair equations | 26,306,875 | 22,931,098 |
| Final proof and evidence checks | 311,234 | 1,040,075 |
| **Total work before cap penalties** | **28,851,663** | **29,478,810** |

The pair calculation consumed 84.4% of the pooled work. The transformation search and gate audit took about 0.28%. Guided integer intermediates reached 20 bits in A and 87 in B. The 64-bit growth check runs after computing an intermediate, so it can observe larger values before aborting. The maximum recorded pair-row widths were 9,330 and 9,324 bits. These counters measure a specified proxy. They do not represent CPU cycles, memory peaks or an unrestricted complexity bound.

### Retrospective diagnosis, separate from the frozen scores

The saved counts combine root and child integer work. We replayed the unchanged integer procedure separately on each recorded root and child, matched both signed vectors and reconciled all four integer counter categories with the saved sums. The first witness alone cost between **1.26 and 94.06 times** the complete plain search on those 15 inputs. Together the two witnesses cost between 2.45 and 154.22 times as much. See [witness bills](witness_bills.csv). The sample is selected by the guided method reaching projection. It cannot estimate this ratio on all problems.

| Successful pair proof | Plain total | First signed witness | Final proof check alone | Guided total |
|---|---:|---:|---:|---:|
| A · 640002 | 9,445 | 30,024 | 41,300 | 1,137,747 |
| A · 640003 | 15,892 | 45,049 | 69,843 | 3,458,546 |
| B · 640102 | 11,541 | 35,306 | 58,819 | 1,446,782 |

Even checking each final quadratic certificate by this verifier cost more than plain search. The checker rescans the choices for each proof row. These are two distinct targets for a future theory of cost. Faster pair elimination alone cannot recoup either bill on these records. A cheaper verifier, a compressed certificate or reuse of information accumulated during search could change the comparison. None was tested here.

## 3 · Did the engine discover a useful operation?

The separate local test was eligible on the 16 instances with a checked guided root witness. It received a conflicting row, its options and the odd support of the witness. It sought any expression that distinguishes that pattern from each legitimate singleton. It could use complement, symmetric difference and union. It did not receive a product template. A separate classifier then tested the full Boolean function.

| Diagnostic | A | B | Total search + checking | Recorded time |
|---|---|---|---:|---:|
| Plain grammar | 7 products, 1 other separator | 7 products, 1 other separator | 85,776 | 14.9 ms |
| Affine control | 2 closed, 6 capped | 1 closed, 7 capped | 669,563 | 136.8 ms |

All 16 plain results separated their local patterns. None was rounded, capped or unclassified. The affine arm found no separator. Only three affine searches exhausted their closure. V64’s odd-sum proof independently explains the affine obstruction. The time includes classification. Work units here are the diagnostic’s search and verification counters, separate from policy scores. See [construction records](construction.csv).

The local expression never steered a scored trial. In the scored arm the roles of the auxiliary choice and summand, the reduction rules and the global compiler were supplied. The separate diagnostic’s two non-product outputs occurred on two of the three successful quadratic cases. Calling the local 14/16 a prediction of global success would be especially misleading. The supported conclusion is local rediscovery in this restricted grammar.

## 4 · Conventional comparisons

| Method | A resolved | A score | A raw mean | A seconds | B resolved | B score | B raw mean | B seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Plain minimum-column search | 24 | 4,552 | 16,470 | 0.040 | 20 | 54,199 | 101,665 | 0.481 |
| Component checks | 24 | 3,950 | 13,112 | 0.053 | 20 | 66,943 | 140,889 | 0.812 |
| Frozen 64-state delay | 24 | 5,929 | 24,203 | 0.049 | 23 | 34,678 | 117,209 | 0.329 |
| Root modular tests | 24 | 21,415 | 33,460 | 0.065 | 23 | 57,112 | 119,385 | 0.329 |
| Repeated modular tests | 24 | 99,671 | 210,264 | 0.384 | 23 | 324,312 | 8,249,160 | 13.876 |
| Conditional checks | 24 | 6,758 | 40,915 | 0.084 | 23 | 26,115 | 149,343 | 0.406 |
| Fixed projection | 24 | 20,746 | 1,160,594 | 0.558 | 23 | 99,502 | 1,944,264 | 1.083 |
| Direct supplied product | 24 | 20,852 | 1,168,584 | 0.926 | 23 | 71,071 | 1,216,831 | 1.821 |
| **Guided** | **24** | **21,215** | **1,202,153** | **1.004** | **23** | **71,696** | **1,228,284** | **1.803** |
| Ungated projection | 24 | 20,782 | 1,163,005 | 0.567 | 23 | 99,581 | 1,945,134 | 1.122 |

Scores are penalised geometric means. Raw means are arithmetic means of spent work across all 24 including caps. Seconds sum measured engine and proof-checking time on one host. The [performance table](performance.csv) includes raw totals, counters, evidence bytes, failed attempts and family timings. The [case table](costs.csv) contains all 480 rows.

Guided never beat the conditional method on per-case score. There were 29 ties and 19 losses, with equal coverage. It never beat direct either. It did reduce B’s score relative to fixed and ungated. Five integer growth exits avoided projections, including on the jointly capped input. That limited comparison cannot establish a benefit from the witness itself. Methods also differ in pivot choices, costs and fallback. No winner replaces the registered method.

| Family | Guided resolved | Guided GM | Delay GM | Plain GM |
|---|---:|---:|---:|---:|
| A · Cliques | 6/6 | 328,333 | 23,033 | 13,380 |
| A · Clique controls | 6/6 | 16,313 | 4,564 | 3,539 |
| A · Triples | 6/6 | 19,927 | 3,129 | 1,794 |
| A · Odd blocks | 6/6 | 1,898 | 3,756 | 5,056 |
| B · Wheels | 6/6 | 371,744 | 28,357 | 16,030 |
| B · Wheel controls | 6/6 | 19,539 | 5,967 | 4,535 |
| B · Four-sets | 5/6 | 1,242,866 | 437,028 | 220,523 |
| B · Tripartite gap | 6/6 | 2,927 | 19,557 | 538,314 |

### External references

The graph-specific Tutte test found 12 verified cuts among 18 graph inputs in A and nine among 12 in B. These account for all 21 impossible graph cases here. Graph-only elapsed totals were 2.64 ms and 2.20 ms. A missed cut would prove nothing. The comparator is a sufficient test on graphs. It does not solve general set systems.

HiGHS took 0.319 s and 4.979 s, including construction of the integer program and exact checks of positive selections, excluding imports. Its 12 and four positive selections passed exact verification. The other 12 and 20 records were infeasibility statuses without portable negative proofs from HiGHS. They agree with the verified internal answers where available. Case 640117 alone took about 2.73 seconds in HiGHS. Different guarantee levels preclude folding these times into the main ranking.

**Separate status audit.** After both frozen blocks were complete, the sole all-method cap was checked by increasing the state limit of ordinary search for this case only. It produced a refutation at 13,735 states versus the original limit of 12,000. Its 385,759 search units and 3,502,756 verification units are outside the trial. Two independent checkers accepted the saved proof. All ten frozen records remain capped. This is a retest, with no credit for a held success.

## 5 · Sensitivity and verification

| B cap floor | Guided GM | Plain GM | Delay GM | Guided dearer than plain? |
|---|---:|---:|---:|---|
| 1 million | 65,483 | 36,926 | 31,505 | Yes |
| **10 million, primary** | **71,696** | **54,199** | **34,678** | **Yes** |
| 100 million | 78,915 | 79,554 | 38,170 | No |

A had no final caps. B’s cost-loss flag reverses at the highest sensitivity setting because plain missed three additional cases. For floors above the spent work of the capped records in these two arms, the guided/plain score ratio scales as the floor raised to −3/24. Equality occurs at about 93.76 million units. Under the 100-million alternative there would be no two-loss stop, but guided still fails the primary coverage comparison. We retain the precommitted 10-million decision. All arms and families are in [penalties.csv](penalties.csv).

The run used the committed V64 code, CPython 3.12.16 and SciPy 1.17.0. Independent checking reviewed 160 positive and 304 negative arm answers, 16 caps, 71,548 negative proof nodes and 6,880 quadratic row occurrences. It also checked 32 root and 30 child witnesses across guided and direct, 15 synthesised transformations and 42 partial child certificates. The clean replay reproduced all 480 deterministic arm records, the diagnostic objects, graph cuts and summary files. Clock readings are illustrative. All outcomes are for designed, correlated exact-cover systems. Neither statistical independence nor a benefit in general mathematics follows.

## 6 · V66 question for Strand A

**Can a proof that the current method is blocked be recovered from work the solver has already done?** Distinguish the cost of constructing a witness from scratch from the marginal cost of extracting and checking it from a transcript. Compare that marginal cost plus the cheapest remaining proof against the remaining cost of search, with the same information available to both. An especially useful negative theorem would show when a cheap-looking local warning cannot distinguish an easy continuation from a hard one. The V65 records are now exposed examples. They should not become fresh test data.

The current escalation policy stops here. Keep the theory, the local construction finding and the failed economics together. Qwen stays paused, the human pilot remains with the researcher, and mixed transfer is still due around V66–V68.
