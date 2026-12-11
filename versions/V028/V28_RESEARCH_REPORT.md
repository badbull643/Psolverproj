# The Shape of a Problem · V28
## Deriving the relationship from the return obligation

V27 inferred which slots must refer to the same object. V28 asks what those slots need to share. In this checkpoint the endpoints are representations of local data. A proof must preserve each source observation and reject each observation compatible with a countermodel. The research question is whether the return implication can derive a useful relation without a per-case relation label.

## 1. The exact obligation

Let X be the space of original joint inputs. Let S ⊆ X be the inputs verified by the source and let B ⊆ X be the countermodels relevant to the return implication. Let z=(a,b) map each input to two local records. A bridge R on records works exactly when

    z(S) ⊆ R ⊆ (range z) ∖ z(B).

The first inclusion supplies the lift. The second supplies the return. To prove either implication on an infinite domain one needs a mathematical argument, an exhaustive oracle, or suitable hypotheses. Sample checks alone prove neither implication.

The largest admissible bridge before checking source coverage is the complement of z(B). It represents universally valid return on each observed fibre. A collision blocks every deterministic predicate on the records. If there is no collision but the strongest source-valid expression in the grammar admits a countermodel, that obstruction belongs to the grammar. These diagnostics suggest different repairs. One needs additional information in the first case and a richer expression in the second. The largest bridge can be as expensive to evaluate as the original claim. It gives a specification for invention.

## 2. Constructing a return relation by eliminating hidden data

For a modular proof suppose a left summary u allows hidden states L(u) and a right summary v allows R(v). Suppose all combinations from these sets are admissible. For a joint goal G the exact compatibility is

    C(u,v) ⇔ ∀x∈L(u) ∀y∈R(v), G(x,y).

When an original hypothesis couples the hidden states, quantify over the actual joint fibre instead. Independent quantification over a larger rectangle can unnecessarily reject a valid bridge. For example the single summary of the joint fibre {(0,0),(1,1)} suffices for x=y. Taking the two marginal supports separately and crossing them introduces (0,1).

Assume nonempty fibres and finite extrema bounds where used. Applying the formula gives several different relations.

| Original obligation | Exact derived relation under rectangular uncertainty |
|---|---|
| f(x)+g(y)=0 | Each component has a singleton value and the values sum to zero |
| f(x)≤g(y) | sup f(L(u)) ≤ inf g(R(v)) |
| f(x)+g(y)≤c | sup f(L(u)) + sup g(R(v)) ≤ c |
| Every hidden pair has some common scalar witness, with nonempty closed intervals of acceptable witnesses | Supremum of left lower bounds ≤ infimum of right upper bounds, and supremum of right lower bounds ≤ infimum of left upper bounds |

For equality, fix any right element and vary the left, then reverse the roles. For inequalities use the independent choices to approximate the suprema or infima, so attainment is unnecessary. For intervals, pairwise cross-overlap requires both lower-to-upper comparisons. If a single witness must be constructed using only u,v, all intervals within each side must be intersected too. With finite endpoints the exact criterion is the maximum of both sides’ supremal lower bounds ≤ the minimum of both sides’ infimal upper bounds. The maximum lower bound is a witness. Two left fibres admitting only 0 and only 1, with the right admitting [0,1], separate the two quantifier orders. This derives which information to retain from the requested output.

A continuous version illustrates why this can select different operations on the same functions. For integrable f,g on the same probability space, the sole goal ∫(f+g)=0 is exactly opposite means. For cancellation almost everywhere, equal and opposite means are insufficient. Take f=0 and g(t)=2t−1 on [0,1]. With square integrability, ∫(f+g)²=0 is an exact alternative test. Under independent specification of f and g, quotient each by equality almost everywhere and ask for opposites in that quotient. The mean quotient is adequate for the integral goal. Choosing the quotient is part of the proof task. The continuous calculations in this section are symbolic.

## 3. Finding relations in a fixed grammar

An admissible conjunction can contain only atoms true on every source. For each return countermodel, at least one of those atoms must reject it. This is a set-cover problem on countermodels. If a countermodel satisfies every retained atom, it certifies impossibility for all conjunctions. The test is collective. An atom that fails to reject one countermodel can still be needed for another. The same principle appears in the earlier cut and law-portfolio results. Here the unknowns include which local coordinates enter the relation and how they are compared.

