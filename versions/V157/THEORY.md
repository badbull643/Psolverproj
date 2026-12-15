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

# V119: proof-derived operations

Given a verified finite primitive proof DAG, select a connected one-sink fragment. Its boundary contains exactly the prior facts used as premises by selected steps but not produced within the fragment. Assign boundary facts operand registers, remap selected steps topologically, and retain the last conclusion as the return. The resulting object is a partial operation from a tuple of proved statements to another proved statement. Its validity for an invocation is constructive: every internal rule has the required earlier premises, and the primitive trace is replayed under the actual context. No new inference rule is trusted simply because it appeared in training.

Static type conditions are induced by how boundary registers occur as source/membership premises. Direct input-domain equalities are induced by universal elimination. If a later universal's domain depends on earlier instantiation, only the exact residual program-legality check establishes applicability. Thus a tag-based summary may be insufficient, and the engine can experimentally expose indistinguishable inputs under that summary with different legality. A generated ordinary set-of query enumerates operand tuples satisfying the inferred shape constraints and exact legality. The final certificate still expands to the primitive kernel, independent of this query.

The learned operation emits one visible conclusion to the proof-state search; intermediate statements are local to that operation. Its internal proof is retained in the expanded certificate. Consequently a shortest action path in the augmented grammar measures number of actions in a new description language, not primitive proof size or wall time. With k primitive instructions and r distinct observed proof contexts, count one occurrence per context; an illustrative unit-call description cost is rk without a definition versus k+r with one definition and r calls. Positive saving rk-(k+r) is a promotion criterion under this model only. Overlapping candidates need not yield additive savings; evaluate real matching and replay costs separately.

A conditional fact goal can now use explicitly supplied arbitrary portable statement premises rather than requiring an upper-bound context. These premises are still assumptions, not proved truths; the fact proof is a linked conditional derivation. The bound proof context remains restricted to integer subsets, and the exact arithmetic witness remains required for bounds.

A learned action's contract and code may be serialized and placed in subsequent grammars. Applicability is not tied to the original fact indices, variable names, or numeric parameter values; its operands must be established in the new state and its entire effect checked. Learning from expanded certificates permits further mining without introducing circular or recursive unproved definitions. V119's grammar extension is therefore conservative: every successful new action has a finite primitive proof. General lemma schemas and their proof of scope, richer transformation rules, actual cost-sensitive promotion and learned search policy remain research tasks.

# V120: proof-generating mathematical abstractions

A procedure is a map from established fact registers to a return register. A lemma differs: it is a quantified statement `P_1(h),...,P_n(h) => Q(h)` in a mathematical vocabulary, where each hole h is universally quantified over a declared sort (here exact rational values). Joint anti-unification replaces varying numeric subterms of whole verified sequents by holes while preserving common syntax and repeated occurrences. Checking examples supplies no universal proof; a candidate must have an independently checkable certificate. Premise order is aligned in a bounded search rather than assumed invariant under arbitrary renaming and reordering.

For each ordered comparison P, write r(P)=rhs-lhs as a rational polynomial; P entails r(P)>=0, or r(P)>0 for strict comparison. The algebraic certificate is an identity

    r(Q) = s + sum_i m_i*r(P_i),

where s is a nonnegative rational constant and each multiplier m_i is a nonnegative constant polynomial or a positive rational multiple of an explicitly assumed polynomial residual. For a strict conclusion, either s>0 or a term has both strict factors. The verifier normalizes every expression to sparse exact rational coefficients and verifies the identity and sign facts. This is a sufficient, not complete, entailment calculus. No finite grid result can substitute for it.

A failed candidate may have a target residual divisible by a premise residual. If r(Q)=k*r(P) but k is not declared nonnegative, the exact quotient exposes a missing hypothesis. For a weak comparison, k>=0 suffices; for a strict comparison relying on strict P, k>0 suffices. The bounded ordinary existential evaluator can find actual counterexamples to the unguarded candidate; repair is only accepted after exact certificate verification and support by both source examples. More generally, removing any premise and finding a counterexample under the remaining premises refutes redundancy for that theorem. Failure of the chosen calculus or finite probe leaves necessity/validity unresolved.

The instance checker matches all established premise expressions simultaneously, binds repeated holes to identical numeric subterms, requires explicit rational sort information for each free atom, substitutes into the conclusion and proof multipliers, and verifies the instantiated identity. In particular, x in the integer subset of a bound obligation entails numeric type for x; an arbitrary untyped term or unrelated parameter receives no such assumption. The instance is saved as an ordinary proof-program step with all premise references and exact arithmetic evidence. It can be checked without the catalog and without running lemma discovery. In a mixed proof V119 macros expand into logical kernel steps, while V120 algebra steps are checked by the new declared ring rule.

Because a proof found with learned actions is again a checked program, it provides another explicit observation. For example a<=b, b<=c, 0<=k entails k*a<=k*c in two learned actions, then the next abstraction proves the same theorem directly using the identity k(c-a)=k(b-a)+k(c-b). This is a feedback loop over verified mathematical knowledge, not unvalidated recursive axiom invention. The catalog is finite and explicit; fact-set search still uses the ordinary existential dependent-path evaluator. Depth, state count and per-step proof checks are separate from a true cost-optimal learning objective.

# V121: certified equivalent representations and cost on the proof space

For exact rational-polynomial equalities define r(E)=rhs-lhs. A certificate for equation Q under equality premises P_i is the identity r(Q)=sum m_i*r(P_i) with polynomial multipliers m_i. No sign restriction is necessary because each r(P_i)=0. The case of zero premises checks r(Q)=0 identically. This is a sufficient fragment of ideal-membership proofs, not a complete polynomial ideal solver. The exact polynomial normalizer and typed metavariable abstraction are shared with V120 inequality schemes. The generation algorithms are supplied and untrusted by replay.

If an established comparison F contains expression s at a selected numeric subtree path and a proved equality s=t, replacing precisely that occurrence preserves the comparison. A rewrite must check syntax at the path, the equality identity or linked equality fact, and exact-rational typing of every numeric atom used. It records typed dependencies, not arbitrary free-variable substitution. Only binder-free numeric comparison contexts are admitted here. Membership in an integer domain entails the member's numeric sort by declared typed-domain semantics; the interpreter enforces exact integer-valued membership. This permits the information needed to apply an earlier learned inequality to be constructed by the same proof engine and linked in the proof.

An equality scheme can be used in either direction if its destination and certificate holes are bound by the source and its explicit hypotheses. For a syntax tree cost c(t)=number of nodes, an orientation has a uniform sufficient decreasing-cost certificate when its destination has strictly fewer nodes in the hole-as-single-node tree and does not increase the occurrence multiplicity of any hole. Replacing a hole by any valid expression contributes the difference c(expression)-1 at each occurrence, so the strict inequality persists under substitutions. Neutral and expanding valid equivalences remain possible in an exploratory grammar, with bounded paths. Immediate monotone reduction is not complete for finding cheaper forms.

To optimize representation of t, the grammar requests a proof of t=t. Every reachable proved equality t=u is a candidate representation of t. Define the score of a state as the least node count of a typed right-hand representation in that state, or an out-of-range sentinel if none; the score depends only on the reached fact set. The ordinary term minimum over the bounded dependent path domain gives the least such score when traversal completes. The ordinary existential evaluator then finds a state attaining the score, and the proof is replayed into a checked equality of original and chosen form. A truncated search yields no certified optimum. This distinguishes output cost, number of search actions and actual runtime; the chosen score is not a bound on total reasoning cost.

