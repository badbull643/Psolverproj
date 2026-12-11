# The Shape of a Problem · V35
## When a measurement has to serve several proofs

11 December 2026 · Internal research checkpoint

**Question.** Can the number of questions left tell us what mathematical quantity to construct next, when several answers are required simultaneously?

**Finding.** For systems of binary equations it can. Each obligation restricts the next measurement to a set of sums of its own equations when the remaining budget is tight. Intersecting those sets proposes shared measurements. Recursion checks whether they work together. On a controlled family, that recursion isolates an aggregate absent from both lists of input equations. For fixed observations the corresponding problem is to minimise the dimension spanned by the proofs together. Shortening each proof separately can make this arbitrarily worse.

This is a theorem and an exact algorithm in specified models. The researcher supplied the mathematical language, access model, data generators and algorithm. The program chose the measurements and leaf witnesses from the constraints. The experiments do not establish human-like invention or a general advantage in mathematical reasoning.

## 1. A four-bit example from the random trials

Let a,b,c,d be bits. In each column return the index of any false equation. Addition is XOR. Both answers must be correct on the same input.

| Index | First obligation | Second obligation |
|---|---|---|
| 0 | c+d=0 | a=1 |
| 1 | a+c=1 | c+d=0 |
| 2 | b+c=1 | d=1 |
| 3 | a+c+d=1 | a+b+c=0 |
| 4 | a=0 | a+c=1 |
| 5 | d=0 | b+c+d=0 |

The solver found the following plan in r4_9. First ask for **a+d**, which appears in neither column.

* If a+d=0, ask for a+c. A zero gives answers (1,4). A one gives (0,1).
* If a+d=1, ask for a. A zero gives (5,0). A one gives (4,2).

For instance, on the first branch a=d, so a+c also measures c+d. On the other branch, knowing a reveals d. The first question creates a different useful identity for each possible answer.

The shortest contradiction in each column uses three rows. Even the best pair of shortest contradictions requires four independent fixed readings. Taking rows 0,1,4,5 in the first and 0,1,2,4 in the second gives two longer contradictions using only a,c,d. Three fixed readings are optimal. Adaptively, two suffice. Under a two-question limit the minimum worst-path coefficient count is four. Allowing three questions lowers it to three by reading individual bits. This instance is selected after the experiment to illustrate all three distinctions.

## 2. A fixed representation shared by many obligations

For each task j, let its conditions be affine equations on the same hidden vector x over a field. Each list is inconsistent, and the output must give one violated equation per list. A fixed linear observation has row space W. On any given fibre, an equation with coefficient outside W takes every scalar value, so it cannot be certified false throughout the fibre. Every row in W is determined on that fibre.

Consequently W suffices **if and only if** the equations whose rows lie in W form an inconsistent subsystem in every task. Otherwise take a state satisfying all those rows for the failing task. No index for that task is valid throughout its fibre. Conversely, read all the determined rows and identify a violation in each list.

Thus the exact joint fixed cost is

    minimum over one inconsistent subsystem per task
    of the rank of the union of their coefficient rows.

Deleting redundant members cannot increase rank. It suffices to consider inclusion-minimal contradictions. Over the binary field such a contradiction of k rows has XOR of augmented rows equal to (0,1) and coefficient rank k−1. Indeed another independent zero-coefficient dependency either gives a smaller contradiction or can be removed from the original one. This justifies the enumerator.

**Extension to real geometry.** For each task of finitely many compact convex conditions, or of polyhedral conditions, the same minimum-rank principle holds for *separating affine scores* in place of literal equation rows. Choose scores nonpositive on the respective conditions with a strictly positive constant sum within each task, permitting zero scores. Minimise the combined rank of all their slopes. Observing those slopes suffices. Conversely, a successful observation maps each task's conditions to sets with empty joint intersection. A common image point would leave every proposed violation potentially true as a condition somewhere on its fibre. Projected compact convex sets remain compact and convex. Projected polyhedra remain polyhedral. Apply V34's separating-score construction in the image and pull the scores back. Their slopes lie in the observation row space. An empty individual set can use a positive constant score. This is an existence argument and was not implemented for real sets here.

