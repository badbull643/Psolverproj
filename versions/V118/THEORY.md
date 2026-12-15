# V116: conditional symbolic operations as objects

## Rule and scope
Given a universally quantified statement `forall x in D: P`, a term `t` with an admissible value in D, and a capture-avoiding substitution, the universal statement and `member(t,D)` entail `P[x:=t]`. In a nested quantifier, each later membership premise uses its domain after the preceding substitutions. This is ordinary universal elimination, not a novelty claim. A repeated elimination composes these implications; only the original statement and the membership premises remain undischarged. Proof data must never be confused with unconditional truth.

A `Procedure` stores a sequence of operation objects and arguments. Replay executes the declared rule for each step. A substitution result alone is a term, not a proved assertion. The codec is restricted to exact supported values; unsupported or opaque terms cannot be falsely reconstructed. `same` is structural comparison, not semantic equivalence. The replay checker trusts the small rule implementation (including substitution), and is not an independent proof assistant.

## V115 set reduction
When S is nonempty and a member t is proved by the source conjunct `member(t,S)`, universal instantiation using t or fresh elements assumed members of S yields necessary conditions. Cardinality and pair restrictions may safely eliminate candidates satisfying none of these conditions. All final positive candidates must satisfy the original body. The conditional derivation does not itself prove finite cardinality, the correctness of a solver's infeasibility result or the outer minimum. An empty set is dealt with by directly evaluating its original condition.

## Exact bound
For nonzero dividend X and nonzero divisor M, `X % M == 0` entails `|M| <= |X|`. For nonzero polynomials X and G=M²−X² with G of positive degree and positive leading coefficient, x strictly above both absolute-root bounds cannot have X(x)=0 and must have G(x)>0. Therefore no such integer x can satisfy the divisibility constraint. If X is identically zero this inference is invalid; abstain. If X is a constant nonzero value and M is affine nonconstant, solve `−|X| <= M <= |X|` for the maximal x directly. All coefficients are exact rationals. Fujiwara bound computed conservatively with integer ceilings of rational roots. A finite upper bound on a predicate does not make the predicate universally true on an infinite domain.

## Next theoretical issue
Apply necessary information to the operation space itself: given an obligation `Q`, a candidate representation/operation family and a counterexample, seek a constructive requirement met by all successful candidates. Keep the declared scope and cost. In a bounded family a complete obstruction may rule it out, whereas a timeout or lack of one fit only justifies escalation. V76's interval witnesses and V70's distinguishing examples are the starting point; this is not a new claimed universal construction theorem.

# V117: obligation-driven search on the symbolic representation

Let B(S,theta) be the original feasibility condition and S a subset of an integer domain with a finite lower endpoint. To make enumeration possible we pose the obligation

    find L in Z such that B(S,theta), e in S |- e <= L

where e is fresh in B, the domain, and all bound/parameter names. The condition is universally quantified over admissible S and the arbitrary e. Theta denotes the exact numeric environment; the current arithmetic bound is conditional on those values. A proof can be sound when no S exists; it does not prove existence. When S is empty the condition is vacuous and the original evaluator decides directly. When S has positive cardinality, an e-independent conclusion derived under e in S is necessary for the set.

The proof state is a graph of facts. Initially its only facts are B and e in S. The implemented rules eliminate conjunctions, remove display-only names, or specialize a universal using a separately established matching membership premise. Source and every membership premise must link to earlier facts. Each derived term is deduplicated structurally. No operation creates an arbitrary assumption; in particular arbitrary substitution is not an inference. A certificate extracts a dependency DAG for a unary comparison. Its exact arithmetic witness records the selected conjunction path and coefficients.

For the divisibility case X nonzero, modulo by M nonzero with zero remainder implies |M| <= |X|. If G=M^2-X^2 has positive degree and positive leading coefficient, choose L >= both absolute root bounds; above L, G is positive and X is nonzero, contradicting divisibility. The checker verifies each Fujiwara coefficient inequality directly using rationals, rather than re-running the limit generator. The affine rules solve the inequality exactly. An identically zero X yields no certificate. These declared arithmetic rules are not learned.

Selection is represented as an ordinary minimum over finite rows (L, length, index), whose members are the certificates found by forward search. This is not global minimum proof synthesis, because the forward search supplies the rows and deduplicates by first reached fact. Length is a tie-breaker within those rows only.

A necessity experiment removes one rule or prohibits one derived fact and runs the same obligation with a specified bound target. In a saturated closure of the restricted admitted grammar, failure to recover a certificate meeting that target establishes a dependency relative to that grammar. An alternative certificate is a constructive refutation of such necessity. Truncation, budget exhaustion or unsupported syntax cannot establish general mathematical necessity. For a concrete proposed bound, the ordinary finite evaluator searches for an original-condition witness set with a larger member. Such a set refutes that bound; failure to find one on a finite region does not establish it.

The open question is to represent action generation, proof obligations on the actions and search strategy in the engine's own language, permitting prior necessary-information and cost mechanisms to operate on the proof space. V117 supports the first experiments; it does not solve that general question.

# V118: program construction as an existential problem

Let I be a context (V117's feasibility body and arbitrary-member assumption), G a declared action grammar, and Q a return obligation. A state contains the facts established from I by a legal prefix. Each action schema defines a finite ordinary set-of query for legal operand indices. The proof kernel executes the corresponding rule and checks every linked premise. The new bounded dependent path domain enumerates prefixes of length at most d lazily. The self-posed term is

    exists p in legal_programs(I,G,d): Q(p).

It uses the same witness evaluator as an ordinary existential problem. No forward closure is used to generate the list of complete proof candidates. The search returns a witness path; independently replay it and extract the relevant dependency graph. Proof return requires a verified linked derivation and, for bound goals, an independently checked arithmetic witness.

The path enumerator is a supplied generic breadth-first traversal. Under these specific rules, exact structural equality of fact sets induces a quotient: all future valid actions and the existence of a fact or bound satisfying Q depend only on the established fact set. Action indices are local references, not semantic distinctions. A repeated derived fact is unnecessary. Therefore the first checked successful state has minimum number of action applications among reachable prefixes in this grammar and uniform cost, provided the search was not truncated earlier. This says nothing about global minimum proofs, wall-time cost, or grammars allowing history-dependent actions. Different valid bounds may require different lengths; a stronger target constrains the construction itself.

Each witness program contains concrete operation premises. Extract any membership premise established by earlier steps and formulate a new fact goal for that premise, under the same I. The same construction query can recover its subproof. This is limited application of the construction mechanism to its own required information. Not a derivation of a full new logical grammar.

A proposed upper bound L is refuted by a concrete valid S and e in S with e>L. If an upper-bound certificate proves all admissible members <=L and a countermodel to L-1 attains L at the same parameter values, then L is the least possible integer upper bound for that exact context. This combines constructive proof and a witness, not observation of the absence of larger values. If a stricter return goal fails or a finite probe finds nothing, preserve the proved bound but leave tightness unresolved.

A program template is an ordered sequence of rule names and operand positions, rather than a numeric conclusion. Renaming or changing parameters may preserve its shape, but transport is successful only when replay in the new context establishes every premise and meets the new return condition. Samples of successful transfers do not prove general invariance. The grammar and arithmetic primitives remain declared; the next question is how to construct justified additional schemas and lemmas from these objects, with explicit scope and cost.
