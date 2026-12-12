# Shape of a Problem · V66
## What is an earlier calculation worth?

12 December 2026 · Strand A · Internal proof, frozen comparison and exploratory controls

**Result.** In one precisely defined setting we can tell exactly which information a solver still needs. It can turn one solved problem into a rule for a whole family of related problems. Building the rule costs more up front. Here the investment paid for related inputs. On fresh inputs the cost advantage was fragile. A rule can also be valid on another problem while adding no information at all.

[Proofs](THEOREM.md) · [Interactive results](V66_Reuse_Explorer.html) · [Reproduction](README.md) · [Prior work](LITERATURE.md) · [Next checkpoint](CONTINUE_FROM_V66.md)

### 1 · Why this question follows V65

In V65 the guiding policy tied the delayed baseline on coverage and lost both registered cost comparisons with plain search. The first witness alone cost more than complete search in all 15 cases examined. That policy stays stopped. V66 asks what can be extracted when a solver has already paid for some information. A broader research question allows a gain in capability or transfer to count independently of speed. Every speed claim still has to face strong alternatives with the same opportunity to reuse work.

### 2 · The mathematical idea

Imagine a hidden machine that acts linearly on vectors. You know several inputs and their outputs. A literal record answers only repeated questions. Linearity lets you combine the records, so you can answer any input in their span. For an input outside that span, two possible machines can agree with everything seen so far and give different answers. This pair is the blocking witness. It identifies a missing direction. Querying that direction discharges the obligation. A different basis for the same missing information can also work.

Suppose the machine is A. The request is the **final vector** after h applications, and the earlier input span is S. Let K be the span of the required inputs v, Av, …, A^(h−1)v, taking their joint span for a batch. The exact minimum number of fresh calls is

**dim(S + K) − dim S.** The value of the old information in calls saved is **dim(S ∩ K)**.

This is an instance-wise result for exact deterministic prediction with unrestricted linear completions and arbitrary vector queries. The solver can attain it online without being given K. At the first missing direction in the final record, one possible machine sends that direction to zero and another keeps it fixed. Their final answers disagree. This proves necessity even when intermediate answers were never requested. [The proof](THEOREM.md) also gives counterexamples for multiple different operators.

Two consequences matter for invention.

- Pieces of information can be valuable only together. For the input e₁+e₂, knowing the image of either summand alone saves no call. Knowing both saves one. A rule that discards every observation of zero individual value loses this possibility.
- The **output requirement** changes the obstruction. For a single nonzero linear reading of the answer, at most one call can be saved relative to the vector bound. If the field size exceeds the horizon, no saving is possible. Over small finite fields the one-call gap can occur. For instance over the binary field with A(e₁)=e₂, starting from e₁+e₂ at step three, the vector can be zero or e₁+e₂. Its coordinate sum is forced to be zero. A proof family covers every finite field.

Exhaustive checks in binary dimension three covered 42,714 vector and 298,998 scalar questions grouped by restrictions. In 1,176 scalar cases the vector remained undetermined. Every such exception had just one ambient dimension outside the observed span. Another 208 checks tested the finite-field construction. These are internal checks of the proofs.

### 3 · From an answer to a reusable operation

Follow a seed until the next vector is a combination of earlier ones. Cancellation gives a least-degree relation p(A)v=0. The vectors generated so far span a space U that A preserves. Applying A to the relation proves that the same relation holds throughout U. Reduce the requested power modulo p, then store the power's action on a basis of U. For a future input, split off the part already covered and repeat on the residual. This is the recursive obligation in executable form.

**The useful object is the operation together with its certified domain.** A seed-specific answer, a relation that happens to hold elsewhere and an operator valid on an entire span have different consequences.

The solver determined the coefficients, independent directions and covered subspace from observations. The experimenter supplied linearity, the encodings, the dependence search, polynomial arithmetic and the decision to compile. These are established Krylov and linear algebra methods. No period, seed relation or invariant basis was supplied. V66 tests construction within that language. Autonomous choice of the language remains open.

