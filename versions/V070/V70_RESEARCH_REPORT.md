# Shape of a Problem · V70
## Ask what the answer must depend on

12 December 2026 · Internal research checkpoint

**The most useful question in this experiment came directly from the goal.** Could two legal examples agree on everything I propose to use, yet require different answers? A single such pair can eliminate a whole family of expressions before trying any of them. A further question can tell us that one input must appear twice.

[Interactive demonstration](V70_Question_Lab.html) · [Proofs](V70_THEOREMS.md) · [Protocol](PROTOCOL.md) · [Data and replay](README.md) · [Sources](SOURCES.md)

### 1 · From a desired relation to a small search

The researcher proposed starting with a divides b and b divides c, looking for the necessary link between a and c, then trying a few elementary operations. The definition turns that link into a precise request.

> Given integers x and y with b = ax and c = by, find an integer k with c = ak.

Try changing x while keeping y and a fixed. When a and y are nonzero, k must change. A proposal using y alone cannot work. A second example forces information about y. With only the two premise witnesses available and two inputs allowed, four candidates remain up to commutativity.

| Candidate | Test with a = 2, x = 2, y = 3 |
|---|---|
| x + y | 5 fails |
| x − y | −1 fails |
| y − x | 1 fails |
| xy | 6 survives |

The example screens candidates. The proof is c = (ax)y = a(xy), and xy is an integer. It still works for a = 0. The engine used a different numerical example, found the product on its fourth final probe and verified the identity exactly.

We supplied the mathematical translation to equations, the observable quantities and the elementary operations. The engine received no transitivity lemma, winning operation or expression. It did receive the premise substitutions in the input equations. This tests a step of discovery after formalisation.

A common middle object alone is insufficient. If x divides both b and c, b need not divide c. The six false controls all produced concrete counterexamples. In one the shared divisor was 7, and 21 did not divide 35.

### 2 · What the solver actually learns

For any candidate list of inputs, group legal examples that look identical on that list. If two of them demand different witnesses, record every observation on which they differ. **Every solution must use at least one observation from that list.** This eliminates further candidates without committing to one particular representation. It leaves room for a derived quantity to carry the same information as an original variable.

In a recorded example b = v + ax and c = w + ay. The goal was to find k with bc − vw = ak. One contrast said to use x or b. Another said to use y or c. Three further contrasts constrained the choices. The engine skipped 205 of the first 220 proposed collections of inputs. It constructed

    k = vy + cx.

Substitution gives a direct proof since v(c−w) + c(b−v) = bc−vw. Different legal expressions can satisfy the same constraints. This was case congruence0. None of these experiments establishes that this classical identity is new.

### 3 · Primary arithmetic experiment

There were 55 designed presentations, including the original example, six variations of each of seven other short-witness constructions, six requiring five raw inputs and six false statements. Many are permutations of the same mathematics. The solver had six independent integer coordinates and up to eight available observations. A candidate used at most four input occurrences in a binary tree with addition, subtraction and multiplication. Search could reuse a leaf. It screened candidates on legal assignments and checked surviving expressions by polynomial expansion.

One comparator tries elementary operations directly. The stronger inverse comparator indexes possible right children by value, then computes what the other side must equal for each proposed final operation. We added the same necessary-information check to both. The table isolates the **43 solvable within-budget cases**, including the researcher's example.

| Method | Solved by 128 final attempts | Final attempts to solve all 43 | First run, ms |
|---|---:|---:|---:|
| Direct enumeration | 18 | 1,592,632 | 317.37 |
| Enumeration with necessary information | 21 | 273,982 | 67.52 |
| Inverse lookup | 18 | 143,888 | 112.18 |
| Inverse lookup with necessary information | **24** | **21,606** | **35.96** |

A direct candidate evaluation and an inverse lookup have different costs. The main comparison is within the last two rows. The information check cut final probes by **85.0%**. It also cut the number of intermediate expressions generated from 83,936 to 26,652. On those 43 tasks it rejected 6,136 of 6,859 proposed input multisets before expression construction. The 128-attempt measure counts final probes only. Timings include the screening, intermediate generation, index construction and proof checks.

