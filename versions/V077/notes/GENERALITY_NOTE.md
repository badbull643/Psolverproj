# Shape of a Problem · One engine, two problem families: bounds first, search last

13 December 2026 · Research note for Daniel · Follows [ESCALATION_NOTE.md](ESCALATION_NOTE.md) · Exploratory

## Direction

From here the project stops tuning small cases and asks whether the method is general. This note is the first test of that. One script, `general_escalation.py`, was written for **any Cayley graph on Z_q^d whose connection set is fixed by signed coordinate permutations**. It was then run unchanged on two unrelated families:

- **Binary error-correcting codes:** A(n, d), the largest binary code of length n and minimum distance d.
- **Strong powers of odd-cycle complements:** the Shannon-capacity problem from the earlier notes.

The only problem-specific line is the rule for when two points are compatible.

## Result

**The same code reached the known optimum in all seven cases with known values, from an empty start, within one 60-second stage each.** In the two open cases it confirmed that the best sets have almost no symmetry, which explains why symmetry methods stall there.

| Problem | Whole-graph ceiling (θ′) | Found | Known value | Stabilizer of the set found |
|---|---|---|---|---|
| Codes, n = 8, d = 3 | 25.6 | **20** | 20 | 16 |
| Codes, n = 9, d = 3 | 42.67 | **40** | 40 | 32 |
| Codes, n = 10, d = 3 | 85.33 | **72** | 72 | 16 |
| Codes, n = 10, d = 4 | 42.67 | **40** | 40 | 320 |
| Codes, n = 11, d = 4 | 85.33 | **72** | 72 | 16 |
| C̄₇, d = 4 | 19.82 | **17** | 17 | 8 |
| C̄₉, d = 4 | 18.15 | **16** | 16 | 4 |
| C̄₇, d = 5 (start 35) | 41.81 | 35 | open | **7** |
| C̄₉, d = 5 (start 32) | 37.47 | 32 | open | **8** |