A new learned equation may compress an optimizer-produced proof sequence, as the identity a*b+a*0=a*b arises from factoring plus removal of additive zero. The new equation is independently checked using exact coefficient identity, and its next invocation is an ordinary proof-producing action. The same construction also improves applicability of prior rules: a syntactic mismatch x*x+0 versus x*x would obstruct a learned transitivity step; a verified representation change removes the obstacle without altering the original premise's truth. This is a first bridge toward equivalence classes of facts/expressions with shared proof explanations. Current search still uses exact structural fact sets; no semantic quotient across equivalent terms is claimed yet.

# V122: proof-carrying equivalent expression classes

For a typed exact-rational expression language, define a finite equivalence graph of expression witnesses, each operator e-node keyed by operator and the current classes of its children. Proven equality facts union classes. If two operator e-nodes have equal signatures after a child union, their witness expressions are congruent: reconstruct the equality by reflexivity and linked replacements of each corresponding child using earlier equality explanations. A fixed partition is maintained by rebuilding. Union-find is an implementation of the partition, not proof evidence; each union has an independently replayed equality fact. An explanation forest records those union witnesses. Paths compose by symmetry/transitivity with exact V121 polynomial certificates. All concrete proof steps reference only prior facts, even if the e-class graph has cyclic edges.

A learned pattern matches a class when an e-node in it matches its operator and each child class matches the corresponding subpattern. Repeated holes bind the same class ID, not necessarily the same concrete syntax. To invoke a V121 rule, choose concrete terms from the bound classes, reconstruct the pattern instance and establish its congruence to the matched class. Equality guards are similarly matched to proven same-class endpoints and their explanations included in the instance proof. The exact certificate establishes the resulting equality before the union. This differs from freely treating semantically similar sampled values as equal.

Given a finite graph, a candidate representation can be described by a chosen e-node and recursively selected child representations. Define its node cost as 1 plus the sum of child costs, work as a supplied local operator weight plus child work, and dependency information as union of the child's sets of free numeric symbols (an atom contributes its own singleton). These are monotone under corresponding componentwise improvements. A candidate dominates another if it uses a subset of the symbols and no larger size or work. Bounded relaxation retains nondominated recorded choices; concrete proof admissibility/size checks and finite frontiers constrain completeness. Cyclic class structure need not yield a cyclic term: extraction composes finite choices with positive node cost. The ordinary minimum term over recorded frontier rows selects an objective, and an ordinary existential query produces a minimizing row. With available symbol set A, keep rows whose dependency set is a subset of A. Such a dependency report concerns evaluation of a certified representation under the context; it does not prove semantic necessity of the remaining symbols.

To prove the selected representation, first explain equality from the requested witness to the selected e-node's witness, then recursively explain each chosen child and replace it at the corresponding position. Shared proof subproblems can be reused in the proof DAG; compressing an outer search action is not identical to minimizing kernel steps. The graph state, rule matcher, extraction and optimization need not be trusted for mathematical correctness: exported partitions can be verified against all union equality links, and selected proof programs independently replay using the previous kernel. Budget-limited graph candidates still may have checked proof, but the recorded minimum is not a global optimum.

In the ordinary fact solver, an explicit shared-normalization action constructs a local explanation under the exact reached facts, then expands that proof into the main linked derivation. Only established numeric comparisons can be changed and declared type evidence is retained. The outer program search still uses structural facts and previous actions, without claiming a global equivalence-aware semantic quotient. It can use a newly exposed representation to satisfy earlier lemma applicability, and the certified output is itself an observation for existing lemma learning. This realizes a local feedback loop while leaving the larger shared-symbolic-information representation as the next research goal.

# V123: proof-carrying classes of symbolic information

For one reached state with established facts F and exact numeric type evidence,
build one expression e-graph seeded by the admitted comparison operands (and any
explicitly requested comparison operands). For a comparison R(s,t), define
its information-class key as (R, [s], [t]), where the brackets are *proven*
expression classes. Every relation tag and ordered operand is retained. Only
members of F belong to the fact buckets. A request seeds terms, not the truth of
a proposition; non-numeric/bound propositions remain structural. A class
partition is a sound sufficient equivalence relation, not a decision procedure
for semantic equivalence.

If a lemma pattern R(p,q) matches a bucket via canonical e-nodes, its holes bind
classes. Repeated holes must be bound consistently across all premises. Choose
concrete terms from the bound classes, reconstruct the exact required premise
and verify its class membership. For each differing operand, obtain a checked
equality explanation and perform a checked congruence replacement in the
established source comparison. The ordinary exact arithmetic certificate
is then instantiated on the lifted premises. A conclusion requested in an
equivalent syntax may be transported in the same action, again using checked
equalities. Exact structural matches within each matched bucket are considered
as alternatives so canonical representatives do not force needless transport.

The cost of a local candidate is the number of kernel steps in its replayed
dependency slice. A finite ordinary action domain exposes all recorded
alternatives, including exact conclusions, action kinds, lemma identities,
source indices and costs. An ordinary minimum and corresponding existential
witness select the cheapest recorded construction of a target. This is local
cost over admitted concrete candidates, not global minimum proof cost; alias
selection, class explanation paths, and bounded rewrite directions limit the
space. Outer breadth-first synthesis still uses exact structural fact keys.
A proof action can bundle several kernel steps.

Conclusion patterns can be matched against requested classes in reverse.
A route exposes its instantiated premises, each classified as established
(with a proof), missing from the current comparison partition, or unbound.
Fully bound routes must instantiate a valid theorem and reconstruct its
conclusion in the requested class; missing inputs are conditional proof goals,
not global necessity claims. Ordinary requirement queries expose the routes
and minimum missing-input counts among fully bound routes. A missing premise
can itself become an ordinary proof-program synthesis goal. Neither a missing
guard nor absence of a matched route establishes falsity.

No V123 rule is needed by proof replay. Each selected action expands into V121
typed algebra, equations and linked replacements; independently replayed
logical introductions and explicit type links are preserved. A snapshot
verifier reconstructs comparison classes from the checked V122 graph partition
and the original context facts. Scope, numeric sort and relation tags are
unchanged. Learning can consume the final expanded proof and promote a
newly certified scheme (including a combined representation/lemma route).

# V124: a carried information state

Let the root obligation have premises F0. The state carries a primitive proof
DAG D, a vector V of visible proof-register IDs, a certified expression
equivalence graph E, a typed comparison partition over V, pending untyped
comparisons and registered requests. The first |F0| visible registers are
the root assumptions. All other visible and internal proof registers are
consequences of F0 by the old kernel. Expression classes carry linked
equality proofs in D. Numeric sort declarations remain fixed; a newly
visible integer membership may admit previously opaque comparisons.

A transition extends D by primitive steps with earlier references.
An exact step fingerprint includes operation, source, arguments and all
premise IDs; identical fingerprints reuse an already checked fact register.
The selected result is appended to V. The expression graph is inherited
alongside D: add typed comparison operands and checked equalities newly
made available, close congruence, and saturate only on a dirty graph.
Every graph edge still has a verified equality in D. Candidate actions
are computed on a fork; their speculative proofs and merges are discarded
except for the selected program and its dependencies on acceptance.
Forks copy the mutable data structures and share immutable term/step records.

An independent snapshot checker replays D and constructs the equivalence
partition from equality witnesses. It then recomputes visible fact classes,
opaque facts, root dependency sets, sliced proof lengths and request statuses.
A request seeds typed expressions, not a proposition. Request class
availability is distinguished from an exact visible proof result. The
portable action and route domains reconstruct a reached scope by replaying
a selected legal path; the candidate requirements and their proofs refer
to the original root context. The term language can quantify over these
objects using ordinary set-of, minimum and existential queries.

