# V100 · Literature audit (required by DIRECTION_AT_V65 before any novelty claim)

13 December 2026 · A short, honest map, not an exhaustive search.

**Verification status.**
- Marked ✓: verified by a web search in this session.
- Marked ○: cited from memory as well-known works, and not re-checked here.

| Project idea | Closest established work | Overlap | What, if anything, differs here |
|---|---|---|---|
| Separability certificates (V98), output transformations, recursive simplification on the Feynman laws | **AI Feynman** (Udrescu & Tegmark, *Science Advances* 6:eaay2631, 2020) ✓; AI Feynman 2.0 (Udrescu et al., NeurIPS 2020, "graph modularity", generalised symmetries) ○ | **Large.** AI Feynman tests additive and multiplicative separability, tries transformations of y, and recurses on the same Feynman database we use (PMLB carries it). | It doesn't sort failures into certified and uncertified. It doesn't generate operations from the certificate. It doesn't use a family-free test before climbing a level. It keeps no cross-problem library. Its recovery rates are far higher than ours, so **no claim of better symbolic regression**. |
| Operations and relations as objects, determining each other | **Polymorphisms and clones**, the Galois connection Pol–Inv (Geiger 1968; Bodnarčuk et al. 1969 ○; the modern CSP use by Jeavons 1998 ✓; the Bulatov 2017 and Zhuk 2020 dichotomy proofs ○) | **Conceptual.** This is the precise mathematical form of "the operations that preserve a problem's relations determine its structure". Symmetry (automorphisms) is its unary part. | V100 does not use clone theory. A natural next step is to treat the polymorphisms of a combinatorial problem as the level-2 objects of the earlier engines (V86–V95), generalising automorphisms. |
| Laws of the engine's own operations (V98 self-application) | **QuickSpec** (Claessen, Smallbone & Hughes, TAP 2010) ○; **HR** (Colton, 2002) ○; **Graffiti** (Fajtlowicz, 1988) ○ | **Large** for V98's containment discovery, which is a tiny QuickSpec-like pass. | Ours is used to prune the search, not to report conjectures. |
| A library of reusable found objects | **DreamCoder** (Ellis et al., PLDI 2021) ○ (already cited in the archive) | **Large** in spirit. | Ours stores objects only after certified, extrapolation-checked recovery. The library is tiny, and V100 measures object reuse separately from procedure reuse. |
| Refining the representation when a certified obstruction survives | **Counterexample-guided abstraction refinement** (Clarke et al., CAV 2000) ○ (cited in the archive) | **Large** as a pattern. | Our refinements change the operation vocabulary (levels), not a predicate abstraction. |
| Family-free bridge certificate | **Thomsen condition** (additive conjoint measurement, Krantz, Luce, Suppes & Tversky 1971 ✓ via the condition's statement; web geometry, hexagonal 3-webs, Blaschke ✓) | **Total** for the certificate itself, which is classical. | Only its use as a stop rule for climbing a level of operations is the project's synthesis. |
| Interaction profiles | **Walsh/ANOVA interaction analysis**; Friedman's H-statistic ○ | **Partial.** | The project's profile records exact separability types (additive, multiplicative, quasi-sum, none), not variance shares. |
| Escalating certificate hierarchies | **Sherali–Adams, polynomial calculus and Nullstellensatz degrees; Weisfeiler–Leman** ○ (listed in DIRECTION_AT_V65) | **Large** for the combinatorial engines' rung structure. | Not used in V100. The cost-of-the-next-rung question is still open, and these known hierarchies already carry known costs, so any claim must be narrowed to choosing *where* to apply them. |

## Consequences for claims

1. **No novelty claim** for the separability tests, the Thomsen certificate, output transformations, library reuse or abstraction refinement. Each is established.
2. **What remains a possible contribution is the combination.** That means:
   - failures classified into four kinds, two of them certified;
   - operations generated from the certificate;
   - a family-free certificate deciding whether to climb a level;
   - library reuse measured separately.

   Even this synthesis needs an independent search before any priority claim.
3. **AI Feynman is the obvious baseline for law discovery.** Its published results on the Feynman database would beat every engine version here. A fair comparison would run it on the same sampled data and the same extrapolation scoring. That has not been done; it is listed as an open item.
