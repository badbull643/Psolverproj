# V185 mathematical invariant: residual identity is sufficient information

Let a literal finite query have independent product coordinates
D_1 × ... × D_n. A set, permutation or constrained function can be
represented in this form plus an exact validity predicate V. Let P be the
stated predicate and S the literal scalar score if any. For a prefix a,
write C_a = simplify((V ∧ P)[a]) and S_a = simplify(S[a]). Every rewrite
used in this path must preserve the value on all well-defined suffixes;
unsupported partial operations are rejected, not presumed false.

**Sufficiency proposition.** If two prefixes of the same length have
identical residual predicate and score trees, then their continuation
semantics are identical on the common suffix product. This holds
without symmetry, linearity, a predefined summary, or a chosen class
of mathematical techniques.

Proof: substitution into structurally identical expression trees produces
identical trees. Evaluation is a function of the tree and remaining
assignment. The two predicates and, whenever feasible, the two scores
therefore agree on each suffix. Their completion counts, existence,
universal truth, objective extrema and total scores agree. For a query
with no score, the predicate alone suffices. A universal query reduces
to existence of a counterexample. An empty completion set is not an
extremum. At any state where the predicate and score are constants,
the entire suffix may be reduced using the product cardinality.
Induction from the leaves gives the exact recurrence: add completion
counts/total scores, take min/max of feasible child results, or take
disjunction for existence. Memoizing equal residual identities preserves
the recurrence; counting must still include every incoming transition's
multiplicity. This is how the new kernel constructs a sufficient
state representation without specifying its width in advance.

**Limits.** Structural identity is sufficient but not necessary: two
different expressions may have equal semantics. The method can grow
exponentially when no residuals merge. It does not settle arbitrary
infinite or undecidable problems or prove equivalence of all algebraic
forms. Integer arithmetic bit complexity, Python object overhead, and
host memory are not represented exactly by the counted event metric.
The actual code implements a subset of the inherited term semantics;
unsupported cases defer to other checked capabilities. Proof replay is
deterministic recomputation of a certificate, not a short general theorem
or external formal proof. We make no originality claim against
decision diagrams, dynamic programming, symbolic partial evaluation,
residual equivalence, or related work; these are inherited ideas
combined in Psolver's literal-language autonomous construction path.

## Research implication
The engine should be judged by whether it can discover sufficient
information for the task under a global budget, not by whether it fits
a predefined number of features. Additional mathematical constructions
can supply alternative residual representations, but each must retain
the original obligation and be checked. This establishes a reusable
criterion for future representation discovery.
