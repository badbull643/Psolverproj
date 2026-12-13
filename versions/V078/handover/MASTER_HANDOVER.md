# Shape of a Problem · Continue after V78

**For Daniel · 13 December 2026**

V78 is the first **frozen** test of the V77 ideas on problems the engine's author did not choose. Your collaborator picked four problems from a shortlist: Costas arrays, no-three-in-line, sets without geometric progressions, and binary covering codes. The protocol and code hashes were fixed before any evaluation run. Deviations are logged openly. Qwen stays paused and the human pilot stays with you.

## Results in brief

- **Decisions (H1): pass.** The invariance-gap routine and the move registry made the pre-registered call on all four problems. The quotient move was correctly blocked on all four. *Caveat:* the predictions were written by the author, not by you.
- **Value (H2): pass on two, no difference on two.**
  - **No-three-in-line:** orbit languages of the square's symmetry group beat direct search at every size, and beat the row-wise specialist at n = 12 (24, optimal, against 22) and n = 16 (30 against 26).
  - **Costas arrays:** they beat direct search, but lost to the specialist.
  - **Covering codes:** direct search was already instant.
  - **Geometric progressions:** no move applied.
- **Ablation (H4), post hoc reading:** orbit languages are **core**. Stabilizer descent and the size witness were **dead weight** on these problems. The quotient, residues and certificates were **untested**, because they were never executable.
- **Protocol flaw:** the frozen rules had no timing tolerance. Both readings are published. See V78/DEVIATIONS.md.
- **Registry findings:**
  - The certificate requirement is too loose.
  - Gaps from a grid boundary, and multiplicative gaps, have no registered move.

Claims and boundaries: [CLAIM_LEDGER](V78/CLAIM_LEDGER.tsv).

## Proposed next steps

1. **Tighten the registry.** Certificates should require explicit forbidden configurations. Add a timing tolerance to the protocol template.
2. **V79a:** propose the two missing moves (a grid quotient Z² → Z_p², and a multiplicative change of variables) with conditions. Test them under a new frozen protocol on problems chosen by you.
3. **Construct then repair** on Costas arrays, combining orbit languages with the specialist.
4. **V79b:** the frozen implication experiment from the V76 handover, still open.

## Suggested opening request for a new session

Read START_HERE.md, MASTER_HANDOVER.md, the unchanged guide, the V78 report, protocol, deviations and claim ledger. Continue Shape of a Problem: tighten the registry as listed, then freeze a V79 protocol testing the two missing moves on problems chosen by Daniel, with a fixed timing tolerance. Preserve baselines, cost accounting and negative results. Leave Qwen paused and the human pilot with Daniel. Create a reproducible checkpoint.
