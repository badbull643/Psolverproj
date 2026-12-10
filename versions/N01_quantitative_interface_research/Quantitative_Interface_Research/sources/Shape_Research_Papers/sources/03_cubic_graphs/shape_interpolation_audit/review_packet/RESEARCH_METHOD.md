# Research method — lessons from the journey

This is a practical working agreement distilled from the session, not a theorem or a prescription for all research. The user wants plain explanations, focus on the original mathematical question, wider research when useful, and fewer long detours into auxiliary problems. Preserve rigour and source fidelity while avoiding unnecessary complexity.

## 1. Begin with the exact problem

Write the target in one or two sentences and specify the quantifiers, model, permitted operations, cost, and required scale. A statement about one execution path is not necessarily a statement about an entire shared solution. A statement about an encoding is not automatically a statement about every representation. Distinguish a proof system from an algorithmic model. In the circuit setting distinguish C (pointwise or worst-case certificate), Q (adaptive recovery), U (uniform recovery), gate count, and the cost of constructing or finding a certificate. In the graph setting distinguish optimum, LP gap, residual slack, and total proof size.

Ask of every intermediate lemma: **If true, what would it actually imply about the original target?** If the implication needs an unproved bridge, identify that bridge immediately. Do not present a large collection of necessary conditions as a solution. Use a precise dependency chain, including any loss in exponent, size, probability, or uniformity. A smaller model is useful only if the direction of simulation transfers the desired conclusion.

## 2. Counterexample-first and stop rules

Test a tempting claim on easy, deliberately constructed instances before investing in the random model or a difficult asymptotic estimate. Triangle- and pentagon-replaced cubic expanders showed why expansion, LP gaps, absence of triangles and repeated branching alone were inadequate. A matching-plus-isolates cut exposed a polynomial separator even with high root width. Maximum-set restrictions preserved exact optimum but could leave easy logarithmic components. Use the simplest example that falsifies a proposed generalisation.

Time-box a local line of investigation to one or a few focused passes. At a checkpoint, record the exact statement, what was proved, what failed, and whether a repaired statement would still imply the original objective. If a sufficient route fails, do not infer the target is false. If the bottleneck turns into an unrelated difficult conjecture, reconsider the route rather than repeatedly polishing its constants. Revisit a parked direction only with a concrete new idea or theorem that addresses the recorded obstacle. Do not delete negative results; they are useful guardrails.

Avoid spending successive stages improving a linear or restricted lower bound if the actual goal is exponential or unrestricted and there is no identified route from one to the other. The earlier PG entropy stages were useful, but refining one frontier indefinitely did not address sharing. The successful change was to seek an exact proof-system translation and then an appropriate whole-proof argument.

## 3. Look outside the immediate topic

Search for mathematical techniques by **structure**, not just by problem name. The relevant structure may be a partial order, a shared DAG, a local-to-global discrepancy, a projection hull, a conflict graph, a resource trade-off, a constraint satisfaction problem or a counting argument. Consider established methods in combinatorics, proof complexity, probability, geometry, optimisation, logic, circuit theory, coding, reconfiguration, information theory and other fields where the same pattern appears. Do not make forced analogies. Ask what exact hypotheses a method needs and verify them in our model.

Read original papers and theorem statements rather than rely on secondary summaries. Note theorem number, exact model, constants or asymptotic regime and direction of implication. A method proved for higher-degree random graphs, tree-like proofs, a stronger/weaker relaxation, or a different encoding cannot be assumed to transfer to cubic shared proofs. For external citations, preserve stable bibliographic details/URLs and quote the precise needed hypotheses; browse and check when current verification matters. Avoid priority/novelty claims based on a targeted search. If a literature premise is ambiguous, prove a sufficient replacement if possible (as with the random-cubic path-decomposability estimate), or clearly label the gap.

## 4. Simplify without discarding the difficulty

