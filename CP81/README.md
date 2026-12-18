# PSolver CP81

CP81 combines three experiments. It turns verified solutions into executable search templates, tests new coordinates for expressing a problem, and picks intermediate questions from shared structure in a batch of goals. These are experimental capabilities. The original proof kernel remains the authority. See START_HERE.md for reproduction.

## What changed

A numeric request has the form F(x) = y with one integer variable in [0,1000]. The laboratory can observe the function at zero and one, the requested output, and literal occurrences. The initial search enumerates programs over elementary arithmetic, collapsing programs that agree on every observed row. One discovered program computes (y − F(0)) / (F(1) − F(0)). This is a familiar mathematical formula rediscovered within the supplied language.

The learner records a successful program as an immutable B expression. It abstracts groups of reads into holes. Each resulting lab/search object is an instruction for constructing further candidate programs by substituting a common expression at those sites. For instance, the system discovered that taking reciprocals of observations lets a learned linear method handle a reciprocal function. It then learned further substitutions from those successes. The host supplies the expression language, the initial observations, and the operations for lifting and instantiating templates. Learned expressions and search templates can change. The interpreter and proof rules stay fixed.

When an apparent solution might be a shortcut, the engine chooses a new input, evaluates the function, and constructs a new question. It can separate candidates that agreed on the original example and restart synthesis with the new observation. The internal example has a known witness by construction. A separate proof of the original root is required. That proof can still be delivered if subsequent study exhausts the budget.

For a backlog, the controller ranks repeated subexpressions by the amount of duplicated syntax. It can pose an intermediate question about that expression before solving the supplied goals. If a method fails to transfer within budget, the feedback variant can choose another research question, start a new laboratory and retry. The old laboratory remains in the log. The ranking, restart policy and overall objective are supplied. This is bounded autonomous direction.

## Numerical tests

The first panel uses linear equations, perimeter, counting, rational functions, sums of rates and nested ratios. It includes a separate stress set with a quadratic, a product, a singular input and a nonintegral control. Geometry and counting are represented by arithmetic equations. Each experiment starts cold. A held-out request can search, but it cannot install a program or retain changes to scheduling statistics.

| Ordered panel | Acquisition solved /12 | Evaluation solved /9 positive | Total work with control |
|---|---:|---:|---:|
| Literal ports only | 8 | 6 | 3,516,240 |
| Cold observation search | 6 | 4 | 4,385,208 |
| Passive reuse | 6 | 4 | 3,060,537 |
| One generation of search templates | 10 | 6 | 1,557,996 |
| Recursive without active probes | 12 | 7 | 807,311 |
| Recursive with fixed order | 12 | 7 | 816,390 |
| Recursive with adaptive order | 12 | 7 | 816,956 |

The full arm acquired four programs through generations zero to three. It solved all six held-out families and the quadratic. The product and singular case remained unresolved. The literal route solved both, so a broader portfolio remains useful. The nonintegral control was never certified. Fixed ordering was slightly cheaper than adaptive ordering on this panel.

Arrival order matters. With the same acquisition requests shuffled, the full arm certified 7/12 during acquisition and 7/9 evaluation positives. Without active probes it certified 3/12 and 0/9. Adding two deliberately ambiguous requests before ordered training gave 14/14 and 7/9 with active probes versus 8/14 and 2/9 without them. These panels reuse evaluation cases and should not be pooled as independent replication.

## Choosing what to investigate

Two batches of 12 rational equations had no supplied linear seed. Both used the same shared cap of 3,120,000 units per batch, including failed studies and retries.

| Policy | First batch | Second batch |
|---|---:|---:|
| Arrival order, no internal study | 0/12 | 0/12 |
| Prefer cheap requests, no internal study | 0/12 | 0/12 |
| Study then arrival order | 12/12 | 4/12 |
| Study then prioritize | 12/12 | 4/12 |
| Reconsider study after failed transfer | 12/12 | 12/12 |

In the second batch, the highest-ranked recurring expression was a multiplication. The method learned from it failed when an offset mattered. A retry selected a larger shared expression involving addition. This feedback rule was introduced after observing the failure. Three further batches generated after that change yielded 36/36. All five batches use related synthetic generators with deliberately shared structure.

Across these 60 requests the feedback variant spent 1,923,907 units. The inherited CP80 scalar synthesis route certified 28/60 using 10,688,657 units. That control runs the existing scalar solver without prior learned models or batch access. It is a narrow comparison against one CP80 route. The feedback arm sees the whole backlog and can spend unused funds on another attempt. The controls that remove internal study help isolate this difference on the first two batches.

## Symbolic transfer

The same B template abstraction and instantiation code also operates on projection proof programs. It receives a premise and searches for a path through nested conjunctions. All arms proved all 21 membership, order and equality requests. Work fell from 184,230 for cold enumeration to 82,126 for passive reuse, 50,031 for one generation and 33,822 for recursive templates. The path sequence was designed to test prefix extension. Arithmetic and proof programs use distinct execution primitives. This tests transfer of the learning mechanism across domains, not a numerical formula proving a logical theorem.

## Verification and scope

The CP81 audit checks 633 computational ledgers, 427 numeric proof replays, 79 generated probe proofs, 66 generated numeric programs, 84 symbolic proofs and 10 internal study records across arms. Counts include repeated requests. The complete archive preserves 365 inherited files from the CP80 manifest. It passed all 80 tests and the inherited verification. The standalone branch contains the eight CP81 tests and the runtime needed to regenerate and audit the five experiments.

Work is the inherited deterministic meter with additional charges for expression traversal, experiments and scheduling. Counts exclude wall time, some interpreter overhead and independent verification. No independent blind benchmark was used. The evidence supports recursive template generation, learned numerical coordinates and choosing useful subquestions under these conditions. It leaves open the discovery of new primitives, independent goal selection, and sustained gains across unrelated mathematics. CP81 remains separate from the default worker.