Same visible facts do not imply equal states: proof histories can differ in
root dependencies, represented e-nodes and bounded future applicability.
V124 accordingly retains distinct histories in the outer path domain. It
does not yet prove a semantic state quotient, nor store all unselected proof
alternatives. Proof optimization must account for shared DAG dependencies
rather than merely sum independent local costs.

## V125: optimize verified derivations

Let an independently replayed primitive archive induce hyperedges
(parents, rule, arguments, result) over exact syntactic propositions.
Each root is labeled by its original premise index. A derivation node
contains the chosen parent derivation IDs; identical nodes are shared.
A candidate carries the union of its nonroot node IDs and root IDs.
The cost of a tuple of goals is the union of these sets, with optional
positive integer weights on the nonroot nodes. In particular, the sum of
independently optimal costs can exceed the cost of a jointly optimal DAG.
Do not discard an independently more expensive candidate until its sharing
potential is known. Terminal dominance compares support inclusion, number
of steps and weighted work. Every surviving witness is materialized as a
primitive topological proof and independently replayed.

This is an optimization of represented, acyclic, legal kernel
derivations in a bounded archive, not a theorem of globally shortest
proofs, necessary semantic premises, or shortest outer procedure paths.
An available-root subset restricts candidate construction; failure under
this restriction does not establish negation. Scope admission keeps
alternative certificates for selected propositions without admitting
unrelated speculative results. Ordinary finite-domain min and existential
queries choose replayable witnesses rather than asserting new axioms.

## V126: from proof instance to procedure

A register procedure consists of a finite number of external premise
slots, ordered instructions with earlier operand/guard references, and a
tuple of result registers. A binding supplies actual premise indices
from a context. Its applicability is an ordinary finite set-of query:
static root tags first constrain domains; the exact residual executes
and checks each primitive instruction. Logical code obtains its new
formula from the existing elimination rule. Numeric instructions contain
a binder-free polynomial schema and a certificate checked over holes;
matching premises (and selected rewrite occurrences) binds these holes,
preserving equality of repeated occurrences. Concrete sort evidence
remains required. Applicability means the constructor executes; the
desired return conclusion is a separate checked obligation.

A source proof DAG is sliced backwards from one or several results and
abstracted to such a register procedure; no source sample alone
licenses a new rule. Execution materializes an original-context
primitive DAG and verifies it. Compose by wiring result slots of one
definition to premise slots of another and remapping internal registers.
Exact identical instructions with identical operands and guards compute
the same conclusion, so their outputs may share a register. Remove
instructions outside the result dependency closure. The optimized
definition preserves the ordered returns on bindings where the original
is legal; dead-check elimination may enlarge its applicability. The
ordinary minimum over enumerated rewrites tests structural instruction
cost, not equivalence across arbitrary alternative programs or all
possible proofs.

The ordinary proof path search can take prior procedure definitions
as actions, reify a selected successful expanded proof and abstract it
into a new definition. This closes one finite construction/abstraction/
optimization/reuse loop without trusting any learned theorem axiom.

## V127: contracts as objects of procedure synthesis

Let C = (I,O) be a tuple of typed binder-free input patterns and a tuple
of required output patterns. All output holes occur in I. Numeric
holes range over syntactically matching supported exact-ring
expressions, with explicit concrete sort declarations; label holes
range over matching strings. In a symbolic register state initialized by
I, an instruction derives another pattern by a checked logical
elimination or a polynomial certificate checked over the holes. Repeated
holes enforce structural equality. Rewriting is allowed only at a known
proper numeric subtree. Abstract execution with exact ordered return O
provides a contract certificate, independent of any concrete sample or
search path. The concrete checker remains authoritative on each
instantiated result, including resource/representation bounds.

Definition synthesis searches productive finite abstract instruction
paths, stopping at first satisfaction of the contract. Candidate
definitions are pruned and checked anew, then compared on all declared
case contracts. The ordinary term language can minimize steps,
abstract work or root support and maximize case coverage over this
definition domain. Root support is a dependency set rather than the
number of syntactic guard inputs. Projecting a contract compacts the
definition's unused input slots and re-certifies the new return relation.
Two certified definitions with the same contract have the same
syntactic return under their legal instances, not a proof of equivalence
outside the guard nor universal termination under all substitutions.

Over a specified finite case set, a portfolio is a set of certified
bodies covering all cases. Minimize body count then total abstract work
and instruction count; reject ambiguous overlapping case returns
when dispatching. The number of covered contracts is not the cardinality
of all covered mathematical problems. The direct finite grammar,
certificate discovery restrictions and resource truncation bound the
optimization statement. Unreachable abstract results do not establish
mathematical negation. The engine can now reason about definitions
without observing a concrete source proof, import earlier procedure
schemas and package newly searched results as verified guarded actions.

## V128: Search over the contract interface

For example contexts Gamma_i and desired tuples t_i, choose a joint subset
alignment rho_i and a structural anti-unifier (P,Q) with substitution sigma_i.
Search for a certified abstract definition d: P -> Q. Require a concrete
kernel proof of sigma_i(Q) from the corresponding Gamma_i roots. Shared
holes are determined by identical vectors across the aligned examples.
Projection eliminates unused root slots before replay. A repair G changes
the interface to P,G -> Q and establishes only a conditional result
when sigma_i(G) is absent. A newly proven guard can be appended as a
checked fact, followed by procedure expansion; composition must replay
from the unaugmented input context. This is sufficient-contract discovery
within a finite syntactic grammar, not discovery of weakest preconditions
or general proof of coverage beyond certified and concretely checked calls.

Scoped fragment represents one bound occurrence via bound_ref(0).
Universal instantiation is guarded by exact domain membership and concrete
capture-avoiding substitution. Integer membership evidence for atomic
holes is carried as explicit proof dependencies in arithmetic operations.

## V129: Backward contract planning

Given a goal Q and a checked contract P_1,...,P_k -> R, match an output R_j
to Q, then complete the substitution sigma using available original root
matches. Each sigma(P_i) is an obligation, not a fact. Recursively obtain
proof references from the same original Gamma. Once all are established,
expand the guarded definition against those exact references; import and
replay the resulting primitive steps in Gamma. Record an archive of
checked inferences. Memoize exact subproblems with ancestor constraints,
and share root-only leaf proofs across different ancestor sets. Cyclic
reproof is rejected. Joint proofopt recombination uses only recorded
inferences and equal syntax, yielding finite ordinary optimization queries
on steps, information and weighted work. Exhaustion is restricted to the
planning grammar and recorded archive; budget failures remain unresolved.

## V130: partial symbolic proof planning and distillation

A state contains a finite sequence of goal terms (possibly with internal
metavariables), branch-local substitution sigma, selected root references
or certified call recipes, and pending obligation indices. Every new
contract occurrence is renamed to a fresh namespace. Syntactic sorted
unification between a requested output and the renamed pattern induces
input obligations with shared unknowns. A checked derived fact, or a
second certified output pattern, may further constrain sigma. Only after
all obligations are grounded does concrete procedure expansion establish
a result; every proof reference originates from an actual original-context
kernel derivation. The agenda heuristic orders search; cost optimization
of the checked proof archive is a separate finite problem. A proof-carrying
learning step extracts a used-root interface and abstract body from
verified plans, anti-unifies aligned source interfaces, and certifies the
body symbolically before independent source/transfer replay. Composing and
distilling plans using a previously distilled guarded definition yields
iterated construction without adding any inference axiom.

