# V65 protocol frozen at V64 · 12 December 2026

## Decision

Run A then B without adaptation. Both are committed together. A trial comprises four equally weighted families of six inputs. Both use the same scoring code. Scores are paired on exactly the same instances. No fitting, model inference or family labels enter a decision. This is a synthetic stress test with designer-known constructions. It cannot estimate performance on arbitrary mathematics.

For each trial independently the primary method is **guided**. A verified yes or no counts as resolved. Untested and invalid proofs cannot be counted. A cap costs the greater of ten million units and actual spent work. Compare geometric means across all 24 records via exact integer products of scores. A success requires strictly more resolutions than **wait** and a penalised geometric mean no higher than wait. A tie in resolutions fails the coverage condition. Separately, a loss means a strictly higher penalised geometric mean than **mrv**. A tie in cost breaks the loss streak. Two consecutive losses in A and B trigger the move back to theory. This overrides any success flag. A result counts as replicated only with successes in both trials. A single success is mixed evidence. Report each trial and family, pairwise common solved subsets with counts and both costs, raw totals, runtimes, failed efforts, caps and coefficient peaks. No substitution of a runner-up. Report comparisons with fixed and ungated even on success. A win over wait alone cannot establish that the witness caused the gain.

Include sensitivity to the penalty at one million and one hundred million from the recorded work, and raw arithmetic means. Mark these secondary. Compare the elapsed time of the external references separately, including the incomplete graph certificate test. Do not count unsupported external answers as verified. Keep diagnostics separate. No inferential claims from correlated variants.

## Sealed inputs

The digest in INPUTS.sha256 commits the UTF-8 compact JSON from list(held()) before any solving or selection. Seeds 640000–640023 and 640100–640123 are public. A deterministic permutation scrambles items and choices. No rejection sampling by result. Each solver sees only n and the list of masks. The generator is public, so sealing here means a reproducible precommitment, without cryptographic secrecy, external timestamp or blinding.

| Trial | Six instances per row | Purpose |
|---|---|---|
| A | Alternating cliques of size five and three, r hubs from 3 to 8, gap two | Dense odd components with a single port |
| A | Same construction, alternating gaps zero and four | Feasibility and stronger obstructions |
| A | Random triples on 27–42 items, density three or four choices per item in total | Irregular exact covers |
| A | Two complete odd components with or without one crossing edge | Conventional divisibility and search |
| B | Five-vertex wheels with a common port for all outside connections, same r, gap two | Different local graph structure |
| B | Wheels, alternating gaps zero and four | Controls under altered incidence |
| B | Random four-sets on 36–56 items | Wider alternatives |
| B | Sparse tripartite triples with class sizes s−1, s+1, s for s from 8 to 13 | Additive obstruction and possible easy cases |

The two trials share design ideas. Disjoint records do not imply independent families. Triangle graphs, 120 small set systems and the bridge example are development material. No scoring from them enters either trial. Ordinary graph matching is a strong specialist alternative. HiGHS applies across all families.

## Policy and controls

V62 engine.py and verify.py are unchanged. Each standalone search has 12,000 nonterminal expansions. **mrv** uses minimum remaining choices, forced moves and caching. **parts** adds component divisibility as conventional repeated presolve. **both** applies the root mod-eight then mod-three checks. **each** repeats them recursively. **wait** is the exact V62 restart after 64 states with retained negatives, root tests only, forced moves first.

Five additional arms share an initial 64-state mrv search. A cap triggers a diagnostic, never a certificate. Try root parity, mod eight and mod three. If needed, do the following.

