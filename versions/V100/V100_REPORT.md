# V100 · Levels of abstraction: bridges as objects, family-free certificates, rival explanations and a library

**13 December 2026** · Design frozen before the fresh run (`code/laws_v100.py`; hash and every pre-freeze fix in `code/FROZEN_SHA256.txt`). Theory is in [THEORY_V100.md](THEORY_V100.md); the literature audit is in [AUDIT_V100.md](AUDIT_V100.md).

## Where it comes from

The collaborator's proposal: apply the framework to higher and higher abstractions, treating them (relations, maps, isomorphisms) as objects the operations can work with. It is repeated using the necessary-information idea.

The read-through found the proposal already planned:
- **reification** as "the crucial generative operation" (origins V26 §6);
- **bridges** with lift and return, and "applying the framework to the choice of bridge is the next level of reasoning" (V23 review);
- **a certificate that a whole next level cannot help** (V27);
- **recursively applied learned operations**, which beat fixed reuse 125 to 85 (V54).

It had never been built. V100 builds it in law discovery, together with every item the read-through flagged as missed.

## What was built

| Item from the read-through | In V100 |
|---|---|
| Four kinds of failure; certify lost information | **Lost-information certificate.** It moves the raw variables while keeping every group fixed. If y′ changes, no operation on the reduced description can work, and the engine returns to the raw variables. |
| A level above, only on a certificate, with a stop rule | **Thomsen certificate**, which is family-free. One violated configuration proves that *no* change of variables of the form F(g(a)+h(b)) exists on the domain, so the bridge level is skipped. |
| Level-2 objects are bridges with lift and return | **Bridge φ.** The lift is checked on 24 + 8 rectangles. The return requires φ strictly monotone (invertible). The inputs are handled by maps ψ_g found on oracle slices. |
| Construct from the witness, not by enumerate-then-filter | φ is fitted directly to the failing separability rectangles, the equations it must satisfy. |
| Reification: a built object becomes material for operations | **The bridge just built is offered first as an input map ψ.** |
| Joint lifts (separate lifts do not make a joint one) | The assembled model is re-checked on all training rows and on fresh oracle points that move several groups at once. |
| Rival explanations (V77 proposal) | After any recovery the engine scans for 3 s for other fits. If any disagrees on the query inputs, it abstains. |
| Reuse (the second half of the research question) | A **library** of accepted maps and compositions, offered first on later laws. The arm `v100nolib` empties it for every law. |
| V99 grammar flaw | The (1+w)^b outer form keeps its sign. |
| Literature audit | `AUDIT_V100.md`. AI Feynman overlaps heavily, so no novelty is claimed for the components. |

## Results (30 s per law, extrapolation scoring as V96b–V99)

| Set | V99 | **V100** | V100 without library |
|---|---|---|---|
| **Fresh holdout:** 20 Feynman laws never used before (seed 100) | 12 | **12** | 11 |
| Exposed: the 10 failures of V98/V99 | – | **1** (velocity addition) | – |
| Lost-information controls (2 mislabelled + 2 correct) | – | **4 / 4** correct | – |

- **No gain on the fresh holdout.** Every fresh recovery in every arm came from level 1, the same as in V99.
- **The arms differ by one law each way, and this is noise:**
  - III_14_14: V99 yes, V100 no;
  - III_15_12: V100 yes, V99 no;
  - V100 without the library: neither.

  Level 1 is identical code in all three arms. The run order of the random stream and time-limited fitting decide these borderline laws. The library was empty throughout the fresh run, so it cannot explain the difference either. **Run-to-run noise is about ±1 law.**
- **Recovered formulas:** `replay.py` re-checks all 41 recovered formulas exactly on new points outside the training range, with the standard library only. That includes the level-2 bridge, through its numerical inverse.

### Velocity addition is recovered at level 2: the first law no earlier engine found

It defeated V96–V99. The level-1 certificate said it was non-separable, and the Thomsen certificate said a bridge was possible. The engine then built:
- **φ(y′) = log|1 − 1/y′|**, constructed from the witness rectangles;
- **input maps:** ψ₀ = c·log|1 + 1/u|, a composition the engine fitted, and **ψ₁ = φ itself**, the object just built and reused on the input side.

The model is exact outside the training range, with extrapolation error 6 × 10⁻¹³. The reused object is the reification point made concrete: what one operation builds becomes an object that other operations use.

### Certificates, checked independently

| Certificate | Fired | Verification |
|---|---|---|
| Lost information | 2 of 2 mislabelled controls, **0 false alarms** in 32 other laws | Both controls then recovered from the raw variables |
| Thomsen "no bridge exists" | 5 fresh and 4 exposed laws | **20 of 22 verdicts agree** with an independent 50-digit web-curvature computation from the true formulas. The two differences (distance formula, sinc² law) are *local* quasi-sums with no *global* bridge. The certificate is right about the global question (traced explicitly on the distance law). |
| Thomsen "bridge possible" | 11 pairs | All 11 confirmed by curvature |

**Five fresh failures that V99 called only "out of time" are now proved to be beyond the bridge level.** The engine knows a whole level cannot help them, before trying it.

### Failure anatomy on the fresh set (8 failures)

