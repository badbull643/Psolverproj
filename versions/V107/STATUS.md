# V107 · the rest of the V105 design, and the V76 open problem (not frozen)

**14 December 2026 · Claude.** Daniel asked for every remaining V105 design feature, plus the V76 open problem,
with testing limited to the 10-problem check.

## V105 design features (DESIGN.md §3–§8)

| Feature | Where | State |
|---|---|---|
| Verbs **reverse**, **group**, **repeat** | `termverbs.py` | built: inverse on a finite domain; quotient by maps or a key, with representatives; fixed point with a termination certificate |
| Legality rule and return obligation for every verb | `termverbs.py` (`LEGAL`, `apply`) | built; an illegal use raises `IllegalVerb` |
| Naming beyond constraints: witnesses | `witness.py` | built: optimal small objects are anti-unified (coordinates affine in the size), named, scaled and scored |
| Witness-directed composition | `verbs.py` | built: the ratio witness decides whether powers of n or shifts are tried first |
| Procedures named from what the engine did | `run.py` (`name_procedures`) | built: traces are anti-unified (longest common subsequence up to the step that paid) |
| Promotion rule, measured | `run.py` (naming hook) | built: a family is promoted to an operation only if generating it costs less than learning it; only promoted families are reused |
| Transport to new representations through level 2 | `run.py` (reuse) | built: a new problem whose family matches a level-2 shape tries that object's instances first |
| Level-2 procedure | `abstract_level2` | built: "hitting set over an incidence relation", typed `Op(Rel -> Problem)` |
| Failed naming recorded as a certificate | `run.py` | built: library entries with `level: certificate` |
| Self-application across all operations | `run.py` (`op_rec`) | built: attempts and payoffs per operation; an operation with 6+ attempts and no payoff gets half its time |
| Types on named objects | `run.py`, `witness.py` | built: `Func`, `Rel`, `Op` |

## The V76 open problem: the engine grows its own language from its failures
- **How a verb is learned.** When no description fits, the certified failure (the witness) sets the obligation, and the
  build step constructs a transform aimed at it and checks it on held-out terms. The working composition is then
  stored as a **new named verb** (`level: verb`, with its plan).
- **How a learned verb is used.** Later problems try learned verbs first, as single steps, both in the description step
  (`describe_with_learned`) and in the build priorities. A learned depth-2 composition therefore costs one step next
  time, so the reachable depth grows.
- **What happened in the test.** Witness naming added the verb "scale a named witness template". No build succeeded
  in this 10-problem run, so no transform verb was learned there.

## Test (the only one run: 10 problems, 60 s each)
- **10/10.**
- **O02 is right for the first time: 1026169 = 1013².** It is evidence of the "pattern" kind, an upper bound: the engine
  named the witness template (a central 2×2 red block), and its scaled value matched the exhaustive optimum at sizes
  2 and 4. It used the whole 60 s.
- **Self-application in the test.** The record shows that `cegar` paid on O15 and O16, and that `build` and the
  families did not pay in 3 attempts each.
- **One fix after the test.** Procedure naming did not fire, because the shared pattern ran past the step that paid.
  After the fix, replaying the stored traces names "direct -> local search -> probing -> naming -> cegar" from O15 and
  O16. The solver was not rerun after this fix.

## Not done
- **Not exercised by the test:** level-2 matching and the promotion rule. The 10 problems do not include C09 or C11,
  which exercise them.
- **The full 31-problem suite** was not run, by request.
- **Delete the numeric families** (O05 still needs them).
- **Board symmetries via `group`** in the small cases.
