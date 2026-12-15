# Beyond V191 — inference schemas with open proofs

V191 brings typed inference programs and checked, parameterized
cross-task method proposals into the G1 agenda. It separates proposed
methods from valid proof instances and keeps the method library free of
concrete problem answers. But a method currently generalizes a mostly
linear typed rule sequence and some layout expression shapes. The
primitive semantic laws, sort edges, search costs and internal candidate
generators are still authored.

The next major step is to let the engine discover proof **schemas**, not
just paths through a hand-specified sort graph.

1. Treat a schema as a proof DAG with typed universally quantified holes,
   premises, explicit denotation relations and a replay checker.
   Anti-unify checked derivations modulo variable renaming, preserving
   repeated-hole equality and required premises. Retain open obligations.
2. Make representation equivalence a first-class proof. A rewrite,
   change of coordinates, symmetry quotient, contraction or recurrence
   is usable only with checked transport of its solution denotation.
   Candidate proposal may be broad; the trusted contract stays narrow.
3. Explore generated invariants and induction schemas. Search expressions
   for a base identity and a general transition law; prove both with a
   checker rather than accept repeated empirical agreement. Share those
   verified lemmas across goals and across domains.
4. Expose remaining sequential parameter searches as independently
   suspendable obligations, with cost accounting for algebra kernels.
   Generalize algebraic witness construction beyond two dimensions,
   symmetry and cycle closure beyond linear forests, and graph
   contraction beyond selected frontier layouts, as experiments in
   schema composition rather than more mandatory problem routes.
5. Maintain three evaluation arms (earlier frozen baseline, open schema
   search with empty memory, frozen learned schemas). Use independent
   source problems and test unfamiliar compositions, budgets, dimensions
   and denotations. Report cost distributions, false claims, replay
   failures, and the effect of learned proposals separately from
   the effect of authored primitive laws.

The key target is a unified representation and inference search that
constructs checked methods not designed as full solutions by the
researcher. A higher regression score alone does not establish that.
Keep checker trust explicit and avoid rewarding unverified answers.