**An arbitrarily large penalty for local optimisation.** Give task i the private equations xᵢ=0 and xᵢ=1 and also the common triple y=0, z=0, y+z=1. All variables are independent. Each unique shortest contradiction requires just xᵢ. For k tasks those choices need k measurements. Two common measurements solve all tasks. A single measurement cannot suffice for k≥2 since each task's only contradictory rank-one choice is its private direction. The generator checked k=3 through 10. This construction deliberately exposes the common triple. It establishes a worst-case separation.

## 3. How the budget generates new questions

Work now over the binary field. At any node reduce every augmented row (a,b) of a·x=b modulo all measured equations using a common echelon basis. This expresses the remaining conditions on the current affine fibre. A reduced row (0,1) is an immediately reportable violation. Stop when every task has one.

Suppose d≥1 questions remain. Set L=2^(d−1). For task j compute Dⱼ(q,c), the minimum number of its reduced rows whose XOR is (q,c), or infinity if absent. The empty subset is allowed. Subset dynamic programming updates the shortest length for each reachable sum, using each row at most once.

**Exact individual test.** A nonconstant proposed query q, represented modulo earlier observations, leaves task j solvable on both branches within d−1 rounds precisely when either

    Dⱼ(0,1) ≤ L

or

    Dⱼ(q,0) ≤ L  and  Dⱼ(q,1) ≤ L.

If the old contradiction fits, ignore the new question. Otherwise on branch q·x=b an inconsistent subset of at most L old rows has to use the new equation in its contradiction. Its old rows must sum to (q,1−b). Conversely that sum certifies an inconsistent subsystem on the branch. The size threshold is exactly V34's single-task theorem applied inside the fibre. Earlier equations and the new query are free context and do not count as original rows.

When even one obligation is tight, candidate directions can therefore be **generated from row sums**, independent of the number of unused ambient coordinates. Intersect all tight sets. A successful tree must choose from this intersection, and both child problems must succeed with the reduced budget. This yields an exact decision procedure if unrestricted steps enumerate all remaining directions. If all tasks have slack, the test gives no pruning. Individually sufficient tests are necessary but can be insufficient for joint continuation.

Queries differing by previous measurements induce the same split up to exchanging children. For cost optimisation the solver tries the least Hamming weight representative of each class, enumerating its earlier-row offsets. The two child fibres as an unordered pair are unchanged. For each candidate the recurrence adds this weight to the larger of the two optimal continuation costs and takes the minimum. This counts each coefficient used along a path, without caching input reads. Depth and arithmetic work are separate objectives. Exact small searches use the minimum feasible depth and then one extra allowed query, capped at n.

## 4. Evidence and limitations

The frozen primary sample has 54 random systems (36 pairs and 18 triples) and eight structured cases including recodings. Inputs have four to six bits. Random coefficients are distinct nonzero masks within each list, with n+2 rows and random right sides conditioned on inconsistency. The program reads only these formal lists. Timings below exclude interpretation, software startup and the manual choice of model.

| Comparison on 62 records | Count |
|---|---:|
| Joint fixed rank below first shortest choices | 11 |
| Joint fixed rank below even best tied shortest choices | 3 |
| Adaptive depth below optimal fixed rank | 51 |
| Adaptive depth below sum of isolated optimal depths | 54 |
| Lower worst-path coefficient count with one more question allowed | 28 |
| At one below optimal depth, some first query passed all individual tests | 32 |

The sum of isolated depths is a sequential benchmark. It may reuse nothing. Joint fixed optimisation and full adaptive search without filtering are stronger controls. Counts include dependent recodings and are descriptive.

| Depth and cost solver | Distinct cached states | Tested candidate splits | Seconds |
|---|---:|---:|---:|
| Budget filter | 240,289 | 500,497 | 5.965 |
| Same recursion without filter | 570,319 | 1,760,175 | 13.247 |

The two methods agreed on every small optimum and extra-budget cost. The filter was faster in 61 of 62 single-run comparisons. Enumeration of fixed contradiction choices took 0.0069 s across these inputs. Generating and saving all inputs took 0.0058 s. The separate audit took 0.969 s. It checked fixed ranks over all subspaces through dimension six, replayed symbolic leaf implications, and checked adaptive costs via explicit state partitions for all 40 cases through dimension five. The discovery programs do not use those tables. Timings are partial stage sums because the first large run stopped before the final timing print. All small records were flushed. No small case timed out.

