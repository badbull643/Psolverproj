# Shape of a Problem · The real test: a problem with almost no symmetry

13 December 2026 · Research note for Daniel · Follows [GENERALITY_NOTE.md](GENERALITY_NOTE.md) · Exploratory

## The question

Every success so far came from **orbit languages**, and Finding 2 said why: they work when the best answer is highly symmetric. So the real test of the loop is a problem whose optima have essentially *no* symmetry. There the existing languages are useless by construction, and the loop has to choose a different *kind* of language from a witness.

**Problem: Golomb rulers.** Place m marks on a ruler so that all pairwise distances are distinct, as short as possible. Optimal lengths are known up to 28 marks (distributed.net confirmed orders 24 to 28, the last in 2022). They are used here **only to score results**. The engine never sees them.

## The loop, as run

Each step is a computed witness followed by a stated rule (`golomb_escalation.py`, trace in `outputs/M_golomb_witness_trace.txt`):

1. **Symmetry witness.** The interval problem has exactly 2 affine symmetries (identity and reflection). By Finding 2, orbit languages are dead here.
2. **Invariance-gap witness.** The *constraint* (no a + b = c + d) is preserved by every translation and every scaling: its coefficients (1, 1, −1, −1) sum to zero and it is homogeneous. Only the *domain* [0, L] breaks translations. The symmetry is not missing from the problem. The boundary destroys it.
3. **Rule: quotient escalation.** When the constraint's symmetry group is larger than the problem's, and the gap is caused by the domain, replace the domain by a quotient on which the constraint group acts: Z → Z_M. **Lifting lemma:** the constraint is an integer linear equation, so every violation in Z is also a violation mod M. A set that is valid in Z_M is therefore valid in Z.
4. **Size witness in the quotient.** A valid set in Z_M of size k needs k(k − 1) ≤ M − 1 (distinct non-zero differences), so the scan starts at M = m(m − 1) + 1.
5. **Languages in the quotient.** In Z_M the problem has the affine group of Z_M as symmetries, so orbit languages work again: unions of orbits of one multiplier x ↦ u·x, searched by branch and bound.
6. **Cut back.** Every multiplier image v·S of a valid modular set is valid. Take m cyclically consecutive points with the smallest span. That span is a ruler length.

None of this mentions finite fields, projective planes or difference sets. It derives the *setting* in which the classical constructions (Singer, Bose–Chowla) live, and then searches it generically.

## Results

240 s per m for each method, one cloud core. Every ruler was re-verified (all distances distinct).

| Marks m | Known optimum | Escalation (not told the answer) | Time to its best | Source of its best | Plain exhaustive search, *told the optimal length* |
|---|---|---|---|---|---|
| 8 | 34 | 35 | < 0.1 s | Z₅₇, multiplier 7 | found in < 0.1 s |
| 9 | 44 | 45 | < 0.1 s | Z₇₃, multiplier 2 | found in < 0.1 s |
| 10 | 55 | **55** ✓ | < 0.1 s | Z₉₁, multiplier 3 | found in < 0.1 s |
| 11 | 72 | **72** ✓ | 4.1 s | Z₁₃₃, multiplier 11 (12-point set, cut to 11) | found in < 0.1 s |
| 12 | 85 | **85** ✓ | < 0.1 s | Z₁₃₃, multiplier 11 | 0.3 s |
| 13 | 106 | 111 | 2.6 s | Z₁₆₈, multiplier 13 | 4.7 s |
| 14 | 127 | **127** ✓ | < 0.1 s | Z₁₈₃, multiplier 13 | 150 s |
| 15 | 151 | 155 | 65 s | Z₃₀₇, multiplier 17 (18-point set) | **not found** in 240 s |
| 16 | 177 | 179 | 48 s | Z₃₀₇, multiplier 17 (18-point set) | **not found** in 240 s |

`outputs/M_golomb_escalation.csv` holds the escalation rows and rulers, and `outputs/M_dfs_raw.txt` the baseline.

**A fairer check of the baseline.** Plain search was also given the escalation's own lengths, 155 for 15 marks and 179 for 16, where rulers are known to exist (the escalation's). It found neither in 240 s each (1.8 and 1.7 billion nodes).

**Reading.**

- **The loop chose a different kind of language, for a stated reason, and it worked.** After the symmetry witness ruled out orbit languages in the original space, the invariance-gap witness moved the problem to a space where they work again. The optimum was found exactly for 4 of 9 orders (10, 11, 12, 14). For 14 marks this took a fraction of a second, where plain search needs 150 s *even when told the answer length*.
- **The quotient language beats plain search where search gets hard.** For 15 and 16 marks, exhaustive search told the target length finds nothing in 4 minutes. The escalation, never told any length, finds rulers within 4 and 2 of optimal in about a minute.
- **It is incomplete, and the misses are informative.** The orders it misses (8, 9, 13, 15, 16) have optimal rulers that are not windows of multiplier-invariant modular Sidon sets of the sizes searched. The language cannot contain them, and no amount of search inside it will help. This is the same kind of fact as the coset language's multiple-of-7 witness, one level up.

## Pass or fail?

**Pass on the central claim, with clear limits.** The claim was that, faced with a problem where symmetry languages are useless, the loop would compute why and move to a different kind of language rather than stall. It did:

- **Witness:** symmetry is absent from the problem, but present in the constraint.
- **Rule:** quotient the domain.
- **Result:** symmetric structure appears in the quotient, and cutting back gives optimal or near-optimal rulers, beating plain search on the hard orders.

The step "constraint group larger than problem group, so take a quotient" is the new escalation type. It is general: it applies to any problem whose constraints are equations in an abelian group and whose domain is a box or interval (Sidon sets, sum-free sets, sets without arithmetic progressions, difference triangles).

**What would make it a stronger pass:**

1. **The next witness.** For the missed orders the loop should compute that the optimum is not in the language. The cheap version: after cutting, check whether the best ruler extends to a modular set. A failure is a witness to *combine* languages: seed a local search in the original space with the modular cut, an escalation from "construct" to "construct then repair".
2. **The rule as code, not prose.** Here the invariance-gap test and the quotient rule are implemented for this problem's constraint type. A general implementation would take any constraint given as linear equations and compute its invariance group automatically.
3. **A fairer baseline.** The plain search here is deliberately simple (distance bitset and a basic length bound). Specialised Golomb search (shift-register, mirror-breaking, sub-ruler bounds) is far stronger. The comparison shows what the *language change* buys over search in the original space, not that the engine beats the state of the art.

## Limits

- Known optima were used only for scoring. The baseline search was given the optimal length, which favours the baseline.
- 240 s per order on one core. The escalation scans moduli upward until time runs out (scan ranges in the CSV), so more time can only improve its numbers.
- The quotient language includes only single-multiplier orbit unions with 0 as the fixed centre. Two-generator groups and other centres were not tried.
- The rule was written with this problem in view. A blind test on a new additive problem (for example sets without 3-term progressions, or difference triangles) is the honest next check.

## Reproduce

    gcc -O3 -march=native -o golomb_dfs golomb_dfs.c
    ./golomb_dfs 14 127 240                      # baseline: m, length, seconds
    python golomb_escalation.py outputs 240      # about 36 minutes for m = 8..16
