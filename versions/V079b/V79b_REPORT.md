# Shape of a Problem · V79b: discovering and certifying implications between questions

13 December 2026 · Frozen protocol: [PROTOCOL.md](PROTOCOL.md) · The experiment proposed in the V76 handover, run at last

## Setup

**Families (chosen by the user):**

- **Straight-line cuts:** label 1 on one side of a line.
- **Axis-aligned boxes:** label 1 inside a rectangle.
- **Convex regions:** label 1 inside a convex shape.
- **Null control:** any labelling is allowed.

**Instances:** 25 per family, on a 12 × 12 grid, with 8 labelled data points and 8 unanswered questions. The engine is not told any order or structure. It finds forced answers, pairwise implications, and minimal 3- and 4-question constraints. Each comes with the smallest subset of the data that, with the question labels, no rule in the family can fit. That subset is the certificate, and a single exact test confirms it.

## Results (all 25 instances per family; under 0.5 s in total per family)

| | Lines | Boxes | Convex | Null control |
|---|---|---|---|---|
| Questions | 200 | 200 | 200 | 200 |
| Forced answers found (all correct) | 111 | 95 | 24 | **0** |
| Pairwise implications | 196 | 234 | 198 | **0** |
| 3- and 4-question constraints | 7 | 10 | 102 | **0** |
| Largest certificate (data points) | 3 | 2 | 3 | – |
| Certificates over the classical bound | **0** | **0** | **0** | – |
| Instances where pairwise links miss constraints | 6 | 5 | **16** | 0 |
| …after adding 3- and 4-question constraints | **0** | **0** | **0** | 0 |
| One fitted rule: wrong on unforced questions | 31 of 89 (35%) | 48 of 105 (46%) | 47 of 176 (27%) | 92 of 200 (46%) |

## Hypotheses

| | Verdict |
|---|---|
| **H1 · certificates within the classical bounds** (Kirchberger 4, boxes 5, Carathéodory 4) | **Pass**: 0 of 977 certificates over the bound |
| **H2 · null control certifies nothing** | **Pass**: nothing reported, nothing false |
| **H3 · pairwise is not always enough** | **Pass**: lines 6, boxes 5 and convex 16 of 25 instances needed more than pairwise links. As predicted, boxes needed it least often, though only slightly less than lines |
| **H4 · 3- and 4-question constraints close the gap** | **Pass in all 75 instances**. Boxes allow 5-point cores in principle, but none was needed here |
| **H5 · certified vs guessed** | **Pass**: every forced answer was correct (230 of 230). The engine abstains elsewhere, where one fitted rule was wrong 27–46% of the time. The line baseline (nearest centroid) was also wrong on 5 *forced* answers, a weakness of that baseline |

## Two certificates, as a person would check them

- **Lines.** Data: (10,5) is 1. Certificate: if (0,5) is 0, then (11,5) must be 1. A line with (0,5) on the 0 side and (10,5) on the 1 side puts every point further along that ray on the 1 side.
- **Convex regions, a 3-question constraint with no data at all.** (9,0) = 1, (6,0) = 1 and (8,0) = 0 is impossible, because (8,0) lies between the other two. No pair of these questions shows it; only the three together do. This is exactly the kind of constraint pairwise reasoning misses, and the engine found 102 of them on convex regions.

## What this means for the project

1. **The other half of the core idea works on blind families.** Relations *between* questions can be discovered without being told the order, and each comes with a tiny proof (at most 3 data points here) that a person can check by drawing.
2. **The classical bounds act as a guarantee the engine can use.** Because the family's Helly-type number is known in advance, the search for certificates is small and complete. The V77 design note predicted this, and V79b confirms it on families chosen by the user.
3. **Pairwise chains, which the V76 cases suggested, are not the general structure.** Convex regions needed 3-question constraints in 16 of 25 instances. A general engine must look for constraints up to the family's bound, not only between pairs.
4. **Certified abstention beats confident guessing.** The certificates were never wrong. A single fitted rule was wrong on about a third of the questions the data did not settle.

## Limits

- Small grids, 8 data points and 8 questions, and classical families whose bounds are theorems. H1 checks the implementation, not new mathematics.
- The certificate search is exhaustive over small subsets. It is cheap here, but it grows quickly with more data.
- The fitted-rule baselines are simple. A better fit would err less often, but still without any certificate.
- The question of *which question to ask next*, the V76 selection question, was not tested here.
