# Difference and intermediate goals | frozen exploratory design

Use the CP85 B arena from badbull643/Psolverproj revision 438b8a2. Standalone
research experiment. No existing solver changes. Daniel proposed structural
comparison. Codex supplied all cases, laws, cost conventions and search rules.
Given a ground term and an output pattern, find an equality path with a
consistent witness. A supplied equation may rewrite either way at any depth
under congruence. Rule variables begin with ? and occur on both sides.
Goal variables are existential holes with consistent repeated occurrences.
No cancellation, injectivity or transitivity of divisibility supplied.
The human encoding expands divisibility to integer witness equations.
The sole general mathematical law for that case is associativity.
The checker assumes the premises and trusted laws.

Compare breadth-first, strict decrease, smallest gap first with no pruning,
and the same priority with every third expansion taken from the oldest queue.
Measure a gap by the total tree sizes of both sides at first mismatches.
Matching a hole is free unless an earlier occurrence disagrees. Stop at
64 distinct popped states including the goal. Also count attempted rule
matches. Neither counter represents full CPU cost.

Six hand cases and 40 synthetic instances per family. Direct component
replacement, forced enlargement before reduction, and mixtures. Distractors
are local equalities. Cases have guaranteed paths, a deliberate stress
test of search order. These results do not estimate performance on real
mathematics. Audit each found derivation in a separate list interpreter.
Keep every miss. Unresolved does not entail false.