## V131: learning from recurring proof fragments

For a checked proof DAG with vertices as exact facts, choose a connected
backward cut ending at a result vertex. Its interface consists of all
predecessor vertices outside the cut; no external dependency may be
removed, including arithmetic sort links. Replay the cut as a conditional
local proof and retain its origin in the full checked DAG. For two cuts
from distinct source contexts, enumerate boundary alignments, structurally
anti-unify their interfaces, and certify a body derived directly from a
source proof. Concrete invocations on both source boundaries must return
the expected facts. Candidate portfolio selection is a separate ordinary
finite minimization over recorded validation evaluations: eligibility
rejects proved or budget-inconclusive negative controls; ranking first
minimizes uncovered positives, then total work, information, action count,
and library cost. Fresh transfer evaluates the selected portfolio
without updating the score. Repeating the process with earlier selected
certified definitions constitutes a bounded learning curriculum, not
self-modification of the trusted checker.

## V132: Necessary-condition dispatch as symbolic search control

Let L be the set of checked leaf facts from the available original
premises. Let D be the ordinary certified definitions. Starting with
tags(L) union the direct-checker tags, close over the rule
(tags(inputs(d)) \subseteq R \implies tags(trace(d)) \subseteq R).
The finite tag fixed point overapproximates every fact that subsequent
agenda compilation can import: a concrete definition requires the input
facts before invocation and its entire checked instantiated trace has
the certified statement tags. Include all intermediate trace statements.
Scoped/legacy/logical calls are performed in the preceding leaf
catalogue, not future speculative sources. Thus a tag not producible
by this closure or direct checker has a fixed available inventory.

Rigid path constraints are necessary conditions for V130 syntactic
unification. A wildcard at any ancestor imposes no descendant
constraint; absent indexed tokens are not mismatches. A joint
unification failure against every recorded terminal-fact assignment
is a necessary-condition rejection. Guard search exhaustion is not
failure and must pass through. The guard does not commit a binding,
modify the proof state or establish a new premise. Actual checked
steps and original-context proof DAGs retain the sole logical authority.
The search is bounded and may still miss a plan.

The resource-aware portfolio is an ordinary finite domain of measured
agenda alternatives. Its minimum ranks eligible portfolios by positive
coverage, checked proof work and information, charged probes, expanded
states, index work and library complexity. This optimizes recorded
first-witness strategy behavior; it does not claim a global proof or
runtime minimum. Search cost observations must be reproduced rather
than certified by the mathematical proof kernel. Agenda activation,
forward availability and certification are independent distinctions.

## V133: The solver's strategy as a finite symbolic optimization object

A strategy is a checked agenda configuration and ordering heuristic.
A policy maps a finite structural context key to a preferred strategy,
with a learned global default. Counterfactual evidence is collected
by running each strategy under a common resource envelope. For a
reduced preferred grammar, a bounded pilot cannot certify failure of
the full grammar; on a miss, the full grammar must be attempted.
Unused pilot resource capacity is reclaimed, with guard and main trials
charged conservatively against the common per-stage trial cap. Each
attempt is a separate checked original-context archive.

Training observations induce best recorded routes per repeated
context class. The finite space of fitted and fixed candidate policies
is evaluated on separate validation tasks, and an ordinary minimum
and existential witness selects a policy. Open searches are charged an
envelope upper bound and excluded from completed expansion/index tie
breaks, so early budget exhaustion alone cannot improve the objective.
The learned policy is empirical search control, not mathematical
inference or a theorem of optimality beyond the measured finite space.
Concrete proof validity is independently established by the unchanged
kernel irrespective of the selected resource policy.

## V134: checked-lineage credit and internal symbolic search guidance

An agenda expansion is a search decision, not a deduction. Accepted
states retain parent/action lineage. A concrete checked completion
establishes a successful search lineage, permitting empirical credit
to its ancestor decisions when the run contains a kernel-verified
bundle. Other decisions are uncredited or censored, not mathematical
refutations. In particular offers never popped are removed from the
reward denominator. Repeated contextual observations induce bounded
integer utilities for rule identity/output or fact class, and for
selected subgoals. This is associative credit, not an estimate of
counterfactual contribution to the final minimal proof.

A learned and original heap reference the same accepted frontier.
Original cost order is used every fourth actual expansion; other
expansions may use cumulative bounded rewards and local reward ordering.
No empirical reward authorizes dropping a candidate. Finite budgets
and changed subgoal order mean the shared-frontier fairness is not
equivalence to a second independent baseline search or a completeness
theorem. The checked compiler and kernel remain the sole authorities.
The ordinary finite domain of candidate guidance profiles exposes
validation-based self-optimization of the engine's internal search
order, while preserving open-budget status and distinct training and
validation evidence.

## V135: Intervention-relative utility and joint symbolic obligations

An action on the ancestry of a verified completion has observed association
with success, but that does not show whether choosing it reduced the cost
of reaching a checked proof. For a fixed original context, allowed roots,
target tuple, grammar, cost priority and finite limits, compare two
deterministic search controls by executing both from the same initial
state. The intervention changes only the search-control policy, including
its downstream ordering choices and state offers. The resulting checked
proofs are still verified by the same original-context kernel.

Define the operational outcome order to favor an actual verified proof,
then its recorded work, then its root information, then charged search
probes. For nonconstructions, prefer bounded closure to a budget-open
result; give every unresolved result the same conservative full probe
charge. Closure here is grammar/resource relative, not logical falsity.
A lower tuple is an observed intervention win. For equal-cost checked
proofs the probe difference measures a conditional policy-level effect.
For four interventions (base B, action-only A, goal-only G, both J),
A+G-B-J in charged probes measures departure from additive savings when
all four checked outcomes have the same modeled proof costs. It is not
an individual action's marginal contribution or a theorem about arbitrary
contexts. Changed ordering can alter the bounded reachable frontier,
and probe count excludes several components of elapsed-time cost.

An obligation can carry information relevant to another pending
obligation: matching one may bind shared open metavariables, and duplicate
ground requests may share proof work. A joint heuristic ranks actual
pending goals using capped counts of shared open metas, exact duplicate
goals, and overlap of free symbols, with original constrainedness and
deterministic index tie-breaks. These are structural hints, not evidence
that a binder will be found or a proof will be reusable. It only changes
guided selections; base pops use the original ordering. Shared state
frontier fairness remains conditional on acceptance, not a full
baseline-equivalent search under finite limits.

For a structural task class, keep paired counts of wins, losses, ties,
equal-cost probe differences and distinct winning original contexts.
Admit a mode for contextual routing only if it wins in at least two
different training contexts with no observed losses and no unexpected
positive proof on a declared negative control. Unknown or unsupported
classes abstain to baseline. This is a finite evidence gate, not a
statistical confidence interval or generalization guarantee. Compare
fixed controls and gated policies on separate validation cases by ordinary
minimum and existential witness; any choice is optimal only in this
declared measured set and objective. Transfer is descriptive and not
used for repair. The shared goal feature design, intervention family,
support thresholds, and provided curriculum are still supplied.

## V136: exact-state experiments and the cost of obtaining information

A deterministic proof search can be regarded as a transition system
parameterized by its original context, admissible grammar and finite
resource envelope. Let H be an actual pre-expansion history, S(H)
the popped symbolic state plus all operational state that affects
future search, and d the incumbent pending-goal choice. A counterfactual
experiment compares continuations of S(H) with d and another legal
pending-goal selection d'. It is not enough to compare two searches on
the same original problem, since the resulting states need not match.