Look for an exact mathematical translation before introducing additional notation. The Chvátal translation reduced six interacting certificate operations to B/M/A; addition elimination reduced the exponential-scale question to B/M. These were meaningful because the size overhead was proved, not because the simplified model looked similar. In contrast, the fixed-cut monotone separator discarded too much information and was easy on the proposed cuts. A powerful general proof system can make lower bounds harder than necessary: use the weakest sufficient system where a known technique applies.

Track what is genuinely invariant under transformations. Exact output equality, polynomial computational equivalence and even exact forward profile preservation do not imply lower-bound transport for arbitrary new computations. The address-bypass result is a cautionary example: a logarithmic parity-block expansion can remove collective difficulty without dummy output coordinates. Always establish the required reverse simulation separately.

## 5. Count states, not just paths

The recurring hard issue in the graph problem is arbitrary sharing and forgetting. An exponential number of possible histories may all be represented by a small DAG. A bound on one path, one local operation, one jump, one transition or one particular route's probability does not automatically bound the entire proof. The candidate breakthrough uses an unavoidable potential regime, locally consistent random choices, and a fixed event for each possible stopping node that captures all traces reaching that node. The same local observation budget must accommodate the queried variables and the fixed witness. Never condition on a random selected support and then apply a fixed-set concentration estimate without justification. An adaptive query sequence requires a correct marginal-consistency argument; no global law may exist.

The abstract p/epsilon counting bound is simple; the real work is deriving its hypotheses independently from the input and rules. Do not label a circular definition of the hard region as an explanatory obstruction. For circuit obstruction completeness, explicitly fix the obstruction language and verification threshold before testing both directions.

## 6. Mathematical standards and computation

- Label every result: proved by a written argument (still subject to review), candidate theorem, conditional result, finite exhaustive check, sampled experiment, counterexample, numerical proposal, or open conjecture. Do not upgrade a candidate to an established published theorem.
- Check uniformity over all admissible solutions or graph subsets; respect adaptive choices, hidden dependence and sharing. Confirm exact parameter regimes and all rounding. A probabilistic result about random instances is not a claim about arbitrary expanders.
- Use computational search to find counterexamples, check identities, validate finite rule transformations and compare a proposed theorem with independent exact reachability. Preserve seeds, versions, source, commands and actual counts. Sampling is not exhaustive; finite checks do not prove an asymptotic theorem. Do not invent verification numbers or claim to have run a checker that has not run.
- For an apparent major result, shift from discovery to adversarial audit: reopen the exact original definitions, read external dependencies, inspect every inference, check boundary cases and write a standalone proof. Seek independent human review. Preserve a clean version before extending it. Internal replays, even many of them, are not independent verification.
- Keep historical versions rather than silently repair them. Record corrections explicitly and name the authoritative replacement. State limitations and missing evidence in the answer and checkpoint.

## 7. Communication and workflow

Use simple language first, precise equations where needed. Each investigation should finish with a concrete result or obstruction, what it means for the original problem, and one justified next step. Prefer a small number of meaningful theorems over a long list of speculative directions. The user often says “go for it”; continue the exact proposed task without re-asking answered questions. When a task is substantial, provide a concise plan and occasional meaningful updates, but perform the work in the current turn. Do not promise background progress.

Keep the broad programme balanced: protect the candidate graph proof through independent audit; develop general bottleneck mathematics; return to the exact foundational questions; test generalisations on genuinely different systems. Do not automatically make every problem another independent-set encoding. The next immediate target is fixed-input explicit-list collective avoidance, not a restart of PG or a pursuit of the stronger exponential graph conjecture at all costs.

Use the checkpoint format: question/model; exact result; proof/dependencies; counterexamples and scope; reproducible checks if actually performed; implications; next focused task. If no new result, say so and document the obstruction. Save updated files and never claim unverified download paths. Before relying on prior work, open the relevant archived file rather than a chat summary alone.
