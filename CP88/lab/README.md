# Can comparing what we have with what we want generate useful proof obligations?

**Yes, for a precise class of problems.** A mismatch gives a candidate
question. To use its answer we need a justified way of returning to the
original claim. Some proofs must leave the apparent common structure.
This standalone CP86 investigation uses the archived CP85 B representation.
It makes no changes to the integrated engine.

## Hand trace 1 | Divisibility

Write D(a,b), D(b,c) and requested D(a,c). The shared b suggests a bridge.
It cannot justify a two-step inference for an uninterpreted relation.
Take the relation on three distinct objects with exactly the edges (a,b)
and (b,c). Its two premises hold and the requested edge is absent.

For divisibility on integers, expand the two premises with fresh local
witnesses x and y. We have b = a·x and c = b·y. The request is now to
find an integer z such that c = a·z. The definition and integer domain
are supplied by the human problem encoding. No search for a definition
is claimed.

| Available representative of c | Compare with a·?z | Justification for next step |
|---|---|---|
| c | Whole expression differs | Supplied c = b·y |
| b·y | b differs from a. Binding ?z to y is tentative. | Replace b by a·x |
| (a·x)·y | a·x differs from a. The mismatch grew. | Associativity |
| a·(x·y) | Complete match, ?z = x·y | Integer multiplication is closed |

The provisional binding is local to each comparison. Committing to z=y
would be unsound as a general strategy. For a=2, b=6, c=30 the premises
give x=3 and y=5. The required witness is 15, not 5. No cancellation
or division is required, including when a is zero.

The experiment encoded the two equalities and one generic associative law.
It searched both directions at every site. Its separately replayed proof
used exactly the steps above. Without associativity, no proof was found.
That failure has a concrete model if the operation is otherwise arbitrary.
Let u·v be u+1. With a=0, b=1 and c=2 the premises hold but a·z=2 is
impossible. This explains why the syntax alone cannot give the generic result.

The structural distance in this implementation is 4, 2, 4, 0. Strict
improvement loses the proof. Guided and breadth-first search each removed
four states. This particular example supports allowing detours, and gives
no evidence of a speedup from ranking.

## Hand trace 2 | The return obligation

Given a=b, e=d and g(b)=e, prove F(g(a),c)=F(d,c).
Separate the common F and leave its identical second argument alone.
The proposed request is g(a)=d. A legal local proof is
g(a)=g(b)=e=d. Replacing this argument inside F lifts each step back to
the actual goal. This trace is illustrative, outside the scored cases.

In general, if sᵢ=tᵢ for every differing argument, equality substitution
gives F(s₁,…,sₙ)=F(t₁,…,tₙ). Proof: replace one argument at a time.
The reverse implication needs extra assumptions, such as injectivity.
In the B experiment f(a)=k and k=f(b) suffice for f(a)=f(b).
The proposed smaller request a=b may even be false: choose distinct a
and b and a constant f. Retain a route at the original level.

A third issue is dependence between requests. For (a,b)=(?z,?z), matching
each coordinate to its own independently chosen variable would be a mistake.
With a=c and b=c there is a shared witness c. With no equalities and
distinct a,b the equality fails. The checker uses one binding for both
occurrences. The split procedure abstains on patterns with holes.

## Experiments

The first study froze at local commit e3efa4c. All arms had the same
64-state cap. Of 120 synthetic tasks with componentwise routes, breadth-first
solved 13, strict improvement 42, best-first gap ranking 96 and gap ranking
with every third expansion oldest-first 92. All proofs replayed. The
distance measure, generation order and cap are supplied choices. Search
is deterministic.

The second study, local freeze a893dd7, explicitly constructed equality
requests at maximal mismatching subtrees and lifted their proofs. It reused
the 120 tasks and added 40 cases whose usable bridge is above the mismatch.

| Family, 40 each | Whole-term guided | Split only | Split then reopen |
|---|---:|---:|---:|
| Direct child changes | 40 | 40 | 40 |
| Necessary detours | 19 | 40 | 40 |
| Mixed changes | 37 | 40 | 40 |
| Coupled, whole-context bridge | 40 | 0 | 40 |

The last column shares the 64-state limit across attempts. For the direct
family, splitting increased removed states from 203 to 326 but decreased
attempted rule matches from 22,876 to 4,254. These are distinct measures.
No timing or universal efficiency claim follows. The panel was designed
to expose these mechanisms and is not independent evidence on other
mathematics. The structure of the generator favours decomposition on
the first 120 and penalises it on the last 40.

## Interpretation for PSolver

Represent a suggested subproblem together with the original context, a rule
for lifting a solution, any shared variable bindings, and an alternative
route. Distinguish a sufficient local obligation from a logically necessary
one. At a representation mismatch, ask which admitted conversion would
produce comparable forms. Preserve the original if the conversion is
one-way, partial or unhelpful. A useful next test is whether the engine can
derive the conversion itself from a supplied definition with scoped witnesses.

## Reproduce

Run `python3 verify.py` in this folder with Python 3.12. Standard library
only. The package supplies the required CP85 runtime files unchanged from
[the project](https://github.com/badbull643/Psolverproj/tree/438b8a216cb07389a0f0501fda853ad6ee869910/CP85/full_engine/psolve).
The JSONL files hold all problems and results including misses. Each step
is [rule index, reversal flag, zero-based argument path, resulting term].
The first line of records.jsonl is the divisibility trace.
The experiment uses CP85's B arena. The independent transcript checker
uses ordinary lists. It trusts the supplied equations. See PROTOCOL.md
and EXTENSION.md for scope and cost definitions.

## NOT IMPLEMENTED

No autonomous acquisition of equality rules, relation definitions, binding
semantics, proof validity or relevance. No general quantifier calculus.
No proof of necessity from a failed search. No claim of blind validation
or general mathematical self-improvement. No promotion to the main engine.