The representation of S(H) in V136 includes the current unresolved
goals, exact branch bindings, ancestry, choice references, original
proof catalogue and internal facts, direct-request cache, proof
register provenance, inverted indices, dispatch reachability and
guard cache, both ordered heaps (including stale entries), active and
seen sets, cumulative scores, counters and recorded search history.
A portable experiment address is an original canonical descriptor,
checkpoint threshold and complete canonical witness with digest.
Rather than granting arbitrary serialized states access to proof
registers, reconstruct the prefix by deterministic ordinary search,
compare the whole recorded witness, and only then intervene. Two
continuations reconstruct independently; prefix equality does not rely
on equality of the digest alone. This is replay-based restoration, not
a constant-cost persistent in-memory fork. The original proof replay
remains the only authority for proof bundles.

Both candidate continuations receive the same additional trial, guard,
new-state, archive-node and expansion ceilings intersected with the
original remaining caps. The first (already popped) expansion is
included in the continuation expansion count. Leaves have already
been built and are not rebuilt inside the continuation, but replay
does pay for constructing them again. A candidate changes exactly one
pending selection and thereafter follows the prior control policy on
the resulting frontier. Thus its effect includes all downstream
consequences, including different deduplication and cache histories.
It need not be the best possible choice among all admissible choices.
No finite failure or unchanged checked cost is a logical necessity
certificate. Unresolved branches or different selected work/information
are treated as incomparable for this experiment's efficiency credit.

For a comparable pair with equal checked proof work and information,
ordinary minimum over the two observed continuation probe counts and
an existential witness choose the cheaper measured option (incumbent
first on ties). The query is not formed for incomparable pairs. Then
define local saving as incumbent continuation charged probes minus
alternative continuation charged probes. The observed payoff of
purchasing this particular offline experiment includes the complete
capture run and both independently reconstructed alternative runs.
For positive local saving s and recorded experiment probe cost C,
ceil(C/s) is the number of identical realized savings that would
cover this accounting cost. This is a conditional arithmetic
calculation, not a probabilistic expected value or a prediction of
future reuse, and it is not the cost of a hypothetical efficient
online fork that can immediately reuse the experimental result.
Feature/index work, optimizer, snapshot serialization, proof
verification, wall-clock and memory cost are not in the probe measure.

An alternative decision class is only admitted after wins in at least
two distinct training contexts, no observed local losses, no
incomparable pair and no unexpected proof on a negative control.
A learned profile can switch at most once at the first eligible
checkpoint; unknown classes remain incumbent. It may intentionally
override that one goal selection even on a base pop (the actual
frontier pop schedule is unchanged). The ordinary finite policy
minimum and existential witness compare incumbent, always-switch and
two gated variants on disjoint validation tasks. No transfer or
supplementary later-threshold outcome changes the selection.
This provides a representation for investigating individual reasoning
choices and charging for the information obtained. More informative
experiment generation, true state forking/resumption, quantitative
expected value of information, portfolio allocation, and broad
independent transfer remain separate open problems.

## V137: live counterfactual experiments as reusable work

V136's canonical exact-prefix experiment is a portable replay witness.
V137 adds a trusted in-process continuation frame: the current
already-popped state, both frontier queues, bindings, scheduler and
proof-register/index history are copied, and the next operation is the
pending decision itself. Immutable terms and checked steps are shared.
A canonical equality check of the original before and after each fork
detects mutation of the witnessed prefix. Portable evidence still
requires deterministic reconstruction, and proof validity is independent
of whether the branch was purchased. Exact equality on 108 archived
continuations is a controlled implementation test, not a proof of every
future mutable object being safely shareable.

For an online experiment let P be probes in the common prefix, B_i the
additional probes in each purchased pilot, and F the additional probes
in an incumbent fallback. When a verified branch completes, the observed
charge is P + sum_i B_i; the checked bundle itself is the result.
Otherwise charge P + sum_i B_i + F, reducing the remaining resource caps
before fallback. For equal checked proof work and information, compare
this with the incumbent run's actual total charge on the same task.
This differs from V136's offline acquisition price: there is no need to
reconstruct a common prefix nor repeat a completed winning branch.
The gain is an empirical counterfactual difference, not a certificate of
optimality or a probabilistic prediction of future utility. Copying,
feature checks, optimizer and proof checker overhead need separate
accounting; no wall-clock or total-resource improvement is implied.

A rigid index mask gives an upper bound on possible structural
matches, not a count of unifiable supports or true information gain.
Shared unresolved metas are a hint about possible binding transmission.
The gate admits only observed positive net returns in multiple distinct
training contexts without losses, incomparable cases or negative proofs;
unknown contexts retain incumbent behavior. Ordinary finite
minimum/witness chooses among six acquisition policies on validation.
The selected single-trial gate saves 10 positive probes on 24 transfer
tasks (20 positive), with no checked proof cost or coverage change.
Always buying trials is worse; the gate is conservative evidence, not a
general guarantee. The runner is explicit and currently considers only
one supplied first eligible decision per problem. Autonomous choice of
experiment sites, persistent sharing, actual information estimates,
partial-progress reuse and calibrated acquisition remain open.

## V138: experiment sites, stopping and checked partial knowledge

A reasoning trajectory offers a finite sequence of eligible popped
states, each with an actual set of unresolved obligations. An experiment
can now be a choice of both site and distinct pending-goal intervention.
Structural co-reference transmission and rigid support masks yield
features, not verified information gains. Observing a site is separate
from purchasing a fork. The diagnostic holds the normal trajectory
fixed and measures independently bounded pilots at multiple sites; a
purchased online trial is charged before another site can be examined.
Counterfactual diagnostics are not a free oracle during deployment.

For an admitted alternative, the measured score is the incumbent total
probe count minus prefix plus pilot continuation probes, conditional on
a completed independently checked proof of equal work and information.
Multiple distinct winning contexts, strict positive worst gain and no
loss/incomparable/negative proof are required. Finite minimum and
witness select within the observed site. A learned reservation can
compare conservative observed gain at candidate site ordinals across
training contexts; at deployment wait until the chosen ordinal, then
use the rolling gate. It chooses from historical evidence about the
trajectory, not unseen future states. Greedy acquisition is not
generally equivalent to optimal scheduling. The selected primary
policy buys greedily; the separately frozen post-primary reservation
extension selects later sites and saves 21 further probes compared to
greedy on its exposed 32-task transfer suite.

An adaptive pilot has a single actual continuation and can end on
flat pending-count/checked-DAG-growth proxy over six expansions. This
is censored evidence, not failure in logic, and may miss eventual
proofs. A proof-producing partial archive has distinct value from
the trial's speculative bindings or frontier. Import only a verified
exact-prefix primitive suffix under original assumptions and register
linkage, with original append checks, no cache/queue transfer, and
conservative node double charging. This theorem is conditional on
valid checked proof edges, not on empirical success. Forced controls
demonstrate safe reuse with lower incremental cost than discard, not
net gain compared with skip. No primary candidate learns partial
reuse benefit.

The probe metric still omits significant cost: in a separate six-task
three-repeat timing control the reserved policy reduced probes while
raising total process CPU relative to skip and V137. This is evidence
against treating the probe score as a sufficient acquisition objective.
Persistent or incremental state sharing, total cost, longer sequential
allocation, autonomous feature/site invention and broader transfer
remain open. No inference rule or default proof checker changes.

### V139 — finite support projection & total execution cost