Including all 55 cases, the respective inverse searches made 177,692 and 21,606 final probes in 130.73 and 37.55 ms. Diagnosis in the latter used 4,810 row probes, 12,879 checks of stored requirements and 8.83 ms of filtering in addition to 1.41 ms for initial tests. Five essential multipliers made the four-leaf limit impossible on the six wider cases. No arithmetic search was needed after those diagnoses. A small task can go the other way. On six affine differences inverse search took 0.79 ms and guided inverse search took 1.39 ms.

**Conventional algebra wins the unrestricted task.** Exact polynomial division returned checked polynomial answers in all 49 true cases, including the six longer ones. Its first-run total was 2.02 ms for all 55. Division was allowed to return expanded polynomials in the free variables. The bounded search had to build a small expression using the specified observations. A missing integer polynomial quotient alone would not refute every pointwise divisibility statement. The six negative results have direct witnesses.

### 4 · An input can be necessary more than once

The primary search still spent 15,912 of its 21,606 guided inverse probes on six cases of the form

    b = ax,  e = ay,  ak = (b−e)(x−y).

Knowing that x and y matter does not tell us whether one occurrence of each is enough. We tried changing x by one, twice. For example, with y = 3, the required k takes values 1, 0, 1 as x runs from 2 to 4. The successive changes are −1 and +1. No expression linear in x can do this. Repeating for y establishes a second requirement.

In this example every available leaf carries at most one degree in just one of x and y. Two uses of each type are necessary. The engine found (x−y)(x−y), achieving the four-leaf minimum. With a precomputed square or a shared intermediate the cost would change. The proof note gives the general bound, a rule for rejecting candidate final operations, and a counterexample where the chosen lines hide a genuine dependence.

After scoring the primary trial, we froze a second experiment. It kept the 55 exposed tasks and added 24 designed variations covering powers, differences of products, precomputed squares, cancellations and zero slopes. Twenty of these new cases have short solutions. Four need six leaves. Every bounded arm agreed on success or exhaustion.

| Inverse method | Six repeats | All 55 exposed | 24 further cases | Median ms on 24 |
|---|---:|---:|---:|---:|
| No filter | 40,412 | 177,692 | 61,326 | 49.39 |
| Input contrasts | 15,912 | 21,606 | 6,942 | 12.37 |
| Add degree requirements | 1,104 | 6,798 | 278 | 6.09 |
| Also constrain the final operation | 588 | 6,282 | 215 | 6.23 |
| Exact symbolic degrees and final-operation check | same probes | 6,282 | 215 | 6.12 |

The three workload columns count final probes. The last comparator was added after seeing the results. Using exact symbolic degrees instead of the sample and contrast filters produced identical probe counts case by case across the 79 presentations. This is evidence that small tests sometimes recover familiar algebraic restrictions. It is also a warning about the limits of the result. The final operation check saved probes without improving median elapsed time. Polynomial division took 0.67 ms on the 24 when expanded output was acceptable.

### 5 · Back to the nine V69 mistakes

The balanced learner had produced a unique wrong answer on nine single-exception controls. Replaying its paid evidence revealed two distinct causes. The first replay implementation assumed all the answers were negative. An assertion exposed the mistake. The corrected result below uses the recorded prefixes and a declared expanded class allowing the old prediction, no merge or a single merged pair.

| Evidence already obtained | Cases | Additional comparisons to identify the actual exception |
|---|---:|---|
| One merge seen and generalised to all its translates | 3 | 1, 1, 1 |
| No merge seen | 6 | 60, 21, 403, 355, 511, 854 |

For the first three, checking just one other predicted merge showed that the explanation was wrong. For the other six, the location was still unknown. We used the first unasked pair in order, with no access to the hidden location. These counts are observations under that order. Certifying a clean case against isolated exceptions would require all remaining pairs.