**A hard negative for composition.** Consider two independent blocks of sizes three and five. A block of size s has s−1 independent input bits required to be zero and a final equation requiring their XOR to be one. Its possible violation patterns are all odd subsets. In particular 15 different singleton pairs force 15 distinct leaves, giving a lower bound of four binary queries. Each task separately needs two or three. At depth four all 63 nonzero first questions pass the individual test. Yet no depth-four tree works. An exhaustive search over reduced equations and a separate state-partition recursion over all 64 states both reject it. Five queries suffice by sequential solution. This finite result rules out taking either the individual tests or a count of singleton outputs as a sufficient criterion. It does not prove a general direct-sum theorem.

## 5. Can recursion recover an unlisted representation?

The 128-bit tests use low-dimensional row spaces embedded in a larger ambient space. They test access to a hidden linear representation. They say little about high intrinsic dimension.

**Original diagnostics and failed run.** Two jointly recoded size-nine blocks on disjoint original variables cannot both finish at depth four. Their candidate sets have empty intersection. Identical blocks give 255 permissible first questions. The original solver halted on the identical case when an intermediate branch had slack and its ambient enumeration guard fired. No minimum-weight answer for that case is claimed. The repair tried remaining rows at slack nodes and returned a verified depth-four tree of worst-path weight 241. Its depth is optimal by V34. This special fallback is sufficient for a positive witness but incomplete for negative conclusions.

**A sign matters.** In the next constructed family each task has one common coefficient q, plus 2^d other rows. In each list the XOR of all augmented rows is (0,1), with every proper subset independent in coefficients. The two coefficient spans intersect only in the line of q. At d+1 questions both tasks are tight, so the first measurement is forced to be q. With opposite required bits exactly one task has a violation immediately and the other has a size-2^d contradiction. With matching required bits one branch leaves both independent size-2^d tasks active. No common second direction exists. We checked d=2,3,4, including the failed schedules. This is also an analytic counterexample to using the geometry of the coefficient rows without right-hand sides. These six checks took 1.39 s. A direct common-row lookup could suggest q. That limitation motivated the next experiment.

### No equation in common

The last test deliberately removes even that shortcut. Every list contains eight equations and every proper subset of the coefficient rows is independent. The two lists have disjoint coefficient sets. In ten designed records the generator starts with a binary tree, creates violations in pairs and modifies each terminal pair for the second task by adding an earlier condition known to vanish along its active branch. This preserves a joint tree. It then shuffles rows and applies 768 invertible bit additions in 128 dimensions. In 20 controls the second list instead uses a random basis of the same seven-dimensional span and its XOR, with odd total right side, conditioned on disjoint coefficients. Only the recoded equations are passed to the filtered search.

At three questions the root is tight. Each branch must have a contradiction of size at most four. The two corresponding sums must use complementary groups of four rows, since together they contradict an eight-row minimum. Their common coefficient is the proposed question. A list admits 35 balanced partitions. No admissible root can be one of its own rows, since a four-row sum equal to a single row would give a proper dependency. At subsequent nodes the same argument applies to the surviving four and then two. More formally, a branch contradiction using fewer than half together with the other branch's at-most-half contradiction would violate minimality. Thus the search needs no unrestricted ambient step on a viable prefix.

| Diagnostic | Records | Common root candidates per case | Roots with a complete depth-three tree |
|---|---:|---:|---:|
| Designed shared structure | 10 | 35 | Exactly 1 each |
| Random second basis | 20 | 5 to 13 | 0 each |

For the first record, the same linear form arose from rows **0,2,4,5** in the first list and **0,1,3,5** in the second. In each list the complementary four gave the same coefficient with the other required bit. The coefficient mask has 28 nonzero input positions. This is an example of constructing a new mathematical quantity from different information in two proofs. The solver retained it because both continuations worked, after eliminating the other 34 possibilities. The result recovers planted structure. The ten positives are variations on one construction.

