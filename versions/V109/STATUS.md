# V109 · naming anything; necessary information as the source of named ideas (not frozen)

**14 December 2026 · Claude.** Built at Daniel's request: anything can be named, and the necessary-information idea
(his; V17–V27) drives what gets named. Testing was limited to the 10-problem check.

## Naming anything (`psolve/concepts.py: name_anything`, `terms.named`)
- **Every kind of thing is named the same way.** Objects, quantities, conditions, processes, procedures, summaries,
  invariants and failures all become library entries (`level: name`) with: kind, type, definition, origin,
  evidence, uses, and a compression score (facts accounted for minus size).
- **Processes are named from the type of the objects:**
  - swap two entries, rotate (permutations and sequences);
  - change one entry (sequences);
  - recolour one point (functions and colourings);
  - add, remove or exchange one element (sets).
  Named processes are moves that can be applied to objects.
- **Procedures** found in the engine's traces are entered in the same registry.
- **Encodings can name any sub-term:** `named("cover", term)`. Evaluation ignores the label, and the engine records it.

## Necessary information
- **Sufficient summaries.** A quantity is sufficient iff the per-object answer (valid or not, and the score) is
  constant on each of its fibres, on all objects of the small cases. This is an exact test. Quantities come from a
  grammar: a part of the object (the set; the points of one value; fixed points, exceedances or inversions; the
  positions of a symbol), optionally restricted by a coordinate residue, then counted or summed, optionally mod 2 or
  3. Pairs are tried when no single quantity works.
  - When none works, the least ambiguity count is reported as the certificate of insufficiency.
  - Example: on O03 (derangements) "the number of fixed points" is found sufficient: 15 fibres over 864 objects.
- **Indispensable conditions.** Each top-level conjunct is dropped in turn; it is indispensable iff a small-case
  answer changes. The result holds at those sizes only. On O06 the "no zero digit" conditions are redundant at totals
  2 to 4, where no number has a zero digit, and the report says "redundant there".
- **Invariants and monovariants of named processes.** A quantity is named when a process never changes it (or never
  decreases it) on valid samples. Quantities that the move preserves on arbitrary objects are skipped, because those
  are properties of the move, not of the problem.
- **Applied to the engine itself.** Each run records which of its steps supported the kept answer. A sole supporter is
  marked indispensable for that answer. Steps that ran without supporting it are counted in the operation record.

## Test (10 problems, 60 s each)
- **10/10.** The concept stage takes at most 6% of the budget (capped at 20 s).
- **What was found:**
  - O02: the ambiguity certificate: no summary in the grammar is sufficient, least ambiguity 2 for "number of red cells";
  - O06: the indispensable and redundant conditions;
  - the self-record: which step was indispensable for each answer.

## Limits
- **The quantity grammar is hand-written,** and declared below. Names found by it are only as rich as the grammar.
- **Named ideas are recorded and ranked, but not yet used** to reformulate the problem (idea 1 of the earlier
  proposal).