- **cut** splits on the minimum column and tries the same modular tests on each child until a test fails. A full cut proves no.
- **fixed** goes straight to the supplied quadratic parity construction after the root tests.
- **ungated** tries the cut arm, then the supplied quadratic construction on an unresolved child test, applied to the original instance.
- **direct** finds and checks a root signed solution first. Return its odd support if it is a valid cover. Otherwise split on the obligation with the most odd choices, breaking ties by minimum degree then index. Try modular refutations in input order. On the first unresolved child require a checked integer signed solution there. This blocks that particular one-step proof. With both witnesses, apply the supplied quadratic construction at the root.
- **guided** follows direct, but searches for a transformation of a term and one auxiliary bit using complement, XOR and union. Require exact transport of a one-hot sum and failure of the canonical extension of the root witness on a row. Independently verify the term, then try its quadratic consequences. Both the argument positions and the compiler are supplied. Direct controls for this search overhead.

The last two use a verified root witness before conditioning and a verified child witness before projecting. A child only blocks the chosen cut. Modular failure alone authorises neither switch. Proofs use the original incidence data. The projection is static over the binary field. Any unresolved new arm restarts mrv with remaining expansions and pays again for indexing, without sharing old states. This deliberately conservative implementation could be weaker than wait on reuse alone. Controls isolate some differences, not all. A negative finding applies to this implementation.

**Separate construction test.** On every guided root witness, look for an expression distinguishing the odd support from all locally legal singletons on the first offending row. Enumerate truth vectors by height with complement, XOR and union. Also test the affine-only control. No product, equation transform or disjoint-pair multiplication is offered. Cap the diagnostic at the specified inner loop threshold of 50,000 operations. Independently evaluate returned trees. Only afterwards classify the unrestricted Boolean function as a two-variable product by a truth table over its syntactic support, up to 12 leaves with distinct names. Report larger supports as unclassified. Include rounded, closed, capped and other outcomes. This diagnostic cannot help the scored method. Price it separately with its work, verification and time. No probability fitting or training cost is hidden.

## Accounting and integrity

The primary unit is an explicit proxy for work, not bit complexity. V62 charges both incidence passes, scans, states, branches, cache hits, component traversal, XOR, pivot tests, matrix entries and verification. Scalar and item or choice mask operations follow V62. Additional costs in lift.py and policy.py count indexing, set scans, scalar transformations, attempted pivots, elementary integer arithmetic, substitutions, witness checking, pivot selection, expression trials, probing, row creation, provenance and extraction. Quadratic masks charge touched widths in 64-bit words for the indicated shifts and XOR operations. The integer solver halts after a computed intermediate exceeds 64 bits, including products. Record peak bit lengths and the largest quadratic row width seen. Attempted algebra stops when extra work exceeds four million, checked at charge boundaries including completion of a modular call. This is an escalation budget, separate from the search cap. No uncharged successful projection after overflow. Fees include initial signed verification, repeated gate verification when used and trail audit at return. All completed proofs pay verification. Failed transformations, repeated indexing and search before a cap still count. Score does not charge the special diagnostic or other arms to guided.

Cost counters approximate work. They exclude interpreter overhead, allocation, hashes and serialization of experiment logs, and treat ordinary indices and small masks as single units. Integer bit inspection is tracked through growth and charged arithmetic, not hardware instruction counts. Sorting of inputs and common data preparation are outside the solver. Record engine and check nanoseconds plus certificate and diagnostic bytes where available. Wall times include implementation overhead and depend on the host. Each arm starts afresh. Auxiliary timing excludes package import. External HiGHS via SciPy uses binary bounds, exact incidence constraints, presolve, a five-second limit and 10,000-node limit. Recheck selected sets exactly. Infeasibility status lacks a portable proof here. The graph-specific comparator tests equal-neighbourhood classes as candidate Tutte sets, independently rechecking odd components. It is sufficient only. Report it with timing and coverage, outside the proxy ranking.

Run from a clean extracted directory. Hash mismatches, checker exceptions or disagreeing verified answers invalidate a trial. Stop and document the failure. Preserve failed records. Protocol changes require a new freeze and fresh held records after exposure. Interruptions may resume on the same unmodified files and matching digest. The counters and logs support independent scrutiny. No post hoc reclassification of development runs.
