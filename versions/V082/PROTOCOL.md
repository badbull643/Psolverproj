# Shape of a Problem · V82 protocol (FROZEN): which question to ask next?

Frozen 13 December 2026, before any evaluation run. Hashes are in `PROTOCOL.sha256`.

**Setup.** V79b's families and generator, unchanged, with fresh seeds (500–529 per family): 30 instances each of lines, boxes, convex regions and the null control. The engine certifies forced answers and constraints as in V79b, then asks questions one at a time, and the hidden rule answers each.

**Policies:**

- **random:** 20 seeds, averaged;
- **degree:** the question in the most certified pairwise implications (the V76-style heuristic);
- **halving:** the question that splits the possible answer patterns most evenly;
- **optimal:** exact worst-case minimax, as the reference.

**Measured:** questions asked until every question is settled, with the true answers and in the worst case.

**Hypotheses and author's predictions:**

- **H1:** halving's worst case is within 1 of optimal on every instance. *Predicted: holds.*
- **H2:** halving beats degree on average (true answers), most clearly on convex regions, where higher-order constraints matter. *Predicted: holds.*
- **H3:** halving and degree both beat random on average. *Predicted: holds.*
- **H4 (null control):** every policy needs exactly as many questions as there are, since nothing links them. *Predicted: holds.*
