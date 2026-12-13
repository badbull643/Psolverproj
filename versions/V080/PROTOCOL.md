# Shape of a Problem · V80 protocol (FROZEN): short blind retest with a fixed ablation design

Frozen 13 December 2026, before any evaluation run. Hashes are in `PROTOCOL.sha256`.

**Purpose.** Re-test the existing V79a registry, with **no new moves** (the stop rule), on two problems the user chose:

- rectangle-free n × n grids: sizes 10 and 13; references 34 and 52 from the literature;
- sets in 1..N with no x + y = 3z: sizes 60 and 150; references from a separate 90 s direct-search run.

**Ablation fix.** Each move gets a fixed time slot of T/5 (direct search, quotient, change of variables, orbit languages, repair), used only if it is executable. Disabling a move removes only its own slot. The trace records each stage's gain.

**Budget.** T = 30 s per run, one core, seed 0. The engine uses at most T, and less when some moves are not executable, which is conservative for the engine.

**Hypotheses.**

- **H2:** the engine beats direct search, by higher value, or by reaching the reference at least 0.1 s sooner with no loss.
- **H3:** each executable move's stage gain is above 0 at some size, which is the attribution of record.
- **H4:** disabling a move lowers the engine's value at some size.

**Author's predictions.**

- **Rectangle-free grids:** the gap is translation, scaling and negation. Quotient, orbit languages and repair are executable. The quotient should help at n = 13, where the projective-plane optimum is a modular construction; orbit languages should help too.
- **x + y = 3z:** the gap is scaling and negation. Quotient and repair are executable. The quotient should help: residue-class constructions are natural for this rule.

**Out of scope:** new moves and claims of new mathematics.