Take finite G, S subset G, and a defined Boolean phi on G^r independent
of S. Original feasibility forall a in S^r, phi(a) iff there is no
a in G^r with not phi(a) and support(a) subset S. Proof in each
direction: a violating tuple belongs to S^r precisely when every
coordinate is in S; conversely a contained forbidden support supplies
the witnessed tuple. Repeated coordinates remain valid, enumeration
is ordered, and deleting a forbidden superset of another forbidden
set preserves the condition. Incomplete traversal yields only necessary
constraints (a relaxation); no empirical completeness assumption.
The projected ordinary term is a universal condition over explicit
forbidden sets with an existential nonmember witness. Its ordinary
relation to the original may itself be evaluated as a symbolic problem.

For maximum cardinality, any feasible subset of a candidate mask
containing a conflict excludes at least one of that conflict's elements.
Branching on these exclusions covers all feasible submasks; overlap
does not invalidate maximum search. A family of disjoint conflicts
forces at least its cardinality in distinct omissions. The current
best verified feasible cardinality and greatest unpruned admissible
upper bound bracket the solution; stop without asserting a point
optimum unless they coincide. Re-executed checker verifies the
representation and the search, not a primitive kernel theorem proof.
Counting needs different treatment; overlapping branch counts cannot
be added. This is a hand-admitted general reduction, not autonomous
discovery. Finite domain size, arity, body operators and caps are explicit.
C04 dim 4 has complete representation (1080 supports) but 18..49
bounded search. This demonstrates representation completeness is
logically separate from search completeness.

Execution-local exact-syntax, exact-certificate and live-index-generation
memoization preserves recorded outcomes when all relevant dependencies
are in the key and cached objects are read-only. It does not imply that
acquisition is optimal in total computation. V139 combined mode reduces
process CPU for the same logical records, but still has a CPU overhead
over equally optimised skip; probe reductions alone remain insufficient.

### V140 — composition before primitive invention

The V139 forbidden-support construction is one ordinary composition:
take the ordered product of the ground, collect assignments whose
substituted terminal is false, image each tuple to its coordinate set,
retain an inclusion-minimal family, then require that each retained
set have an absent member. This uses existing ordinary constructors.
Any reduced support family F contained in the original family B and
covering B under containment (for every b in B some f in F is a subset
of b) is semantically equivalent for avoidance. Minimality is just one
way of obtaining coverage, not itself a logical premise. An exact
ordinary finite truth-table recipe search can select this composition
on a small training corpus; validity for a new context follows from the
separate stage/coverage checks, not fit success or naming.

General finite local dependency lemma: lift each outer forall x in S
to the finite ambient ground G retaining x in S as a guard; keep each
other static finite ambient range. For a fixed ordered assignment a,
let M(a) consist of elements of G appearing in the retained guards and
all syntactically direct member(expr,S) queries in the terminal, with
expr independent of S and nested-bound variables. For any S subset G,
put J=S intersect M(a). Every guard and terminal membership atom has
the same truth value on S and J: queried elements outside G are absent
in both. By ordinary compositional semantics the terminal agrees as
well (on the defined admitted expressions). For each local J subset M
satisfying the range guards and falsifying the terminal, generate the
signed pair (J,M minus J). It is exactly realized by a candidate S
when J is contained in S and (M minus J) is disjoint from S.
Original feasibility is equivalent to avoiding every such pair across
all ordered assignments. This condition is ordinary nested image,
collect, subset domain, membership and quantifiers; no specialized new
term operator. If every absent set is empty, reduce to ordinary
monotone support avoidance; otherwise do not apply that backend.
Coverage of all local patterns and membership dependencies are exact
necessary proof obligations, not inferred from examples.

V140 checker verifies concrete instances using previous
single-universal-elimination derivations, and exact local semantic
stage checks plus ordinary relation evaluation on small cases.
The above semantic lemma is supplied, not automatically derived in the
old kernel. Distinct from adding a trusted projection inference.

### V141 — typed construction DAG and nested quantifier transport

The agenda may compose typed ordinary term-producing actions whenever
their input registers are available. A content-named reachable DAG
subroutine preserves shared dependencies and parameterized root roles.
Observation-based register quotienting can prune candidates that agree
on training but differ elsewhere; promotion requires independent
semantic transport certification for each concrete context, not a
claim of observationally proved mathematical equivalence.

For an independent finite universal subset chain, the V140 guarded
range/product/collect/image proof gives an equivalent
forall b in B, exists x in b, not member(x,S), where B is the bad
tuple's support family. For static finite ambient D and ground G,
Q w in D, exists c in S: phi(w,c) iff
Q b in image(w,D,collect(c,G,phi(w,c))): exists x in b: member(x,S).
Each inner witness in S is exactly a member of S inside the collected
fiber. Duplicated fibers can be merged because both forall and exists
are insensitive to duplicates. Dually
Q w in D, forall c in S: phi(w,c) iff
Q b in image(w,D,collect(c,G,not phi(w,c))): forall x in b:
not member(x,S). This remains valid for empty fibers/ambient domains
under ordinary quantifier semantics. No specialized solver required.

Generic family transport: let L(x) be any fixed Boolean literal on
elements, I_Q(b)=Q x in b L(x). If Q is exists then a subset b implies
I_Q(a) => I_Q(b); if Q is forall, b subset a implies I_Q(a) => I_Q(b).
For outer forall over A to imply outer forall over B, each b in B needs
some a in A with the above inclusion relation (a witness matching).
For outer exists over A to imply outer exists over B, each a in A
needs some b in B with that relation. The converse uses the switched
families. These are plain ordinary quantified subset obligations over
the finite row families; two checked directions give equivalence.
Equal families trivially satisfy transport. No specific assumption
about the mathematical contents of rows, membership polarity, or
nonempty rows. Quantifier duality normalizes negation. Source family
normalization is justified by guarded ranges, comprehension membership,
image quantification and ordered products; the V141 checker
materializes both via independent finite source evaluation, and
checks ordinary closed directional inclusion queries. Supplied general
finite lemma, not a new proof-kernel inference or complete symbolic
first-order derivation.

For min cardinality hit every row, S -> G minus S bijects candidate
subsets and transports to max cardinality avoid containing any row.
If maximum-complement value lies in [L,U], minimum hitting size lies
in [|G|-U, |G|-L]; original witness checked after complement. Empty
required neighborhood implies infeasibility. V141 C11 length6:
64 neighborhoods from 4096 exact pair checks, verified 10..14
minimum interval with existing V139 optimizer. Complete representation
does not imply close optimization bound.

## V142: bounded reachability and named composition
The cost of constructing a representation and the cost of its fully
expanded ordinary term are different quantities. A name denotes a typed
fragment of the existing construction DAG, with shared boundary input
registers. It may shorten the search-level path without removing any
primitive semantic work. The name has no independent proof authority:
expand, distill, and check exactly as before. Different typed inputs can
produce different outputs, even if the fragment was mined from checked
programs. A fragment is a construction schema, not a universally true
proposition.

For a retained agenda with fixed observational quotients and priority,
additional trial/depth allowance continues the same prefix rather than
paying for its reconstruction. This is a budgeted *search heuristic*,
not completeness: pruning/deduplication, finite depth and registration
ceilings, limited typing and proof admission can still hide reachable
solutions. No-match at any cutoff is unresolved, not nonrepresentability.
A name changes the agenda ordering and branching factor; naming is
therefore a testable allocation choice rather than an unconditional
monotone speedup. Candidate quality is compared at equal primitive DAG
complexity, while surface construction length is tracked separately.