Across the nine replays the prefix cost was 290 answers, followed by 2,207 more. Both inherited builders reconstructed all nine groupings from the corrected predictions. The preservation builder tried 37,328 gates and spent 32.68 ms building and checking. Conventional quadratic expansion tried 61 and spent 12.27 ms. This is a repair under an explicitly widened model on exposed data.

### 6 · Can the same idea select a paid question?

In a fresh simulated experiment we asked whether an apparently clean grouping concealed a pattern of exceptional matches. We used binary cubes with 8, 16 or 32 points, two relabellings, known or unknown directions, and two classes of permitted alternatives. The smaller class allowed parallel mergers on a hyperplane. The larger also allowed single pairs and three parallel pairs. The latter cannot be represented by the V69 single layer of gates. This yielded 72 related tests.

The proposed rule picks a small competing explanation still consistent with the answers and asks for the best split among the questions on which it disagrees with the current conjecture. All catalogue methods shared the same allowed alternatives. A separate unrestricted comparison assumed only that the answer was an equivalence relation.

| Method | Identified by 12 | By 64 | Answers through completion | Policy ms |
|---|---:|---:|---:|---:|
| First informative | 41 | 62 | 3,162 | 21.46 |
| Algebraic basis first | 32 | 63 | 3,267 | 11.69 |
| Random informative | 42 | 62 | 3,392 | 15.89 |
| Balanced search | 41 | 62 | 3,178 | 529.75 |
| Small competing explanation | 32 | 60 | 3,064 | 17.79 |
| Unrestricted closure | 0 | 24 | 13,260 | 13.68 |
| Full scan | 0 | 24 | 15,456 | 14.90 |

The proposed rule used fewer total answers on these instances but found fewer answers at both early budgets. On the 48 cases containing exceptions it exposed a merge by question 12 in only 24 cases, versus 36 for first informative, balanced and random. **Do not promote this as the default ordering.** The small aggregate advantage is sensitive to the ordering of a few expensive cases.

All five catalogue methods incurred a shared 116.33 ms of preparation if run separately across the same 24 catalogues. The largest had 18,787 hypotheses. The policy column excludes preparation, simulated replies and scoring. For the proposed method these last two took 0.41 and 0.61 ms. Building and checking the inferred grouping cost another 60.71 ms with preservation and 23.79 ms with ordinary quadratics. The first built 60 correct expressions and abstained on 12. The second built 60 and certified impossibility in the specified language on 12. Catalogue identification and expression construction are different tasks.

**A sharper theoretical answer emerged on clean cases.** If the permitted exceptions are affine hyperplanes in s possible directions on a d-dimensional binary cube, every procedure asking only unresolved questions takes exactly sd comparisons to certify clean. Allow isolated exceptions too and the answer becomes s times half the number of points. All five catalogue policies used the same 1,840 comparisons across 24 clean cases. Knowing which alternatives remain can change costs drastically even when choosing between eligible questions has no effect.

### 7 · Decision and limits

Retain the researcher's ordering of work. Write down what a witness must accomplish, find legal variations that force it to change, infer constraints on its inputs or operations, enumerate within those constraints and check the result. A positive contrast supplies a safe restriction. Silence from a small test does not establish irrelevance.

The experiment uses prepared equations, related finite families and an explicit operation vocabulary. Repetitions and variations are not independent evidence of broad transfer. It shows a reduction in a bounded search and a separate limitation on question choice. We have no evidence here that the engine can autonomously formalise raw problems, choose the correct language, or beat specialist algebra in general.

The next informative test is a different domain where the required object can have many valid witnesses. The general statement in the proof note predicts a failure of pair comparisons there. Keep the previous stop rules, Qwen pause and separate human pilot. See the [handover](CONTINUE_FROM_V70.md) for transfer and evaluation.

### Checks

An independent evaluation routine verified 550 returned expressions by interpolation grids across 2,484 task-grid points and checked 988 recorded contrasts. It checked the 44,779 fresh paid replies across 504 runs, 223 recorded pairs of possible answers on budget exits, 24 direct contradiction controls, and all nine replay cases. The checks were internal. The [correction log](ERRATA.md) and initial source files are retained. The original guide is unchanged.
