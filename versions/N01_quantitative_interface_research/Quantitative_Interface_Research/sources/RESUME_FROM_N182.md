# START HERE — N182
Read RESEARCH_STRATEGY_GUIDE.md first (section 11: roadmap and focus guard; olympiad and Qwen testing paused). Then read continuation/N182_lemma_value/N182_RESEARCH_NOTE.md. All 2506 N181 checksum entries verified on inheritance; the N181 front matter is in history/N181_at_N182. No new Qwen inference.

## N182 question
When is a lemma worth having, under which cost model, and can its value be computed mechanically?

## Answers
- **V1:** under closure-style costs (fewest axioms, with free reuse), no lemma ever has positive value. Value needs search costs or tree-like costs.
- **V2:** under search cost, value tracks reach, not difficulty.
  - A lemma that only restates a base instance with the same points cannot help: f(2x) = 2f(x) has value −660.
  - The logically trivial f(x/2) = f(x)/2 is the most valuable lemma (+32,916), because it lets the search reach new points.
- **V3:** lemma interactions have both signs (22 negative and 6 positive of 28 pairs), so value depends on context and greedy selection carries no guarantee.
- **V4:** universal lemmas amortise; ground lemmas barely help.

The lemma values are measurements on one functional equation (Cauchy) with 18 chosen queries. No novelty claim.

## Next: N183 (roadmap)
Consolidated manuscript of N179–N182 with N171–N177 as instances. Consolidation only. Open questions to carry: universal-consequence completeness, interface alphabets for cones, lemma generation. Positive-upper-slack conjecture open.