Known code values: A(8,3) = A(9,4) = 20, A(9,3) = A(10,4) = 40, A(10,3) = A(11,4) = 72 (Brouwer's tables; the 72 is from Östergård, Baicheva and Kolev, 1999). Every set was re-verified pair by pair. `outputs/H_summary.csv` holds this table and `outputs/H_set_*.txt` the sets.

A(10,3) = 72 took a dedicated exhaustive classification in 1999. Here, the generic engine *found* a 72-word code in a minute. It did not prove optimality: the gap to the ceiling (85) is left open, as it is for every case above.

## What the engine does

1. **Whole-graph ceiling.** θ′ of the Cayley graph as a linear programme over the classes of the signed-permutation group (56 variables for C̄₇ in five dimensions). For codes this is exactly the Delsarte LP bound. For odd cycles it reproduces θ(C̄_q)^d. It runs in well under a second.
2. **Languages:** unions of orbits of a group H. For each candidate H the engine works from cheap to expensive:
   - **Size witness:** can the orbit sizes reach anything above the incumbent? (A subset-sum bit-set.)
   - **Proved language ceiling (new):** the weighted θ′ of the orbit compatibility graph, a small SDP with one variable per orbit. Every union of H-orbits is H-invariant, so this one bound also closes *every group that contains H*.
   - **Only then a search,** seeded with the incumbent, so it can only report a larger set.
3. **Stabilizer descent (new).** Compute the symmetries of the best set S, and search languages of *subgroups of that stabilizer*. Every such language contains S, so the search can only improve. This is "break only what the witness names", applied to the best answer.

## Finding 1 · Bounds did most of the work

Across all 1,974 languages the engine looked at:

| How a language was settled | Count |
|---|---|
| Closed by the θ′ language ceiling (no search) | 960 |
| Closed by the size witness (no search) | 560 |
| Closed by exhaustive search | 84 |
| Left open (search budget reached) | 107 |
| Improved the incumbent | 17 |
| Empty, or too many orbits to bound | 246 |

**About 77% of the languages were closed by necessary information alone** (1,520 of 1,974), and only 4% needed a full search to close. This is the project's thesis in a measurable form: cheap certificates of *where the answer cannot be* do most of the work, and search goes only where they cannot reach. The ratio holds in both families. `outputs/H_stages.csv` breaks it down by problem and stage.

## Finding 2 · The open cases are symmetry-poor, and now we know it

The 35-point set for C̄₇ is fixed by only **7** of the symmetries in the family: exactly the translations that built it. Its stabilizer has only two subgroups: itself, whose language is the coset language and is closed by the size witness, and the trivial group, which has too many orbits to bound. So stabilizer descent has nowhere to go. The C̄₉ 32-point set is similar (order 8).

The optima found for codes have stabilizers of order 16 to 320. **Where the best known answer is highly symmetric, symmetry languages find it fast. Where it is symmetry-poor, they stall.** The stall in five dimensions is therefore a measured property of the incumbents, not a failure to search hard enough. A next language has to work with very little symmetry: for example, a union of two incompatible group languages, or a local repair of a symmetric set.

## Finding 3 · θ′ adds nothing over θ at the whole-graph level here

For odd-cycle powers, θ′ equals θ(C̄_q)^d to four decimals (41.81 and 37.47). So the extra non-negativity constraint gains nothing here, and the ceilings 41 and 37 stand. The restricted θ′ bounds are where the gain is, because they apply to one language at a time.

## Why this matters for generality

- **The method transferred without change.** The orbit language, size witness, language ceiling, keeping the incumbent and stabilizer descent are all defined from the group action and the compatibility rule alone.
- **The certificates are reusable objects.** "No union of H-orbits exceeds k" is a theorem about a family of languages. It holds for every supergroup of H and is independent of the search that found it. This is the V77 idea of implications between questions in concrete form: one bound answers many language-questions at once.
- **The failure diagnosis is general too.** "The incumbent's stabilizer is small" is a witness that applies to any problem with a group action. It says *which* kind of escalation is pointless.

## Next steps toward generality

1. **A third, structurally different family.** Candidates: cap-set-like problems (which need hypergraph compatibility, a real extension), Ramsey colourings, or Latin-square transversals. Each would require the compatibility rule to stop being pairwise, or the group to stop being signed permutations.
2. **Exact certificates.** The language bounds use a numerical solver with a 10⁻³ safety margin. Rounding the dual solution to rationals would make each closure an exact proof that a checker can verify independently.
3. **Learn which certificate to try first.** With per-language records across problems, the engine can learn the order of cheap tests (size witness, θ′, search) from data rather than from a fixed rule.
4. **A frozen cross-problem protocol.** Fix the problem list, budgets and baselines (the C local search, `mis_ils.c`, is ready), and report closure ratios and hit rates blind.

## Limits

- The known optima were *found*, not proved optimal. The whole-graph gaps (for example 72 against 85) remain.
- The language bounds are numerical (SCS solver at 10⁻⁶ accuracy, used with a 10⁻³ margin). They are not yet exact proofs.
- The two families share a structure: Cayley graphs on Z_q^d with signed-permutation symmetry. Real generality needs a family outside that class (step 1).
- Timings are for one cloud core with a 60-second stage cap. A stage can overrun the cap, because the cap is checked between languages.

## Reproduce

    python general_escalation.py outputs 60

This needs NumPy, SciPy and CVXPY with SCS. It reads `outputs/G_incumbent_q7_d5.txt` and `outputs/E_set_q9_d5.txt` as starting sets for the open cases, and writes `outputs/H_*`. It takes about 22 minutes.

---

## Round 2 · A third family outside the class, and exact certificates

**Question.** Does the method survive when *both* shared features are removed (pairwise compatibility and signed-permutation symmetry)? And can the language ceilings become exact proofs?

**Answer: yes to both, within these tests.**

### A · The engine for k-wise constraints (`hyper_escalation.py`)

A problem is now only three things: a point set, a list of **forbidden blocks** (a chosen set may not contain a whole block), and a **sampler of symmetries**. Graphs are the case of blocks of size 2. The third family is **cap sets in AG(n,3)**: no three points on a line, so the blocks are the lines (size 3) and the symmetries are the full affine group AGL(n,3), not signed permutations. Orbit languages carry over directly. A block inside one orbit rules that orbit out. A block spread over two or three orbits forbids choosing all of them.

Same script, same settings, 120 s per problem, empty start:

| Problem | Constraint | Symmetries | Found | Known maximum | Time to find |
|---|---|---|---|---|---|
| Caps in AG(4,3) | 3-point lines | AGL(4,3) | **20** | 20 (Pellegrino 1970) | < 0.1 s |
| Caps in AG(5,3) | 3-point lines | AGL(5,3) | **45** | 45 (Edel, Ferret, Landjev, Storme 2002) | 0.3 s |
| Caps in AG(6,3) | 3-point lines | AGL(6,3) | **112** | 112 (Potechin 2008: maximal and unique) | 9.7 s |
| Codes, n = 9, d = 3 | pairs | perm + translation | **40** | 40 | 0.9 s |
| Codes, n = 10, d = 3 | pairs | perm + translation | **72** | 72 | 0.5 s |
| C̄₇, d = 4 | pairs | signed perm + translation | **17** | 17 | 2.6 s |

Every set was re-verified against every block. `outputs/K_summary.csv` holds the table and `outputs/K_set_*.txt` the sets. The 112-cap is built from nine orbits of size 12 and one of size 4. The literature describes maximal ternary caps as exotic and very symmetric, which fits Finding 2: symmetry languages find symmetric optima quickly.

**How the 82,225 languages were settled** (all six problems; `K_summary.csv` per problem):

| Settled by | Count | Share |
|---|---|---|
| Size witness (no search) | 41,287 | 50% |
| Exact LP certificate (no search) | 7,053 | 9% |
| Exhaustive search (re-runnable) | 23,752 | 29% |
| Empty language | 9,216 | 11% |
| Left open (budget) | 895 | 1% |
| Improved the incumbent | 22 | <0.1% |

Cap sets in AG(4,3) contribute 67,160 of these languages, so the totals lean on that case. The LP used here (each orbit constraint may not be fully chosen) is weaker than θ′. It closes fewer languages than the θ′ engine, but it applies to any block size, and its bound is exact.

### B · Exact certificates (`exact_certificates.py`, `check_certificate.py`)

**k-wise engine.** The LP dual is rounded to rationals and then completed so that it is feasible *by construction*. Each orbit's shortfall is covered by its own bound x ≤ 1. The ceiling is therefore an exact rational number, valid whatever the solver did.

**θ′ engine.** A dual certificate (t, Y, N) is a rational t, a matrix Y supported on incompatible orbit pairs, and an elementwise non-negative N. They prove *every valid union has at most t points* whenever t·diag(w) − wwᵀ − Y − N is positive definite. The solver's dual is rounded to a common denominator 10⁶, and positive definiteness is checked with integer-only Bareiss elimination (Sylvester's criterion). No floating point is used in the check.