**One recorded example.** In ring case 660332, the eight paid steps and eight more exposed a first dependence at step 16. The relation was A¹⁶v=v. Applying A repeatedly shows that A¹⁶ acts as the identity on every combination of the 16 independent iterates. This covers 65,536 possible inputs. Because 1,009=63×16+1, the requested operation equals a single step there. The second input was Av+A⁷v, formed by binary addition. Its answer was A²v+A⁸v. The compiled method used zero fresh calls and ten local units. The common verifier spent 2,833 units. A single example illustrates the scope of a derivation, without showing that all those inputs will occur or that compilation is the cheapest strategy.

### 4 · Frozen comparison

The [plan](PLAN.md) and [accounting rules](design.md) were fixed locally before scoring. Thirty binary maps used dimensions 32 and 64, three replicates of each width for four applications and a dense random control. The applications were directed walk parity, domino frontier counts, sums over divisors and a periodic XOR rule. Labels were permuted. Several maps are relabellings of a common construction. These are designed tests of one interface, with no claim of statistical independence.

Each method paid for the same eight historical steps per stream, including repeats. The first request used the historical seed. The next eleven used either nonzero sums of historical inputs, deliberately favourable to reuse, or independent uniform nonzero seeds. Each request asked for the full vector after 1,009 steps. Each method retained its own work. No future seeds were shown.

At a display price of 100 units per action, a total includes all action charges, policy work and verification. Each column sums 30 streams of 12 requests. Parentheses give total calls including the 240 historical calls per column per method. Lower is cheaper.

| Method | Related inputs | Fresh inputs |
|---|---:|---:|
| Literal cache with cycle skipping | 27,898,920 (137,974) | 30,952,589 (148,500) |
| Span interpolation with cycle skipping | 14,573,427 (804) | 15,768,347 (1,370) |
| Per-seed Krylov | 2,278,638 (804) | 3,244,488 (1,370) |
| Krylov plus linear cache of answers | 1,973,461 (804) | 3,230,778 (1,370) |
| Recover matrix and power it once | 3,002,894 (1,454) | 3,119,027 (1,454) |
| Compile on the orbit span | **1,502,656 (804)** | **2,651,745 (1,370)** |

Four strategies attained the exact call minimum on all 2,880 tested prefixes across those strategies. Their arithmetic costs differed. Old data saved 226 directions in each workload. Related inputs needed 564 additional calls against 790 from a cold start. Fresh inputs needed 1,130 against 1,356. Paying 240 historical calls solely to create this history would be a bad purchase on these measurements.

The first task cost 428,269 for compilation against 340,287 for per-seed Krylov across the 30 maps. Compilation first beat all frozen competitors in aggregate at request **3** for related inputs and **7** for fresh ones, and retained the lead through request 12. At the endpoint the reductions against the best fixed frozen competitors were 23.9% and 15.0%. Compilation beat per-seed Krylov on 30/30 and 25/30 individual streams respectively. It answered 330/330 and 200/330 follow-ups entirely from the compiled span. The verifier still worked on those requests.

| Price per call | Related compiled | Best other frozen | Fresh compiled | Best other frozen |
|---:|---:|---:|---:|---:|
| 1 | 1,423,060 | 1,893,865 · answers | 2,516,115 | 2,975,081 · matrix |
| 100 | 1,502,656 | 1,973,461 · answers | 2,651,745 | 3,119,027 · matrix |
| 10,000 | 9,462,256 | 9,933,061 · answers | 16,214,745 | 16,793,778 · answers |

### 5 · What changed under stronger controls

The original horizon leaves remainder one modulo 8, 12, 14 and 16. Several discovered relations thus made the jump unusually simple. After seeing these results, we added a general baseline that caches successive matrix squares and applies only selected powers to each vector. We tested it on the same exposed cases and varied the horizon. The [extension](EXTENSION.md) is exploratory. The frozen crossover claims above exclude this extra arm.

