# V101 · The construction grammar applied to the problem's own objects

**13 December 2026** · Frozen before the fresh run (`code/laws_v101.py`; the hash and every development fix are in `code/FROZEN_SHA256.txt`). Theory is in [THEORY_V101.md](THEORY_V101.md). The literature audit from V100 still applies.

## What changed from V100

V100 fixed the *type* of level-2 object (one output map plus additive inputs) and the family it came from. V101 implements the origins plan instead:
- origins V26 §6: typed objects, construction rules, closure, obligations constraining construction, and the grammar revising itself with a bounded regress;
- the V23 review §5: a minimal executable framework built as a worklist of obligations;
- V23 (v) bridges;
- DIRECTION_AT_V65: "aim construction at a specific witness".

| Origin's requirement | V101 |
|---|---|
| Typed objects and construction rules applied recursively | Every sub-problem is a **node**: inputs, an output, training data and a measurement oracle. New nodes are produced by applying grammar verbs to the node's own objects. |
| Necessary obligations constrain construction | A transformation is generated only for a pair with a certified failure, and **accepted only if the child's certified interaction profile strictly improves** (THEORY_V101 Prop. 4). |
| Level-2 types generated, not chosen | The verbs are **Transform(output)**, **Compare(output, its own slice)**, **Combine(input, input)**, **Separate**, **Abstract** (drop irrelevant inputs), **Collect/reify** (library and derived slices become objects) and **Repeat** (recursion, depth ≤ 3). **Transform(input)** is excluded by a proved law of the operations (Prop. 1), not searched. |
| Construct from the witness | The output map is **discovered numerically** as the null vector of the witness rectangles over a spline basis, with no candidate family (Prop. 2). The vocabulary only *names* it, and the name is verified exactly (lift) and checked monotone (return). |
| Lift, return, joint compatibility | Every accepted child is re-checked against its parent on training rows and on fresh oracle points. |
| Lost information | The certificate now restarts the **whole solver** on the raw variables, not only a power-law fit. |
| Rival explanations | A re-solve that excludes the first decision, plus named alternatives at every leaf. Any rival that fits and disagrees on the query inputs triggers an abstention. |
| Library without label leakage | Objects are stored after training and fresh-oracle checks only, never test labels. Reuse is read from the stored model tree. |
| Deterministic, comparable runs | One random stream per stage; budgets in fits, not seconds (wall cap 150 s, recorded if hit); **two engine seeds**; full model trees stored. |
| Clean test | A **new fresh set**: 20 Feynman laws never used before (seed 101). |

## Results

### Fresh holdout (20 new laws)

| Engine | Recovered |
|---|---|
| V99, original code (reference) | 9 |
| V101 level 1 alone (same run, capped at 100 fits) | 3 (seed 1) / 4 (seed 2) |
| **V101 full, seed 1** | **13** |
| **V101 full, seed 2** | **14** |

- **Every recovered model tree replays exactly.** `replay.py` re-checks all 33 V101 trees, standard library only, on new points outside the training range. That includes models with Separate and Compare steps, and numerical inverses.
- **Seed difference: one law, II_24_17.** Naming it depends on the random starting points.
- **No abstentions.**
- **One wrong law in both seeds** (see Limits).

**Where the 4–5 gains over V99 come from** (per-law table in `results/`):

| Law | How V101 got it | Gain attributable to |
|---|---|---|
| I_32_17 | Bridge discovered numerically, named log(1 + k·u^p), then Separate | **Level 2 (generated Transform)** |
| I_43_16 | Lost-information certificate fired; the law was recovered on raw variables | **Lost-information certificate.** The benchmark's own units are wrong: μ_drift is listed as kg/s, which makes μqV/d come out in kg²·m·s⁻³, not m/s. The certificate caught a real data error. |
| I_41_16 (Planck) | Named with a map stored from I_39_11 | **Library reuse.** The post-run ablation without the library fails ("no name in pool"). |
| test_9, I_13_4 | Separate into one-input pieces plus naming (test_9); level 1 within budget (I_13_4 in seed 2) | Separate and the richer naming vocabulary, not level 2 |

**What the 9 or 10 "level 1.5" recoveries mean.** Most fresh successes come from Separate plus naming one-input pieces. V99 gets several of those same laws at its own level 1. The V101 level-1 stage alone is weak (3–4) because it's capped at 100 fits; the comparison "level 1 only" therefore understates level 1, so the honest comparison is with V99's 9.

### Exposed set (development and earlier failures; not a clean test)

