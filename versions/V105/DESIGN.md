# V105 · design: naming, reification and abstraction as one mechanism (DRAFT for Daniel's check)

**Charter goals:** G1 (generality) and §2c (minimal core). **Status:** a design to be checked by Daniel before any heavy build. Nothing here is implemented yet.

**Why this version exists.** Daniel's ideas were built piecemeal across V77–V103:
- naming was a fixed vocabulary of names;
- bridges existed only in law discovery;
- the library was hardly used;
- the verbs were labels rather than operations (V104 `HARDCODED.md`).

V105 builds them as **one cycle**, which is the mechanism by which the engine's language should grow by itself.

## 1 · The cycle

```
represent -> attempt -> fail -> certify -> NAME -> REIFY -> reuse -> (attempt again, with a larger language)
```

1. **Represent.** The problem, its condition, the data, every learned fact and every operation are terms in one typed language (§2).
2. **Attempt.** Apply verbs to terms (§3). Time flows to what pays.
3. **Fail and certify.** A failed attempt yields a certified fact: a minimal reason, as in V104's constraint learning.
4. **Name.** When certified facts recur in one form, the engine finds that form and defines a new symbol by the relation it satisfies (§4).
5. **Reify.** The named thing becomes an object in its own right: something verbs act on, and, if it is a map or a procedure, an operation (§5).
6. **Reuse.** Named objects are stored with their definition, evidence and origin. On later problems they are tried first, and transported to new sizes and new representations (§6).

Abstraction levels (§7) are the same cycle applied to named objects themselves.

## 2 · One typed language (the representation)

- **Types:** Bool, Int, Rational, Real; finite sets and ranges; tuples; Set(T); Seq(T); Func(A, B); Rel(A, B); Op(T → U); Problem.
- **Terms:** constants, variables, arithmetic, set-builder {x ∈ D | φ}, quantifiers ∀ and ∃ over typed domains, count / sum / max / min, function application, and an escape hatch `opaque(python_function)` so that nothing V104 can do is lost.
- **A problem** is a term: `count {x ∈ D | φ}`, `min {score(x) | x ∈ D, φ}`, `∃ x ∈ D. φ`, `prove ∀ x ∈ D. φ`, and so on.
- **Written in Python** as builder calls, in the style of z3py and sympy, so that Qwen writes ordinary-looking Python but produces a readable term.
- **Why:** the engine can then *read* conditions instead of only calling them. For example, the cover sets in C09 are visible as the inner ∃ of the condition.

## 3 · Verbs: the declared minimal core

Each verb is one typed operation that works on any term whose types fit. Each has:
- **a legality rule:** when it applies;
- **a return obligation:** how a result maps back to the original question (V26; the fwd/inv pattern from V104).

| Verb | Takes | Gives | Return obligation |
|---|---|---|---|
| restrict | term, condition | the sub-domain or sub-problem | what was excluded, and why that is safe |
| compare | two terms | their relation: equal, ordered, difference, containment | which relation was used |
| combine | two terms | pair, product, sum or composition | projection back to the parts |
| collect | map, domain | the family {f(x) : x ∈ D}, or an aggregate | membership |
| transform | term, map | its image | the inverse, where it exists |
| reverse | operation | its inverse, on its domain | the domain of validity |
| group | term, equivalence | the quotient (classes) | choosing representatives |
| repeat | operation | iteration, closure or fixed point | a termination or convergence certificate |
| name | term, defining relation | a new symbol | the definition and its evidence |

**Everything else is derived** by composing verbs and is then named. That includes description families, sequence transforms, features, local search moves and the learning loop's cuts. The V104 built-in list (`HARDCODED.md`) should shrink accordingly. How each item is derived is tested by ablation recovery (§9).

## 4 · Naming (operational definition)

**Input:** a collection of terms that have arisen during solving. Examples:
- the 56 constraints learned in C09;
- the forbidden triples in C01;
- a sequence of small-case values;
- a recurring sub-plan.

