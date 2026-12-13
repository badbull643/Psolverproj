# Shape of a Problem · V82: which question to ask next, and a first join of the two halves

13 December 2026 · Frozen protocol for the selection test: [PROTOCOL.md](PROTOCOL.md) · The join is exploratory

## 1 · Which question to ask next (frozen)

V79b's families, fresh seeds, 30 instances each. The engine certifies what it can, then asks questions one at a time until every question is settled. The figures are average questions asked with the true answers, and the worst case.

| Family | Questions still open | Random | Most-implications (V76-style) | Halving | Worst case: halving | Worst case: optimal |
|---|---|---|---|---|---|---|
| Lines | 4.0 | 2.94 | 3.07 | **2.74** | 3.04 | 3.04 |
| Boxes | 4.6 | 3.46 | 3.59 | **3.30** | 3.70 | 3.70 |
| Convex | 7.1 | 6.56 | 6.77 | **6.37** | 6.87 | 6.87 |
| Null control | 8 | 8 | 8 | 8 | 8 | 8 |

**Verdicts:**

- **H1 · halving is within 1 of optimal in the worst case: pass, and more.** It **equalled** the exact minimax optimum on every one of the 114 instances.
- **H2 · halving beats most-implications on average: pass** on all three families.
- **H3 · both beat random: half fails.** Halving beats random everywhere. **The most-implications heuristic is worse than random on all three families**, and up to 2 questions worse than optimal in the worst case. A question tied into many implications is often one whose answer is already nearly predictable, so asking it teaches little.
- **H4 · null control: pass.** With nothing linking the questions, every policy needs all 8.

**Meaning:** the right question is the one that splits the *remaining possibilities* most evenly, not the one with the most links. That only works because V79b's certificates give the exact set of remaining possibilities. The gains here are modest (0.2–0.3 questions on average) because few questions are left open. They are exact, though: halving was never beaten.

## 2 · Joining the two halves (exploratory, no new search)

The construction half (orbit languages) and the implication half meet naturally. Treat "does language L_H reach the target?" as a question. Then **containment gives free certified implications**: if H's orbits are unions of K's orbits, then L_H ⊆ L_K, so

- L_H reaching the target forces L_K to reach it;
- a *completed* search of L_K staying below the target forces L_H to stay below.

Using V81's saved language results, searching the finest open language first and skipping every language whose answer is already forced (`explore/join_demo.json`) gives:

| Instance | Languages | Symmetric optimum? | Searches, fixed order | Searches with implications |
|---|---|---|---|---|
| Grid Sidon 7 | 9 | no | 9 | **5** |
| Rectangle-free 7 | 9 | yes | 4 | **3** |
| Grid Sidon 6 | 9 | yes | 2 | **1** |
| Five others | 1–9 | – | equal | equal |

The biggest saving comes when the answer is *no*. Proving that no symmetric optimum exists took 5 searches instead of 9, because one completed search rules out every language inside it. This is the two halves working as one: certificates *between* construction questions cut the construction search.

## Limits

- The selection test uses small families with few open questions, so absolute gains are small. Halving is optimal here, which may not hold with more questions.
- The join is a demonstration on 8 instances with lattices of at most 9 languages, using saved values. It was not frozen.