| | Result |
|---|---|
| Velocity addition | Recovered at level 2. The bridge was discovered numerically, not chosen from a family. |
| test_8 | Recovered at level 2 by **reusing velocity addition's bridge object** |
| Lost-information controls | 4 / 4 |
| I_16_6, test_10, test_15, III_9_52, I_8_14 | Unknown: transformations tried, none verified |
| I_15_3t, test_19 | Unknown: budget |
| II_11_27 | **Wrong law** (absolute-value flaw, see Limits) |

**test_10 is a clear vocabulary case.** The bridge is discovered numerically with quality 4e-6, but its form log|cot(y/2)| has no name in the pool. The object exists; the engine can't name it.

### Cost

- **Oracle queries:** 337,431 (seed 1) and 129,525 (seed 2) on the fresh set, against roughly a thousand for V99. Thomsen root-finding, rectangles, and profiles of every child dominate.
- **Wall time:** 812 s and 686 s per seed.
- **One law hit the wall cap** (test_20, seed 1).

## What this says

1. **The construction grammar applied to the problem's own objects works.**
   - Discovering a bridge numerically from the witness and only then naming it found laws that fixed families missed (velocity addition, I_32_17).
   - Generated Combine and Compare steps solved development laws: I_6_2, which V100 had certified beyond its bridge level, and test_18.
   - Library objects were reused across laws, including a bridge transported to test_8 and the Planck law named from a stored map.
2. **The fresh gain is real but mostly not from level 2.** 13–14 against V99's 9. Of the gains, one is level 2, one is the lost-information certificate, one is library reuse, and the rest come from Separate and naming.
3. **Abstention didn't stop the known failure mode.** Both wrong laws come from the grammar's |1 + k·u^p| factor. No rival was generated that disagreed, because the rival search reuses the same flawed vocabulary.

## NOT IMPLEMENTED, or implemented only partly (complete list)

1. **The absolute value in the grammar's (1 + k·u^p) factor is not fixed** in the naming vocabulary or in level-1 templates. V100 fixed only one outer form. It caused **both wrong laws** (II_11_28 on the fresh set, II_11_27 exposed). The fix is a sign-preserving factor, which changes level 1 and must be frozen and tested anew.
2. **Rival explanations cannot catch errors shared by the whole vocabulary,** as item 1 shows. Rivals come from the same grammar, so a systematic flaw yields no disagreeing rival. Abstention never fired.
3. **No data-only arm.** Every certificate and transformation needs oracle measurements. The V98-style comparison without extra measurements was not run.
4. **Certificates are numerical,** with floating-point tolerances. None is an exact (rational) proof.
5. **No cost theorem** linking a witness to the price of the next rung.
6. **Naming is a fixed pool, not generated.** Templates, reverse maps, library objects and library∘template compositions, all to depth 2. Names that need a ratio of factors (cot) or deeper composition are out of reach (test_10, I_16_6). The *objects* are discovered; their *names* still come from a bounded vocabulary.
7. **Transformation types are generated from 7 verbs applied to node objects, but the verb set and their argument types are ours.** Merge exponents come from a fixed set of simple fractions; Compare uses the median as the reference value.
8. **The level-1 stage inside V101 is capped at 100 fits.** It is weaker than V99's time-based level 1, so "level 1 only" understates level 1. The fair external comparison is V99's 9.
9. **Measurement cost is very high** (up to 337k queries per 20 laws). No query budget was enforced, only a fit budget and a wall cap.
10. **The library ablation is post-run, on seed 1 only,** for the 4 laws that used library objects.
11. **The interaction profile is pairwise only.** It is not the full Fourier/Walsh profile from the strategy guide, and residual-equivalence tools are unused.
12. **The Thomsen test uses 3–6 configurations with fixed step sizes.** "Unknown" pairs are treated as possibly bridgeable.
13. **Only two engine seeds,** so variance is described, not estimated.
14. **The AI Feynman baseline was not run.**
15. **Polymorphisms as level-2 objects for the combinatorial engines:** not started.
16. **The olympiad transfer** (overdue) was not done.
17. **Development fixes after seeing development results:** three groups, all logged. Velocity addition and test_8 are development laws, so their success is not a clean test.

## Files

- `code/`
  - `laws_v101.py`: the engine (frozen);
  - `dev_check.py`: development driver;
  - `ablate_nolib.py`: post-run library ablation;
  - `FROZEN_SHA256.txt`: hash and development log.
- `results/`: per-law rows with full model trees and logs, libraries, `ablation_nolib_s1.json`, `v101_law_meta.json`.
- `replay.py`: standard library only.