| Problem | Languages closed numerically at the known value | Certified exactly | Largest language (orbits) |
|---|---|---|---|
| Codes, n = 9, d = 3 | 155 | **155** | 100 |
| Codes, n = 10, d = 3 | 35 | **35** | 112 |
| Codes, n = 11, d = 4 | 61 | **61** | 120 |
| C̄₇, d = 4 | 33 | **33** | 112 |

**All 284 numerical closures became exact proofs.** In the four exported certificates, the certified bound lies within 3 × 10⁻⁵ of a round value (for example 50.000026). One certificate per problem is exported as JSON (`outputs/L_certificate_*.json`). `check_certificate.py` re-verifies each one in plain Python, with integers only and no libraries. All four pass. Example: for one 112-orbit language of C̄₇ in four dimensions, the certificate proves every valid union of its orbits has at most 16.879 points, so at most 16.

What a certificate does *not* cover: that the orbits and the incompatible pairs were computed correctly from the problem. That part is a short deterministic computation, which `general_escalation.py` repeats. A fully independent checker would recompute it too (next step).

### What changed in the picture

- **Three families, two symmetry types, two constraint arities, one engine.** Each of the nine problems with a known optimum was solved from an empty start, in seconds, by unions of orbits of one or two random symmetries.
- **Proof-carrying closures.** The engine's negative results are now independently checkable objects, not solver outputs. This is the "certificates before search" thesis with real certificates.
- **What generality still lacks.**
  1. A family *without* a large symmetry group: there, orbit languages are weak by Finding 2, so the escalation must move to a different kind of language. This is the real test of the loop.
  2. A checker that recomputes the orbit structure from the problem definition.
  3. A frozen cross-problem protocol.

### Limits (round 2)

- All the optima were *found*, not proved optimal. The certificates close languages, not the problems.
- The cap ceiling used for the size witness is the trivial 2N/3 (each line holds at most two points). No cap-specific bound was used.
- Times are on one cloud core with fixed seeds. Problems ran for the full 120 s after finding the optimum so that the closure statistics are comparable.

Reproduce:

    python hyper_escalation.py outputs 120          # about 12 minutes
    python exact_certificates.py outputs 150        # about 11 minutes; writes L_* and the JSON certificates
    python check_certificate.py outputs/L_certificate_oddcycle_q7_d4.json
