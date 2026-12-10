# START HERE — N212
Read RESEARCH_STRATEGY_GUIDE.md (section 11), N211's CONCRETE_CORE.md, then
**continuation/N212_definition_search/ALGORITHMS.md**. All N211 checksums were verified on inheritance; N211 front
matter is in history/N211_at_N212. No Qwen inference.

## N212 result (user: make the definition-search idea concrete; design theoretical algorithms)
- **DEFSEARCH:** find F₁, …, F_k ∈ G with certified schema facts D_F such that T, D_F ⊢_𝓡 q.
  - Without fixed schemas and a bounded certifier the problem is trivial (Prop 1.2).
- **Refinement is set cover:** facts must exclude every abstract countermodel (Prop 2.2), and genuine countermodels
  refute (Prop 2.1).
- **CEGAR-Def:**
  - sound;
  - terminates in at most min(|C0|, |pool|) rounds;
  - never OPEN when an exact fact exists;
  - greedy ratio selection is H(n)-approximate.
- **Residue fragment F1, implemented:**
  - 5 proved, 1 correctly refuted;
  - X6 needed a joint parity relation, which in effect introduces the parities of x and y;
  - Lean-checked: generalize + omega.
- **Five operators:** each has PROPOSE / schema / certifier / exact-fact specifications. Only residue is implemented.

## Next (user to choose)
1. Theory: fragments F2 (residues plus sign cells) and F3 (valuations), extending the decision results.
2. H2: countermodel-ratio selection against fixed, random and shared-cache baselines on generated F1/F2 instances.
3. H1: operator PROPOSE on the 9 atlas problems.