## V143: finite self-application and hierarchical names
The domain of possible resource-allocation actions is itself a
finite symbolic object, with state-derived constraints and costs.
A minimum and existential witness can select one such action
using the same ordinary term semantics employed by other problems.
This proves only optimality for the stated finite decision problem,
not optimality of the future search trajectory. Search policy
parameters can similarly be selected from measured prior traces.
A hierarchy is an acyclic graph of typed earlier definitions;
fully expanding it gives the same ordinary construction program.
Definition compression and search usefulness are distinct. A
checked name transports no proof authority into a new context.
Pause is a decision to defer resource use, not an impossibility
or completeness judgment. Independent retained primitive lanes
guard against irrecoverable name-induced observational quotient
changes, at the real cost of duplicated exploration.

## V144: acquisition decisions and minimal support obstruction
Treat the presence of named construction actions in a search
alphabet as a purchase decision over a finite set of portfolios,
with ordinal quality and paid work estimated from compatible
prior structural profiles. The engine's ordinary finite min and
witness determine the optimum of that *estimated* cost problem,
not the actual unknown future optimal construction. Structural
compatibility is not semantic equivalence; reusable proof
authority never follows from prediction.

For a hereditary avoidance condition represented as
forall row in F exists element in row absent from S, if a row A
violates the condition but every proper subset of A satisfies
it, then any equivalent explicit forbidden-support family must
contain A: a forbidden subset of A must exist, and no proper
subset can be forbidden. Thus each such minimal violating row
is indispensable in that form. An ordinary finite certificate
checks this property on the explicit family. This does not
preclude different ordinary symbolic representations of the
same relation or better search relaxations. V144 N30 demonstrates
that search budget alone can close a verified optimum when the
current representation cannot be reduced by inclusion.

## V145: checked evidence as acquisition control and retained optimisation

An inclusion-transport equivalence class has an extremal row family
(minimal or maximal depending on quantifier orientation). Use ordinary
comprehension of proper inclusion to compute it, replay the candidate
certificate, independently verify forward/back transport. If all
parameter contexts already match the extremal family, there is no strict
row-family compression via this admitted representation order. Otherwise
there is a row-family opportunity; do not equate it with named search
utility. Unknown proof is not zero slack. The acquisition decision is
explicit and conservative, using an independent primitive probe followed
by the same previously learned optional lanes; no new inference rule.
Do not install the computed extrema as a new solver action. Exact
family does not bound formula size, primitive cost, or search time.

Generic search state can be continued once the equivalent representation
is independently checked. Every previously expanded node remains paid
work, every open bound is still valid relative to the same immutable
conflict family and exact ground order. The retained incidence degrees,
serial order, incumbent and seen masks preserve one-shot behaviour at
cumulative expansion ceilings. Witnesses are rechecked in the original
literal predicate. Complement reverses the size bounds for hitting
families. No general objective or count-search continuation theorem,
and no cross-process checkpoint proof. Keep distinction between
certified representations, optimiser bounds and empirical control policy.

Forced continuation in V145 refutes the stronger interpretation that
nonzero family slack justifies naming specifically: mixed_triple had
slack but the retained primitive agenda matched the gated score when
allowed an equal cumulative trial ceiling. Slack is a reason to
reconsider a pause and allocate further search, not a certificate of
the optimal search alphabet. Distinguish representation opportunity,
estimated marginal search benefit, and the paid budget.

## V146: reify the work, then apply the existing engine to it

A task's immutable descriptor is a portable T value (encoded goal tree,
bindings, options, dependencies, claims and depth). The authoritative
population is a relation of these descriptors and current status, paid
work and public results; readiness is a comprehension with
quantifiers over the very same relation. A queue is a derived view,
not a separately defined mathematical process. Structural identity
permits result reuse for identical requests within one fixed runtime.
Semantic equivalence of different descriptors would need independent
proof and is not yet established.

Ordinary image may return descriptors, hence a computation can
construct more computations. In particular, select completed
representation task records with setof, form tuples with explicit
capability-template data, then image over this product to emit
dependent tasks. Existing proof and generic optimisation adapters
consume checked results. External and self-scheduling terms use the
same capability interface; their graph can be generated by the same
ordinary query. Template discovery remains open, not claimed by
manual choices encoded as data.

An allocation problem over the live population is an ordinary
finite maximum subset problem: candidates are ready task IDs with
resource claims and two distinct tasks conflict iff some shared
resource belongs to both. Existing representation search must discover
an equivalent family; proof replay and existing optimiser establish
bounds/witness, which must be checked against the unchanged scoped
task snapshot before dispatch. This is demonstrable self-application,
not evidence of an optimal general controller. Every meta computation
itself has a descriptor, paid cost, scope and depth; bounded host
dispatcher prevents unbounded self-recursion. No extra mathematical
primitive, and no necessity of a predetermined special-purpose
mathematical pipeline. Task capability adapters/recipes currently
explicit; internal search operations not yet reified individually.

## V147: reification closure at the proof and lane boundary

A retained agenda lane is a task with a portable public projection,
not an opaque portfolio-wide continuation. The next proof obligation
is an exact task descriptor formed by type checking and expanding
the surface program, then associating it with its ordered cohort.
Consequently distinct surface expressions that expand to the same
primitive program induce identical checked transport tasks. Reuse
is valid at this structural boundary; do not equate it with general
semantic equivalence of programs or proof tasks. Proof rejection is
a disposition of a fixed certificate procedure, not proof of
mathematical falsehood. Actual independent A.certificate/A.verify
calls occur in separately dispatched task objects.

Full-slice history and lane projections suffice to express the old
policy as ordinary finite minimum/quantifiers on the population.
The dispatcher may choose scope or lane by ordinary query; proof
emission itself is an image of the live relation. Preserve the old
slice boundary as a control, including arbitrary partial quantum
and independent primitive fallback. Interleaving disjoint scopes
preserves exact respective histories if the respective chosen
actions and contexts are unchanged.

A reusable task composition can be a symbolic query over completed
outcomes. When a sequential request process has a contiguous
prefix of exact already rejected requests, applying the cached
outcomes together (after checking each identity and rejection)
preserves the next unknown or positive obligation, as well as the
candidate order and checked result. Selection is ordinary min/setof,
not a new proof operation. We can group repeated task-level work,
but no theorem of reduced CPU, learned name or universal scheduling
optimality. A manually specified general query is a starting point
for discovering named task compositions from empirical histories.

## V148 — Names for task-level compositions

If an ordered request relation R has distinct positions and K is a
functional outcome relation, then let M be requests joined with K
at the desired Boolean value. Let B = R minus M. A request belongs
to the leading matching run iff its position is strictly earlier
than every position in B. With B empty all rows are selected;
otherwise a barrier cannot select itself, and later requests cannot
precede the first barrier. No new inference rule follows; the
relation is derived using ordinary finite comprehensions and joins.
A finite observational search found this composition from prior
atomic task runs, not a target program. The typed content-addressed
name is a shorthand, not a proof of arbitrary equivalence. An
independent exact runtime grant guard remains authoritative.

## V149 — Candidate objectives and conditional economic admission

Given actual ordered requests with a categorical outcome determined
from a snapshot of completed task records, equality-class partitions
and maximal contiguous equal-state runs are observable relations.
Leading and trailing run selectors are dual:
M = requests joined with desired known outcome; B = requests minus M.
A leading request precedes every barrier, a trailing request succeeds
every barrier. If no barrier, all match. Both discovered by the same
existing typed relational search, from grouped observations. A class
selector is already an available operation, so a name is unnecessary.
Learning labels have partial observational semantics; a named query
does not entail a valid commit in any runtime. Only an existing exact
cached-negative adapter accepts the leading relation.

