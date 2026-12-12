# V69 · Fixed moves, changing obligations

- Strands A and B with transfer. Treat the researcher's two-part idea as a hypothesis.
- Does a specific failure identify a useful next question or expression under the same grammar?
- Narrow the claim if conventional closure or balanced questions match the result, if the inferred objective only works with a promise, or if a shorter expression does not pay for search.
- One frozen grid. No tuning on scored tasks. Keep both controls and all failures. No Qwen or human study.

## Problem

Inputs are anonymous states, two labelled functions on them and one binary observation. Ask which states the requested output should treat as interchangeable. No winning word, parity combination, partition, domain name, latent coordinates or number of classes goes to the learner. A simulated teacher answers same or different for an unordered pair. Each learner receives the same two paid pair answers first. The teacher uses a precomputed label array, and every answer costs one comparison of two labels. Count input generation independently, measure setup, answering time and solver plus verifier time. The price of a real human answer is unknown.

The supplied moves are observe, follow an arrow, compose, compare, cancel by binary addition, collect answers in a tuple and group equal tuples. Repetitions are allowed. A tuple may be empty. The in-model promise is that some such tuple induces the hidden partition. All conclusions relying on that promise must say so. Do not treat an unobserved alternative outside the grammar as disproved.

## Grid

Three encodings and widths 4, 5, 6, each with three independent presentations and five requested ranks 0,1,2,d−1,d. This gives 135 main tasks on 27 presentations. The domains are binary configurations with coordinate moves, edges of a complete graph with vertex moves and an incidence observation, and small deterministic machines with two transitions and an accepting bit. The machine generator conditions on full observable dimension modulo constants. The first two use all points and the fixed-weight slice respectively. The machine and the other families share a deliberately chosen binary interface. Ranks include indiscrete and singleton partitions. Presentations, names and task order are seeded. Related tasks are not independent observations.

Generate objectives in separate coordinates. A rank is a property of the teacher's construction, withheld at inference. Include different generating lists for the same objective. Controls are literal contradictory data, an overt impossible grouping of a pair with a repeated difference, and a silent version of that out-of-language target with only ordinary seed examples. Each outside target joins one pair in the cube and leaves every other state alone. Score controls separately. They are chosen before queries.

## I · Learning the preservation rule

Compute the complete feature span by ordinary forward linear algebra. Compare policies with the same first two examples. Evaluate after 12 total paid answers including the two examples, abstaining on remaining ambiguity and reporting inconsistency when proved. Continue from that exact state to certification or a hard limit of 64 answers. Every semantic conclusion under the promise uses exact agreement of all compatible partitions. Keep a witness pair and two compatible interpretations at the budget boundary where undecided. Keep the actual question trace and all statuses.

1. Plain equivalence closure, with no grammar promise. Maintain equal components and explicit disequalities. Ask the first undecided pair. This is also the strict mode on silent controls.
2. Implicit version space using linear closure, first unresolved pair in lexicographic order.
3. The same implicit solver, choosing the largest bucket of unresolved pairs with the same residual difference.
4. Failure-guided. Choose the question that would resolve the most pending pairs if answered equal, counting both the question's bucket and all buckets whose differences would become identified with a past different answer. Tie by direct bucket size, then first occurrence. Uses no hidden prior.
5. Generalized binary search, maximizing the smaller answer class across distinct compatible partitions, then first pair. Count each partition once. Use a precomputed finite catalogue per presentation, report its generation and charge separately for reuse. No lookahead into the teacher.

Primary question endpoint is the number of exact on-model partitions identified at 12. Secondary endpoints are paid comparisons to completion, comparisons above the target-specific minimum, timings and verification. Include ties. No assumed ranking by one composite score. Compare against the strongest conventional method. Record the additional cost of obtaining unconditional confirmation from a restricted transcript. No claim of optimal adaptive choice.

## II · Constructing an expression from failure

Isolate construction by handing every arm the same full required relation. No further teacher calls. In a real pipeline the relation would have to be learned. Reuse the forward basis from I as an explicit baseline, with its prior cost shown. Separately compare cold construction on the same input. Every arm may combine its generated columns by arbitrary binary addition and tuple formation. All stop on a verified expression or give a budget exit or impossibility certificate.

- Generic breadth-first word search. Keep distinct observed columns up to complement. Test after each new column.
- Conventional forward basis expansion. Retain only independent columns modulo constants, test incrementally. Also measure full forward saturation and one final solve.
- Guided repair. Given a failed representation, combine required pair comparisons to make a parity witness vanishing on all current columns. Follow that obligation through the actions in shortest-first order, pruning linearly dependent obligations. Append the first word that breaks it and repeat. Record unsuccessful searches and the exact word and witness at each step.

All begin with the raw observation. The requested object is a tuple giving the correct partition. Measure maximum required word depth, word applications, all inspected obligations, output size, verification and wall time. Use a 4,096 action application limit per cold solve and depth at most the state count. Test depths independently. Charge all partial work. Raw word length counts action steps. The grammar and linear models were chosen by the experimenter. Generation of an arbitrary new mathematical language is outside scope.

The finite data, learners, teacher, solver and verifier are separate modules. Digests are local integrity records. Inspect errors as failures and document any implementation changes. Exact finite checks supplement, and never replace, proofs.
