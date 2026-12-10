# Prompt for continuing in a new chat

Upload this ZIP and give the assistant the following instruction:

> Continue the theoretical research branch of The Shape of a Problem from this savepoint. Read START_HERE.md, THEOREM_NOTES.md, CLAIM_LEDGER.tsv and OPEN_PROBLEMS.md, then consult the included original N180 and Paper 03 manuscripts. Treat this as a serious mathematical investigation, not a discussion of how impressive the project is. Use precise definitions, quantifiers, explicit hypotheses and rigorous proofs. Begin by auditing the existing arguments relevant to the next objective; distinguish established internal propositions from conjectures and known external results. Then investigate the exact five-message width deficit D(5) for large k and M-k, or derive a stronger general bound if the five-message analysis naturally leads to one. Attempt matching constructions and lower bounds. If an argument fails, retain the gap or counterexample and do not claim a theorem. Keep representation, derivation, search and verification costs separate. Do not assume the new results are original; compare with decision lists, interpolation and related extremal graph results when relevant. Preserve negative results. Do not conflate this theoretical branch with the planned N224 Qwen experiment. Update the theorem ledger and open problems after each investigation.

## Working conventions
- Base model: finite product semantics, Z={0,1}^m, disjoint nonempty interface projections P,Q.
- Unless explicitly varied, P sends increasing predicates and Q sends decreasing predicates; soundness is local relative to the surviving set.
- Count the terminal zero message in the message budget. Width is the number of essential ORIGINAL coordinates, not the size of a named vocabulary.
- Circuit cost is minimum gate count in binary monotone Boolean or binary monotone real circuits with Boolean outputs; each oriented message is charged separately plus one unit per message.
- Inherited source results are not new chat theorems. All new claims should be labeled proof draft / checked / refuted / open, as appropriate. Finite checks supplement but do not replace proofs.
- Before treating an exact value as established, audit the mixed-form arguments and all endpoint conditions. A smaller support does not imply a smaller circuit or faster search.