The frozen test used 84 constructed comparisons. Each had the same universe of 81 underlying integer pairs, two coordinates per side, independently permuted coordinate order and seeded nuisance columns. The program was given the two sets of observed pairs. It received 56 atoms comprising the two-sided coordinate choices, sign, equality and order comparisons, and congruences. No designated atom or intended family was passed to the solver.

| Method | Certificates | Predicate evaluations | Exact subset trials | Sum of case medians |
|---|---:|---:|---:|---:|
| Eager exact cover | 60 | 381,696 | 103 | 65.86 ms |
| Source-first exact cover | 60 | 37,934 | 103 | 6.53 ms |
| Eager greedy cover | 60 | 381,696 | 0 | 65.70 ms |

Each of the five families of agreement, cancellation, order, interval inclusion and congruence gave 12 successful cases. A size-two conjunction was necessary in all 12 interval cases. On every successful case greedy matched the minimum size. Twelve disjunctions and twelve observational overlaps defeated conjunction search. Runtimes are medians of three cyclic repetitions per case, excluding data generation, output and audit. Greedy shares the eager front end. Putting the same short circuit before greedy is an immediately available conventional optimisation. The timing gap measures avoided table evaluation, not an advantage over an independently optimised baseline. The 84 comparisons are constructed, correlated diagnostics. The source and bad sets already encode the goal, making direct membership an available baseline for classification. Our output is a relation that compresses those sets within the tested grammar.

## 4. Recursing on the failed expression

A useful distinction is between a surviving bad observation and a surviving bad *signature*. If arbitrary Boolean formulas over atoms are legal, each formula factors through the truth vector of the atoms. The same fibre argument applies again. Disjoint sets of source and bad signatures are necessary and sufficient. A truth table on signatures solves this decision in time dominated by materialising the signatures. It may be a poor representation.

For an explicit expression, take a bad signature and search for a smallest subset of its bits that no source signature shares. Negate the conjunction of those signed literals. The resulting clause rejects the signature while preserving all source observations. Reuse each clause on the remaining bad signatures. Conjoining the resulting clauses proves the bridge. Each selected clause is locally minimum for its target, and the full formula can have redundant clauses or miss a global optimum.

This post hoc extension recovered all 12 disjunctions. The 12 exact overlaps gave signature collisions. Repair cost 35,675 subset trials and about 53 ms across the 24 failures in one run. It produced 91 clauses for the 12 successes. A simple formula of two equality atoms joined by OR exists in each of these examples. The algorithm often did more work and returned a more complicated object. It therefore recovered expressibility without reliably recovering the simplest mathematical form. A retrospective direct search kept only atoms false on every bad example and tried pairs joined by OR. It found a two-atom expression for all 12 disjunctions. Its advantage is specific to this chosen formula shape. Neither route learns a Boolean grammar.

The audit reimplemented atom evaluation and verified the 252 primary certificates, including 120 minimum conjunctions, and the 24 repair certificates. These are internal exact checks. The symbolic results are stated with their quantifier and domain hypotheses. None of the executable cases requires reading mathematical prose or discovering new primitive operations.

## 5. Relation to existing work and continuation

The finite solver uses ordinary predicate abstraction and set cover. Synthesising relations from positive and negative observations has close precedents in example-guided invariant synthesis. ICE additionally uses implication examples, which this experiment does not model. The purpose here is to organise the work around source, return, overlap and recursive repair. See [Garg et al., ICE](https://www.ideals.illinois.edu/items/45979/bitstreams/138387/data.pdf).

V27 could derive links between copies after fixing equality. V28 distinguishes three decisions. The return obligation determines which local summaries can be shared, their semantics determine the compatibility relation, and the grammar determines whether that relation has a practicable expression. The interval example shows why existence and a common witness must be distinguished before choosing a representation. The Boolean experiment shows that broader expressive power can leave the construction unnecessarily large.

A further checkpoint should take raw quantified goals from several mathematical domains and compare automatic elimination of hidden variables with conventional elimination and formula minimisation. This checkpoint supplies an exact target relation for those tests. It leaves general invention and reasoning amplification open. The original positive-upper-slack conjecture and earlier unresolved questions are inherited in the V27 continuation. The human pilot remains pending with the user. V26 remains the last public olympiad transfer.