**Procedure:**
1. **Anti-unify:** find what the terms share and what varies. The result is a template T(v) and an index domain I such that every term is T(i) for some i in I. Example: every C09 constraint is {q ∈ cells | q = X ∨ attack(q, X)} with X varying over cells.
2. **Anchor the template in the problem's own terms** where possible. In C09 the template is literally the inner ∃ of the condition, with the outer ∀ variable as the index. This is the "bubble, not island" requirement: the new object must connect back to the original question.
3. **Predict and check:** generate T(i) for indices not yet seen, and check each prediction against the problem. In C09: is every predicted cover set really a requirement? The name is accepted only if all predictions pass, and the certificate records how many were checked.
4. **Define:** `cover := λX. {q ∈ cells | q = X ∨ attack(q, X)}`, typed `Func(cells, Set(cells))`, with its defining relation, evidence and origin.

**Naming numbers and functions** (V103) is the same step, with relations such as recurrences or differential equations as the template.

## 5 · Reification (operational definition)

A named object becomes:
- **an object:** verbs can act on it. For example, compare `cover` with another named relation, or collect its values.
- **an operation,** if its type is a map or a procedure. For example, `cover` used as a constraint generator, so that all 64 requirements come at once instead of 23 rounds of failure.
- **a procedure,** for patterns of solving. "Pick at least one element from each of a family of sets" becomes the named procedure *hitting set*, built from what the engine did, not supplied by Claude.

**Promotion rule:** an object becomes an operation when its type allows it and when using it is cheaper than rediscovering it. Both conditions are measured, not assumed.

## 6 · Library and transport

- **Each entry records:** name, type, definition (a term), evidence, origin problem, the problems where it was used, and its payoff.
- **On a new problem,** entries are offered in order of type match and past payoff.
- **Transport:**
  - to new sizes: terms take parameters, so `cover` on an 8 x 8 board becomes `cover` on n x n;
  - to new representations: an explicit map between term languages, as V100 needed and never had. For example, Hamming balls in C11 and cover sets in C09 are both "the incidence family of a relation".

## 7 · Abstraction levels

- **Level 0:** the problem's terms.
- **Level 1:** named objects built from level-0 facts (`cover`, `line-through`).
- **Level 2:** named objects built from level-1 objects. Example: `cover`, `line-through` and `Hamming ball` are all incidence relations, and "hitting set over an incidence relation" is the shared procedure.
- **Stop rule:** a level is climbed only when its naming step succeeds. A failed attempt to name is itself recorded as a certificate (V100's Thomsen idea, in general form).

## 8 · Applying the framework to itself

The engine's own operations, attempts, logs and library are terms. Naming and verbs apply to them like anything else:
- a sequence of steps that recurs across problems is named as a procedure;
- an operation that never pays is identified from its own record.

## 9 · Acceptance tests (development; written before building)

1. **C09:** the engine names `cover(X)` from its own learned constraints, without being told, and generates the remaining constraints from the name. It proves 5 with fewer rounds than V104 (23), and solves 10 x 10 domination by transporting `cover`.
2. **C01:** the engine names "the points of a line through two points" from its forbidden triples, and reuses it at another grid size.
3. **Reuse across problems:** a named object from one development problem is used in a different problem (for example the incidence pattern from C09 in C11), with the reuse recorded.
4. **Ablation recovery:** remove a V104 built-in item (for example the polynomial family, or "divide by n!"). The engine rebuilds an equivalent from verbs and failures, and the development problems that needed it are solved again.
5. **No regression:** solver-only results on the development suite are at least as good as V104 frozen at the same budget.
6. **Hardcoding:** `HARDCODED.md` for V105 is shorter than V104's, apart from the declared core.

## 10 · Build order

1. **V105a · representation:** the term language, an evaluator, and the opaque escape hatch, with the development suite re-encoded as terms. Check: every V104 answer is reproduced.
2. **V105b · verbs:** typed, with legality rules and return obligations. V104's operations are re-expressed as verb compositions.
3. **V105c · naming, reification, library, transport.** Tests 1–3.
4. **V105d · ablation recovery and self-application.** Tests 4 and 6.
5. **The Qwen format guide** for the term language; Qwen plumbing tests; then freeze and run held-out problems.

## 11 · Credit

These ideas are Daniel's (charter; `NEW_CHAT_HANDOVER.md` §1):
- necessary information;
- elementary operations, applied recursively;
- certified failures ruling out families;
- applying the framework to itself;
- abstractions at higher levels as objects;
- every operation always available;
- naming discovered objects as typed definitions (σ);
- a bubble, not an island;
- recursive obligations;
- when to switch representations.

The term language, the anti-unification step and the specific tests are Claude's proposals for making them executable.
