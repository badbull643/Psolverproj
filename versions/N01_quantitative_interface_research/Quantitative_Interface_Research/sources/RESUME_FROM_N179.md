# START HERE — N179
Read RESEARCH_STRATEGY_GUIDE.md. It now has **section 11: the user-approved change of priorities**. Olympiad transfers and Qwen tests are paused, the main line is generalising the consequence calculus with the roadmap N179–N183, and a focus guard applies. Then read continuation/N179_consequence_operators/N179_RESEARCH_NOTE.md.

Inheritance: all 2468 N178 checksum entries verified; the N178 front matter and the previous guide are preserved in history/N178_at_N179. No new Qwen inference.

## N179 question
Which N171–N177 constructions hold for arbitrary statements and semantics?

## Answers
- **T1:** hidden overlap is empty iff the alphabet hull commutes with intersection. It never arises when the hypotheses are expressible in the alphabet.
- **T1′:** every missed joint consequence is either a rule gap (rules incomplete for the semantics, the integrality-type gap) or an alphabet gap.
- **T2:** load-bearing hypotheses lie in every minimal sufficient subset; relevant ones lie in some.
- **T3:** mixed derivative = synergy − redundancy, via the modular law.
  - A zero mixed derivative can hide an interaction (constructed example with S = R = 1).
  - With a complete alphabet, synergy is 0.
  - Barrier: cone (inequality) consequence lattices are non-modular, so no valuation gives this decomposition exactly.
- **T4:** there is no smallest sufficient alphabet in general; the linear minimum is given by dimension.
- **T5:** symmetry reduction holds in general.

The audit table in the note marks each earlier result as general, linear/modular-only, or cone/semantics-specific. The check script tests.py covers about 2,000 random finite systems with 0 failures, in 1 s. Results are elementary and the base framework is established; no novelty claim.

## Next: N180 (roadmap)
Interface consequences: the alphabet is the shared vocabulary.
- Questions: Craig interpolation; when the exchange is finite or small; its relation to N147/N151 interface and communication measures.
- Build: one combinator over two existing engines that reports rule and alphabet gaps separately.

Keep it scoped. Positive-upper-slack conjecture open.