| Steps | Related compiled | Best alternative | Fresh compiled | Best alternative |
|---:|---:|---:|---:|---:|
| 997 | 1,499,020 | 1,968,718 · answers | 2,648,024 | 2,733,274 · squares |
| 1,009 | 1,502,656 | 1,973,461 · answers | 2,651,745 | 2,737,037 · squares |
| 1,024 | 1,505,776 | 1,973,519 · answers | 2,651,642 | **2,599,126 · matrix** |

At 1,009 the fresh-input advantage shrank to **3.1%**. Excluding dense random controls reversed it. On the four applications compilation cost 1,719,621 against 1,715,628 for cached squares, a 0.23% loss. On fresh walk inputs cached squares won, and on fresh divisor inputs plain span interpolation won. On related inputs the four applications cost 937,029 against 1,208,845 for cached answers, a 22.5% saving. The independent comparison gives little reason to prefer compilation without knowing the workload.

**Time and space.** At 1,009 in the extension, measured solver plus verifier time was 150.5 ms for compilation versus 139.5 ms for cached squares on fresh inputs. For related inputs it was 77.3 ms versus 113.6 ms for cached answers. Timings include simulated action and instrumentation, are single-run observations and vary by machine. Maximum final persistent policy slots on fresh streams were 264 for compilation, 576 for squares and 166 for cached answers. Slots exclude transient memory and verification. Maximum observed dependence degree was 64. Binary coefficients do not grow, and polynomial intermediates up to 128 bits are treated as single logical words. These measurements do not predict integer arithmetic costs.

**Checking matters.** In the frozen related stream, the compiled total includes 80,400 in action charges, 179,040 local units and 1,243,216 verification units. For fresh inputs these quantities were 137,000, 820,998 and 1,693,747. The common checker uses trusted pairs and a separate elimination order. It recomputes relations and caches residues. An offline audit checked the 298,078 recorded pairs, 4,320 outputs and claimed relations against the hidden maps. Shared input preparation took 7.64 ms. The work proxy excludes preparation of the dataset, interpreter overhead, file writing and offline audit. See [design](design.md) and the timing files. No tuned domain-specific library was benchmarked.

### 6 · Transfer without benefit

We carried the first seed's relation unchanged to each other map's initial seed. Each test reset to the target's eight historical steps. A pass requires a zero **vector** residual.

| Ordered transfers | Passed | Same minimal relation | Extra calls to test all | Local diagnostic units |
|---|---:|---:|---:|---:|
| Same family, 150 | 49 | 26 | 2,062 | 116,956 |
| Different families including dense, 720 | 44 | 0 | 5,258 | 306,048 |

All 44 cross-family passes also occur among the 432 ordered comparisons between the four applications. Every pass targeted the divisor transform. Sources were ring dynamics (36/36), dominoes (6/36) and walks (2/36). The other directions all failed. Diagnostic costs include failed attempts and exclude previously available source work and target histories.

**Why the 36 ring identities travel.** For a cyclic shift S of power-of-two length n, the ring rule is R=I+S+S⁻¹. In binary arithmetic (R+I)^(n/2)=S^(n/2)+S^(−n/2)=0. The six measured seed relations were powers of X+1 of degrees 15, 16 or 32. For the divisor map D, D+I sends an index only to proper multiples, at least doubling it. Seven such moves exceed 64, so (D+I)^7=0. All six observed ring formulas therefore annihilate every tested divisor space. A shorter identity was already available there. This explanation uses the known adapters after scoring. Other ring seeds need not have the same degrees.

Validation of a passing candidate consumed the full remaining information budget for its target seed. For every cross-family success that budget was already zero. Correctness elsewhere gave **zero additional calls saved**. A structural promise connecting the operators could change this conclusion. The experiment leaves open possible arithmetic savings from a guess.

### 7 · Decision

Retain the distinction between reusing a procedure, a certified operation on the same system, and an identity across systems. Treat the exact call result as a model-specific theorem. Record conditional computational benefit, weak evidence of cross-domain usefulness and no autonomous discovery of linearity. V65 remains closed. The next test should remove the supplied linear interface and ask whether a solver can identify what an argument remains valid for before seeing a solution. The mixed Olympiad transfer due under guide section 8 is the place to try it.
