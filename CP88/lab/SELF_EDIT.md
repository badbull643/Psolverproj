# Can a B generator edit itself past a limitation?

The bounded search changed the rules of its own term generator and saved the result as a portable B object. The initial rules could never emit nested operations. The selected rules allow arbitrary finite nesting given enough expansion budget. The host still supplies the interpreter, edit operators, search schedule, score, variable supply, equality language and resource limits. No automatic changes to the interpreter or evidence of sustained self-improvement are claimed.

## What changed

The starter B program draws one of two names from V. A term T draws from V or applies the operator taken from the previously learned C1 predicate to two independently chosen names. In grammar notation the change is

    Before    V → x | y           T → V | F(V,V)
    After     V → x | y | v0      T → V | F(T,T)

The edit engine can clone a terminal under a fresh name or copy an existing category reference into an operand position. Both V and T references are already present as rule labels. The host expands operation applications in size order using smaller sizes for the children. It does not put the target equation into the search. This representation makes recursion accessible through a small wiring change. The search did not create recursion semantics or invent a new editing primitive.

## Primary experiment

For every three-element operation table, classify it as safe if for every subset S the old C1 closure predicate implies transitivity of the relation a R b iff F(a,s)=b for some s in S. This is previously inspected data from EXPANSION.md. The target is a universal equation that covers many safe tables and no unsafe ones. There are 1,236 safe tables among 19,683. The learner uses only C1, finite relation checks and universal-equation observations. The prior winning law and rankings are not loaded by the fit. This is a retrospective generator experiment, not a blind rediscovery benchmark.

We allowed three edits and up to two applications of F per side of an equation during fitting. More time alone cannot produce nesting in the unedited grammar. Variable renamings and reversal of the equality share evaluations. A common cache avoids repeating work. Counts are unique normalized equations considered per arm, not wall time. The search budgets differ in the amount of work actually spent.

| Arm | Unique equations | Best safe coverage |
|---|---:|---:|
| Fixed | 9 | 27 |
| Fresh names only | 15 | 27 |
| Copy references only | 121 | 27 |
| Strict improvement | 94 | 27 |
| Breadth first, including ties | 473 | 113 |

The breadth-first run inspected 12 distinct generators with 11,718 term pairs before normalization and caching. It selected a three-edit path with scores 27, 27, 52, 113. Every individual first edit tied. Even a generator that allows nesting on both sides but uses only two variables scored 27. The final winner emitted 66 terms and 376 normalized equations under the fitting cap. Its best equation was

    F(x,F(y,z)) = F(F(x,y),z).

The guards cover 27 and 113 labelled tables respectively. Coverage is an objective for choosing a single sufficient condition. It is not classification accuracy. The associativity guard leaves 1,123 safe tables outside its scope. The external proof explaining why associativity suffices is in EXPANSION.md.

## A verifiable reason to expand

The first case in blindspots.json consists of ordinary minimum on {0,1,2} and an operation that chooses 0 over 1, 1 over 2 and 2 over 0, with equal operands unchanged. The first is safe. In the second, S={0,1} is closed, yet 2 R 1 and 1 R 0 without 2 R 0.

Both operations return an input. On every two-element subset each reduces to minimum in a suitable order. For any valuation of two variables, every term, however deeply nested, stays within that pair. The same ordered two-point patterns occur in both tables. Consequently all universal equations using at most two variables agree between them. Separately, any equation with flat sides uses at most four variables. Exhaustively checking these flat patterns also finds no difference. These arguments are specific to this observation language. Richer predicates might separate the tables differently.

The diagnostic found four groups with opposite labels sharing both limitations. The selected law separated three representative pairs, missing the fourth. The proof of the unlimited-depth obstruction is a human argument about the finite certificate.

## Follow-up driven by disagreements

After inspecting the primary run, I supplied another controller. It groups tables according to their answers to every current equation and emits a B request when a group contains opposite labels. Within a mixed group, any classifier that sees only that signature must make at least as many errors as the smaller class. The sum is the exact best achievable error on these data for unrestricted lookup by signature. It is a different objective from single-equation coverage.

At each round the controller seeks the shortest nonregressing edit path that lowers this bound. Nonregression here means retaining all previously expressible normalized equations under the fitting budget. It ranks by global error, not by the specific example logged. The first implementation stopped on a reverse edit that dropped tests. The corrected search skips such candidates. It considered seven distinct generators and 376 normalized laws.

| Stage | Minimum errors | Mixed signatures |
|---|---:|---:|
| Original | 1,208 | 7 |
| Copy T into left operand | 787 | 55 |
| Copy T into right operand | 485 | 55 |
| Introduce v0 | 447 | 49 |

The final generator is identical to the primary winner, in a different edit order. No association-specific reward was used. Two of the first three logged conflicts were separated by the final generator. The third remained unresolved. The fourth was recorded when the edit budget expired. No claim is made that further changes are impossible. Requests and the generating rules are stored in requests_edit.json.

## Replay and transfer

After freezing the generator, a separate interpreter confirmed the selected equation equals the associativity test on all 19,683 tables. On the previously used validation panel, 166 of 966 tables satisfied it. All 1,974 positive closure cases on those tables were transitive. The validation panel was not new to the project.

With operation budgets from 0 through 4 the reloaded generator emitted 3, 12, 66, 471 and 3,873 terms. The original stopped at six terms. In a new supplied task the system searched for a nontrivial term in x alone that evaluates to x on an entire modular addition table. It found four copies of x modulo 3 and five copies modulo 4. Both exceed the fit budget. The controller raised the test budget. The frozen program itself was unchanged. The earlier formula-construction and proof routines remain external.

## Reproduction

Use Python 3.12 and the standard library in the extracted directory. Run python3 self_edit.py, python3 blindspot.py, python3 request_edit.py and python3 edit_check.py. They check the included records. The primary snapshot follows SELF_EDIT_PROTOCOL.md. Artifacts include edit_trace.json for every arm, edited_generator.json for the portable B program, blindspots.json, requests_edit.json and edit_validation.json. Earlier standalone studies are included in full. The integrated project and upstream GitHub repository were not modified.

The most informative next control would ask the engine to choose an edit budget and observation family on unfamiliar problems, charging for candidate generation and testing. Keep both error bounds and useful proof coverage so a larger feature set cannot win on size alone.