The filtered code examined 1,176 candidate splits in 0.082 s across all 30 records. It enumerated successful first questions and kept one continuation per successful root. A reference scanning the original seven-dimensional coordinates without the filter agreed on all counts, taking 52.16 s of search. A stronger memoised control scanning those same seven-dimensional questions and rejecting individually impossible child states took 2.48 s and also agreed. The reference uses favourable known coordinates. Restriction to the seven-dimensional feature space is valid for depth because a tree on the full space can be restricted to a linear section of the feature map. This need not preserve coefficient cost. These timings compare implementations with different orders, caching and representations. They do not measure superiority over the best possible solver. A specialised direct method could exploit the paired generator.

### Resource boundary

Computing a shortest subset-sum table for m rows takes at most O(m·2^r) dictionary updates with augmented rank r, and up to 2^r entries, apart from mask arithmetic. Full fallback can have 2^(n−t)−1 directions after t independent queries. Cheapest representatives may take 2^t trials each. The number of affine transcript states can be very large. The fixed search enumerates subsets then Cartesian products of minimal contradictions. The input masks use up to 129 bits including the right side. One execution per comparison, no statistical generalisation. The large hidden experiment including generation and the slower reference used 52.32 s and 8,320 KiB recorded peak RSS. Other measured runs have separate logs. The two initial large feasibility tests took about 0.0023 s excluding I/O. The independent-block follow-up and growing separation checks together used 0.197 s. The experiments exclude human or model studies.

## 6. Olympiad transfer

The complete [IMO 2014 Day 1](https://www.imo-official.org/assets/documents/problems/2014/2014_eng.pdf) was selected before consulting statements. Manual attempts were hashed before opening the [official shortlist](https://www.imo-official.org/assets/documents/problems/2014/IMO2014SL.pdf). Possible prior exposure cannot be controlled. The full attempts and original wording of any uncertainties remain in attempts.md.

1. **Increasing sequence.** A single residual turns the two inequalities into a unique crossing. Its successive changes are strictly negative integers. The official A1 solution uses the same quantity. This is a direct instance of two obligations sharing one representation.
2. **Rook-free square.** The candidate proof gives floor(sqrt(n−1)). Saturating disjoint square demands leaves a column impossible to cover. The transpose construction on a square number of rows matches the official construction on PDF page 30. The frozen reduction keeps the first n rows and deletes unused columns. The official proof trims both edges and fills the gaps. The compression variant passes explicit checks through n=500.
3. **Tangency.** The complex calculation in attempts.md reduces both angle constraints to the same relation with parameters exchanged. The initial endpoint sentence was tentative. More directly, B and D are excluded by undefined angles, while S=A would give u=0 and hence d²=0 in the expanded equation, impossible. The reflected argument excludes T=A. Both points cannot be A in a nondegenerate triangle. The orientation used for the real-part equation follows because S,C,T are counterclockwise, H lies inside, and SC to SB is clockwise. The expansion and final circle identities pass symbolic checks. Official geometry on PDF pages 56–57 uses angle bisectors and ratios instead.

All three are internally supported candidate proofs. No official score, blind transfer or gain over standard methods follows. The automatically generated query trees did not solve these natural-language problems.

## 7. Context and assessment

The underlying machinery includes Gaussian elimination, parity decision trees, minimum-cost dynamic programming and subspace enumeration. [Lifting to Parity Decision Trees Via Stifling](https://arxiv.org/abs/2211.17214) gives context for parity trees on relations. [Direct Sums for Parity Decision Trees](https://arxiv.org/abs/2412.06552) studies randomised direct sums with particular hypotheses. Our independent-block test is a finite deterministic comparison. The contribution claimed here is the internal derivation and test of the specified shared-obligation criteria. No literature priority or peer review is asserted.

**Next question.** Can a representation be generated when the first-step test has slack and offers no restriction? Test plans with extra rounds and severe coefficient limits on compact high-rank inputs. Use the costs of future witnesses to eliminate expensive directions before generating their full candidate sets. Include a conventional search with matching cost bounds. A related theoretical question is whether exact composition bounds can be proved for independent blocks beyond the small exhaustive example.
