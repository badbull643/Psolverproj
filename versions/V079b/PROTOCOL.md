# Shape of a Problem · V79b protocol (FROZEN): discovering and certifying implications between questions

Frozen 13 December 2026, before any evaluation run. Hashes are in `PROTOCOL.sha256`. The oracles were validated beforehand: the straight-line test agreed with an independent LP on 3,000 random labelled sets.

## Question (from the V76 handover)

Without being told any order or explanation, can the engine find which answers force which others, and return each as a small, checkable certificate?

## Setup

- **Families (chosen by the user):** straight-line cuts, axis-aligned boxes and convex regions, plus a null control in which every labelling is allowed.
- **Instances:** 25 per family, deterministic seeds, on a 12 × 12 grid, with 8 labelled data points and 8 unanswered questions.

**The engine** (`code/implications.py`) finds:

- **forced answers;**
- **pairwise implications** ("q_i = a forces q_j = b");
- **minimal 3- and 4-question constraints** not explained by smaller ones.

Each comes with the **smallest data subset** that, together with the question labels, no rule in the family fits. Certificates are checked with exact integer geometry.

**Baselines:**

- **(i) Full-data checks:** the same verdicts, with the whole data set as the "certificate".
- **(ii) One fitted rule:** commit to a single simple rule consistent with the data, and predict every question. For boxes this is the bounding box of the positives; for convex regions, the hull of the positives; for lines, the nearest centroid.

## Hypotheses (pre-registered, with the author's predictions)

| | Hypothesis | Prediction |
|---|---|---|
| **H1 · certificate size** | Every certificate uses at most (bound − number of question labels) data points. The bounds are: lines 4 (Kirchberger), boxes 5, convex 4 (Carathéodory) | **Holds always** (it is a theorem; the test checks the implementation) |
| **H2 · null control** | No forced answer, implication or higher-order constraint is reported | **Holds** |
| **H3 · pairwise is not always enough** | For some instances, the patterns allowed by forced and pairwise constraints exceed the true feasible patterns | **Holds for lines and convex regions; less often for boxes** |
| **H4 · higher order closes the gap** | Adding the minimal 3- and 4-question constraints recovers the true feasible patterns exactly, in every instance | **Holds** (by the Helly bound, every infeasible pattern contains a small infeasible core) |
| **H5 · certified vs guessed** | The single fitted rule makes errors on questions that are not forced; the certified engine makes none, because it abstains there | **Holds:** about 20–35% errors on unforced questions |

**Out of scope:** claims of new theorems. All the bounds used are classical.