| Kind | Laws |
|---|---|
| Bridge level certified useless (Thomsen); composition unfinished | I_37_4, I_6_2, I_6_2b, test_13, test_17 |
| Right bridge found (φ = y²; 45 equivalent forms passed), but the one-group slices could not be measured inside the training box | III_10_19 |
| Bridge found, input maps out of time | test_6 |
| Level 1 out of time (noise, see above) | III_14_14 |

### Exploratory, after the frozen run: 120 s on the 4 exposed laws where Thomsen passed but nothing was found

This separates cost from vocabulary:

| Law | 30 s | 120 s | Reading |
|---|---|---|---|
| II_11_27 | the bridge stage used the time | **recovered** (composition) | **Cost.** At 30 s the bridge budget starved the composition that had solved it in the smoke test. |
| test_8 | bridge found = **the library object from velocity addition** | input map log(1 − cos θ) still not reached | **Cost** at the input-map level. The library object was reused correctly. |
| I_16_6 (velocity addition in PMLB variables) | – | whole φ family tried, none fits | **Vocabulary or fitting.** The needed map is artanh in these coordinates; the stored φ was in different coordinates and did not transfer. |
| test_10 | – | whole φ family tried, none fits | **Vocabulary.** The needed map is log|cot(y/2)|, outside the family, as predicted before the run. |

### Library and reuse

- **Fresh set:** no new object was created, because no bridge or composition succeeded. So reuse could not be measured there, and the "without library" arm is the same mechanism as V100.
- **Exposed set:**
  - velocity addition stored its φ and ψ;
  - test_8 then **reused the φ as its bridge** (it passed the lift on test_8's own rectangles);
  - I_16_6 could not reuse it, because the same physics in other coordinates needs a transported object.
- **Object reuse: 1 partial use, 0 completed recoveries.** The transport failure on I_16_6 is the most informative result here. An object found in one representation needs a bridge *between representations* before it can be reused. That is the next level up, exactly as the proposal anticipates.

### Rival explanations

There were 11 rival scans on fresh recoveries. One law had a second explanation, and the two agreed on every query input. **There were 0 abstentions**, so the abstention rule was never tested on a disagreement in this run.

### Cost

- **Oracle queries on the fresh set: 12,473 for V100 against 954 for V99**, 13 times more. The Thomsen root-finding, the rectangles and the slices are expensive in measurements.
- Wall time was the same (30 s cap).

## What this says

1. **The proposal works where it applies.** A certificate says a level could help. The engine constructs a level-2 object from the witness, reuses that object within the problem, and gets an exact law no earlier version could find.
2. **The bigger change is knowing where it doesn't apply.** The Thomsen certificate, independently verified, proves for 9 laws that the whole bridge level is useless, so the engine stops instead of searching. This is V27's "an entire next level cannot help", now executable and checked.
3. **No improvement in the fresh-holdout score.** 12 of 20 for every arm. The fresh failures are either certified beyond the bridge level or limited by cost or measurement access, and the 30 s budget hides the level-2 work.
4. **Reuse requires transport.** The same physics in different coordinates did not reuse the found object. Climbing one more level, to maps between representations, is the natural next rung, and the I_16_6 case is a concrete target.

## Everything from the read-through, and its status

| Item | Status |
|---|---|
| Bridges with lift and return | **Done** |
| Lost-information certificate | **Done**; controls pass |
| Construction from the witness | **Done** for bridges. V99 compositions still enumerate then filter. |
| Rival explanations and abstention | **Done**; not yet exercised on a disagreement |
| Library, with object and procedure reuse separated | **Done**; 1 partial object reuse, transport failure found |
| Stop rule for climbing | **Done** (Thomsen); verified 20 of 22, with the 2 differences explained |
| Joint lift checks | **Done**; 0 rejections in the frozen runs (they fired during development) |
| Literature audit | **Done**; AI Feynman is the obvious baseline, **not yet run** |
| Cost theorem linking a witness to the price of the next rung | **Open** |
| Fourier/Walsh interaction profiles | **Partial:** a per-law profile (additive, multiplicative, quasi-sum, none) is recorded. Residual-equivalence tools are unused. |
| Exact (rational) certificates | **Open.** V100's certificates are numerical. |
| Polymorphisms as level-2 objects for the combinatorial engines | **Open**; proposed in the audit |
| Olympiad transfer | **Due** (last was V97). Suggested for V101. |
| Qwen | Paused |
| Human pilot | With Daniel |
| Positive-upper-slack conjecture | Open register |

## Credit

Following the notes: the necessary-information idea, the elementary-operations proposal and the divisibility example are the researcher's (Daniel's). The abstraction-levels proposal behind V100 came from the collaborator in this session.

## Deviations, logged

- **Nine pre-freeze development fixes,** all found on exposed or control cases and listed with the hash.
- **The exploratory 120 s run** was added after the frozen results and is labelled.
- **The bridge parameters in the replay were re-derived with the frozen code and seeds,** because the run log stored only a description. The re-derived bridge matches the logged one.
- **The exposed laws motivated the design.** Only the fresh set is a clean test, and on it V100 adds certificates, not recoveries.

## Files

- `code/`: `laws_v100.py`, `explore_120.py`, `FROZEN_SHA256.txt`.
- `results/`: per-law rows, logs, libraries, `thomsen_vs_curvature.json` and `v100_recovered_formulas.json`.
- `replay.py`: standard library only.
