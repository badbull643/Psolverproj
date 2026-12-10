# The Shape of a Problem — quantitative interface consequence calculus
## Standalone theoretical branch savepoint (10 December 2026)

This is a focused continuation of the N223 archive, not a replacement for it and not an official N224 engine checkpoint. It preserves the mathematical investigation conducted in the chat after N223, with source documents copied unchanged from the original archive. The original N223 plan for Qwen experiments is separate and has not been executed here.

### Read in order
1. `HANDOVER.md` — instructions for a new research conversation.
2. `THEOREM_NOTES.md` — definitions and proof reconstructions for all main results.
3. `OPEN_PROBLEMS.md` — current mathematical frontier and suggested next steps.
4. `CLAIM_LEDGER.tsv` — precise claim status and dependencies.
5. `sources/` — original manuscripts and research notes, including Paper 03 and N179/N180/N182/N212/N223.
6. `SOURCE_INDEX.tsv` and `SHA256SUMS.txt` — provenance and file integrity.

### Core question
Given two theories with a shared Boolean interface, how much information must their individually sound consequences involve, how many messages must they exchange, and how costly is the representation of those messages? Can conservative vocabulary extensions reduce these costs?

For the canonical clique–colouring pair, let M be the host vertex count, k the clique size, m = binom(M,2), A = binom(k,2). In Paper 03's parameter regime k = floor((M/log_2 M)^(2/3)/8), for sufficiently large M:
- Minimum feasible message width is A.
- For A <= d <= M²/(32k), log B_d* and log R_d* both equal (1+o(1)) k log(M/k), uniformly in d.
- The conversation derives W_2=W_3=m, W_4=m-1 (with stated finite parameter hypotheses); the first strict width reduction is four messages.
- For r>=2, k>=2(r-1)+1, M-k>=r-1, W_r>=m-9(r-1)^2. Thus the width deficit for fixed r stays bounded as the graph parameters grow.
- The current asymptotic gap for the limiting deficit D(r) is Omega(log r) versus O(r²).

All chat-derived theorems are draft mathematical results with self-contained proof arguments, **not independently reviewed or Lean-verified**. Do not assert novelty. The archive contains inherited checks and logs, not verification of the new branch. The new proofs have been reconstructed into a compact research note rather than reproducing a verbatim chat transcript. A failed general width upper bound is recorded explicitly; do not reinstate it without proof.

The central bounds apply to explicitly specified consequence transcripts on the host-edge interface. They are not automatically bounds on arbitrary Cutting Planes, general-disjunction branch-and-bound, or natural cubic-graph proof width. A proof-system extraction theorem is a major open problem.