Economic admission is a decision on whether to spend computation,
not on mathematical truth. Nonoverlapping trace intervals give
counterfactual administrative savings, a cost-calibrated forecast
and explicit horizon determine whether acquisition might amortize.
A conservative local prefix floor reduces proposed invocations but
does not bound CPU: query caching and repeated guard work matter.
Neither a predicted nor measured reduction in population transitions
is a theorem of net CPU savings. The task-name language can express
query selection over candidate-objective rows as another ordinary
task, independently verified by literal minimum.

## V150 — Exact reusable work as evidence

For a deterministic pure operation f_s bound to an immutable scope s,
requests (s,f,args) are equivalent for reuse only when their typed
portable encodings match. A stored result is an evidence object
with exact request, content identity and immutable value. It can be
consumed by differently motivated processes (head, probe, query,
commit, consumption) without repeating that pure calculation. This
is a structural memoization principle, not semantic equivalence or
an untrusted-proof theorem. A typed surface program is checked against
an independently constructed expanded primitive program; both may
be reused for identical bound requests. No stored successful grant
predicate is reused, since live task status/eligibility can differ.
Every current whole grant still checks exact request identity,
negative result, matching program, and score before integration.
A finite relation of measured work records can be queried and fed
to ordinary symbolic tasks. The online screen is a bounded observation
of actual paid work, followed by estimated cost-benefit admission;
the extrapolation is not a theorem. Activation between whole slices
preserves the retained mathematical frontier, proof records and budgets.

## V151 — Exact structural objects as reusable operands

For immutable portable atomic values, use a typed exact key; for ordered
tuples use the ordered child-reference sequence; for finite sets use the
unordered child-reference set (represented in local slot order). Induction
on finite structure establishes exact typed equality iff the two values
intern to the same local reference, within the arena's admitted domain.
Keys compare exactly, not through a hash-only claim. This is representation,
not a new mathematical operator or a test of semantic equivalence.
A reference is valid only if it is the arena's exact allocated token at
its slot. It is not portable across arenas. Portable evidence and task
identity still use the original canonical wire and content digest.

Pure work may accept already-interned operands instead of reconstructing
the key from syntax on every visit. Equal substructures are shared even
when different parent structures are retained. Names remain separate from
references: a name may express a derived procedure; a reference denotes
one exact structure. The current population adapter carries references to
candidate syntax, with exact private snapshot checks against the mutable
legacy agenda record on every access. The old live grant and proof
obligation checks remain independently authoritative. This realizes a
limited instance of a general object algebra; ordinary task descriptors
also fit the representation but their runtime admission is not interned.

## V152 — Composition of exact task objects

The V151 reference arena is extended with explicit tuple/set composition
from immediate checked child references. Local exact structure is distinct
from portable content identity. For a tuple the original typed JSON
encoding is concatenation of the exact child encodings and fixed tuple
syntax; for sets use the original portable ordering/codec. By structural
induction this reconstructs exactly the original canonical wire. It is
not a new Merkle ID: the original SHA256 still sees the complete wire.
A bounded byte cache shares encoding work, not cryptographic meaning.

An immutable admitted task descriptor has a static validity predicate
(typed shape, closed goal, bindings and claims) and dynamic admission
conditions (available dependencies, capability and depth limits,
parent depth, population capacity). Exact static validation may be
reused for the same checked local object; the dynamic conditions are
checked against current runtime state. Readiness, status, result and
proof permissions are never cached as immutable propositions.
A live projection composes immutable row values from current record
fields; unchanged supported immutable rows are shared, changed rows
produce new values, and unsupported or unretained data follows the
old portable path. Old snapshots remain historical values.

A descriptor template is merely a tuple of fixed child refs with one
environment hole. Bind constructs the usual portable descriptor and
does not admit it. It is not a new T primitive, proof, semantic
equivalence, or capability delegation. Ordinary T queries and
dependency consumers continue operating on portable tuples. This
generalizes representation into the task construction/admission path,
not yet into the ordinary term evaluator itself.

## V153 — Exact lexical-region evidence in elementary evaluation

A pure finite ordinary term region has an exact syntax and a free
environment consisting of all its lexical free variables and parameter
names (kept separate, including nested shadowing). For equal typed,
observational input data, the existing generated operation semantics
determines equal results. A retained region result is reusable under
this exact key; neither live task identity nor a claim of mathematical
equivalence alone suffices. Plan reuse is distinct from value reuse.
Regions are generated using the existing T._Gen expression code,
retaining short-circuit, quantified-domain and score order behavior.
The ordinary untyped per-closure memo boundary is replaced only in the
opt-in supported finite evaluator. Existing T.fast remains available.

Since Python's iteration and tied extrema can observe a frozenset's
enumeration order, an evaluation-specific structural arena keeps that
observed child order (including nested sets) as well as types. This is
not a different portable task ID. Raw term constants which would change
observed order on a wire round-trip are evaluated by old raw T.fast.
Task descriptors already have their original portable decode semantics.
Unsupported operations, unbounded domains/opaque calls, unsupported
input or resource-cap fallback use the original evaluator. No opaque
side effect is memoized; no exceptions are cached. Private finite domain
objects may be reused only within one supported evaluation; immutable
portable region results alone may cross evaluations.

A lexical region can be shared even by different parent terms with
different live populations, when the region's full free input is
unchanged. Rebuilding an unchanged input's container is not by itself
a value change, but mutable status remains part of a row value. The
original ready query and independent literal readiness and choice
witness checks remain. No new mathematical opcode, truth principle,
incremental algebra or proof predicate. Coarse regions are existing
quantified/binder subexpressions; scalar arithmetic remains inline.
They are a structural choice of evaluation boundary, not a learned
cost policy or a new generalized operation.

## V154: computational regions as named self-application objects

A portable evaluation region includes its exact expression and all lexical
dependencies. A finite observed relation supplies empirical cost, recurrence
and containment. The engine evaluates an ordinary relational term on that
relation and projects chosen name records as a dependent task. This changes
which exact evaluation boundaries can retain immutable values, not what any
mathematical expression means. The current rank/positive-net criterion is
provided, not synthesized; selection is endogenous, the policy is not.
Names can transfer across distinct consumers with identical inner syntax.
If a row's unused metadata changes, exact full-row keys cannot recur.
The supplied one-element projection/binding control shows that existing
elementary compositions can expose smaller keys; automatic validated
dependency factorization remains open. Cost is contextual and noisy; cheap
regions, drift, and short horizons can erase the payoff.

## V155: structurally checked dependency factorization

A region is represented by a sufficient cover of its lexical free
input accesses, each a finite literal-index path including the empty
whole-input path. Finite prefix relation and ordinary T setof/exists
select minimal access paths. Abstract them by fresh variables, then
require exact capture-avoiding expansion to the original syntax.
For valid exact tuple accesses, the same typed projected observations
suffice for unchanged source evaluation; failed speculative accesses
fall back to whole-input or unkeyed execution. Retain exact source
region identity and the old evaluator, not an eagerly evaluated
rewrite. The selection of region names stays an ordinary V154 meta
task. This is supplied structural access analysis, not unrestricted
semantic invariance discovery. Integer cancellation diagnostic
exhibits the next gap: equal results from distinct read-field inputs
require a proved equivalent, dependency-reduced representation.
