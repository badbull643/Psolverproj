# CP59 recommended direction: amortized structural learning

CP58's generic typed closure has removed the paired-region AST skeleton;
however the primitive types, anchors, unit tokens, rank heuristic, finite
beam, and allocation schedule remain supplied. The learner uses positive
observed source consumption and direct marginal quote, not full source
end-to-end cost, successful transfer frequency, or a learned global policy.

1. Store a bounded price/payoff ledger for the same portable subtree and
   alternative subtree, including unsuccessful target bindings, proposals,
   proof-search failures, complete checked proof costs, and catalogue
   validation debt. Replay source observations, rather than repeatedly
   re-evaluating all source subtrees at every new frontier. Hold out one arm
   to test whether newly learned subtrees are worth their amortized cost.
2. Induce new structural relations and selector families from actual graph
   boundary evidence (nested and non-root regions), then allow them to
   compete with the existing fixed salience heuristic. Check exact occurrence
   identities and dependencies. Treat matches as hypotheses, never facts.
3. Expose mixed operations, alternate layouts, and eventually scoped or
   multivariate cases without hand-designed features. Separate literal
   translator control from truly independent task custody and G2.
4. Preserve deterministic validation, negative controls, cost ledger, exact
   proof kernel, and independent replay. Do not classify developer-exposed
   probe results as primary discovery.
