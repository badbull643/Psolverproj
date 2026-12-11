# N180 — Interface consequences: what must cross a shared vocabulary

## Question
This is roadmap step 2 (guide §11). Two theories T and U share only an interface vocabulary. N180 asks three things:
- When is the joint consequence set F(T ∪ U) recovered by exchanging interface consequences?
- What exactly must cross?
- What happens when the interface alphabet is restricted?

Scope:
- Finite extensional semantics, plus a linear (Goursat) case and one mixed real/integer demo through the N177 engine.
- No new engine beyond a trivial integer enumerator in the demo.
- No olympiad or Qwen work.
- All 2480 N179 checksum entries verified on inheritance.

## 1. Setting
Models are triples (x, z, y):
- x is private to T, y is private to U, and z is shared.
- T is a relation R_T ⊆ X×Z, and U is a relation R_U ⊆ Z×Y.
- **Product semantics** means no background constraint links x and y except through z. This is the semantic content of "disjoint private vocabularies".
- K_T = π_Z(R_T) and K_U = π_Z(R_U) are the interface projections.
- R_T[S] is the set of private T-values compatible with some z ∈ S.
- An interface alphabet A is a family of statements about z, with hull operator H_A, as in N179.

## 2. Results
**I1 (exchange theorem; semantic interpolation).** Under product semantics, for every statement φ about (x, z):

  T ∪ U ⊨ φ iff T ∪ {z ∈ K_U} ⊨ φ.

*Proof.* The (x,z)-projection of Mod(T∪U) is R_T ∩ (X × K_U), because y is free given z. ∎

If T ∪ U is inconsistent, then I = "z ∈ K_T" is an interpolant: T ⊨ I, and U ∪ {I} is inconsistent.

This is the semantic core of Craig interpolation and of Nelson–Oppen-style combination. In a syntactic logic the remaining difficulty is whether the language can *express* K_U, and that difficulty is exactly the alphabet question below.

The product assumption is necessary. Constructed example: T says x = 0, U says y = 1, a background constraint says x = y, and the interface has one point. The joint theory is inconsistent, yet the interface exchange still allows x = 0. In random checks the exchange failed in 95 of 500 cases with a random background relation.

**I2 (exactly what must cross).** Fix T and let U vary. For queries about x, U's only relevant content is the class of K_U under

  S ~ S′ iff R_T[S] = R_T[S′].

- Each class has a largest member, the T-closure cl_T(S) = {z : R_T[z] ⊆ R_T[S]}.
- The number of classes is the number of distinct images. This is exactly **N147's residual-equivalence count** for the one-way task (U's interface information → T's consequences), so N147's communication measure is the size of the consequence-relevant interface quotient.
- An alphabet A is **T-sufficient** when sending H_A(K_U) always gives the same x-consequences as U itself.

*Theorem.* A is T-sufficient **iff** every T-closed set is A-closed (an intersection of A-statements).

*Proof.*
- If H_A(S) ⊇ S, then R_T[H_A S] = R_T[S] iff H_A(S) ⊆ cl_T(S).
- (⇐) cl_T(S) is A-closed and contains S, so H_A(S) ⊆ cl_T(S).
- (⇒) Apply sufficiency to S = cl_T(S): H_A(cl_T S) ⊆ cl_T(cl_T S) = cl_T S. ∎

*Canonical alphabet.* Every T-closed set is an intersection of the **incompatibility statements**

  N_x = "z is incompatible with private value x" = {z : (x,z) ∉ R_T}, one per x,

because {z : R_T[z] ⊆ P} = ⋂_{x∉P} N_x. So {N_x} is always sufficient, and every sufficient alphabet must express its meet-irreducible members.

In logical terms, what must cross is exactly the family of statements "¬∃ completion of T with private value x". These are the T-relevant interpolant shapes, and they depend on T and on the query, consistent with N147's task-relative profiles.

**I3 (restricted alphabets: iterated exchange).** Both sides now exchange only A-statements, starting from H₀ = Z:

  H_{k+1} = H_A(K_T ∩ H_k) ∩ H_A(K_U ∩ H_k).

- *Sound and terminating.* H_A(K_T ∩ K_U) ⊆ H_k for every k, by induction. The sequence descends, so it stops within the length of a chain of A-closed sets.
- *Complete* when the fixpoint H* equals H_A(K_T ∩ K_U). By N179 T1, the first round is complete iff the hull commutes with intersection on (K_T, K_U).
- *Theorem (expressible side).* If K_T is A-closed, the exchange is complete after two rounds.
  - Proof: H₁ = K_T ∩ H_A(K_U) is A-closed. So H₂ = H_A(K_T ∩ H_A K_U) ∩ H_A(K_T ∩ K_U) = H_A(K_T ∩ K_U). ∎
  - This is the semantic analogue of Nelson–Oppen completeness for theories whose interface content is expressible (convex) in the exchanged literals.
- *Iteration strictly beats one round.* Interval alphabet with K_T = {0,2,4} and K_U = {1,3}:
  - no single interval interpolant exists in either direction;
  - the exchange goes [0,4] → [1,3] → {2} → ∅, detecting the inconsistency in 3 rounds.
- *Incompleteness repaired by a richer alphabet.* With K_T = {(0,1),(1,0)} and K_U = {(0,0),(1,1)}:
  - boxes stall at [0,1]² although the joint theory is inconsistent;
  - affine equalities (z₁+z₂ = 1 against z₁ = z₂) detect it.
  - So whether the exchange is complete is decided by the choice of interface alphabet, the N179 alphabet gap moved to the interface.

**I4 (linear interfaces: Goursat coupling = message size).** Let T be a subspace V ⊆ X ⊕ Z and U impose z ∈ P, a subspace. Define

  c(T) = dim π_Z V − dim(V ∩ Z) = dim π_X V − dim(V ∩ X).

The two expressions agree by Goursat's lemma: V induces an isomorphism π_X V/(V∩X) ≅ π_Z V/(V∩Z).

*Theorem.*
- U's effect on T's x-consequences depends only on (P ∩ π_Z V) + (V ∩ Z).
- **At most c(T) interface equalities** reproduce it.
- **c(T) are necessary** when U forces z = 0.

*Proof.* Through the Goursat isomorphism, subspaces of the quotient π_Z V/(V∩Z) correspond injectively to effects. Any message needs as many independent functionals on the quotient as its codimension, and that is at most c, with equality at P = 0. ∎

So the linear interface width is the coupling rank. This is the linear form of I2 and agrees with N147's rank theorem. It is a standard fact, restated in consequence terms.

## 3. Mixed real/integer demo (`mixed_demo.py`)
- T is the integer side: z = 2x + 1 with x, z integers. U is the real side: z = y² and z + y² ≤ 3. They share only z, and the interface alphabet is intervals for z.
- The round trip:
  1. U sends 0 ≤ z ≤ 3/2. Both bounds come from N177's best_bound and are replayed by the independent N177 verifier. The lower bound 0 is attained. The upper bound is attained only at the irrational point y² = 3/2, so the engine does not mark it as attained.
  2. T's integer side enumerates the odd integers in [0, 3/2], finds only z = 1, and sends z = 1.
  3. U certifies y² − 1 = 0 by the real-radical route (verified).
- Exact controls: U alone allows z = 1/4 (with y = 1/2), and T alone allows z = 3. So z = 1 is a genuine joint consequence that neither side derives alone.
- In N179's terms, the real engine has a rule gap for integer models. The interface exchange closes it by sending the problem to the engine that can reason about integrality. Runtime: 0.6 s.

## 4. Finite checks (`tests.py`, seed 180, 5.7 s)
- **I1:** 500/500 exact exchanges. 100 inconsistent cases, all with a valid interpolant. The background-coupled control failed in 95 cases, as expected.
- **I2:**
  - the sufficiency criterion held in 250/250 cases with random alphabets, 86 of them sufficient;
  - the incompatibility alphabet was sufficient in 250/250;
  - the closed-set count equalled the residual count in 250/250;
  - deleting a meet-irreducible closed set broke sufficiency in 520/520 tests. These are consistency checks of the criterion, not independent evidence.
- **I3, box alphabet** (300 cases on 3×3 and 4×4 grids):

  | quantity | count |
  |---|---|
  | sound | 300 |
  | complete | 188 |
  | complete after one round | 105 |
  | iteration strictly better than one round | 94 |
  | inconsistent cases detected | 33 of 37 |
  | expressible-side cases complete within 2 rounds | 53 of 53 |
  | maximum rounds | 5 |

- **I3, affine alphabet** (150 cases): 150 sound, 85 complete, 68 complete after one round, 17 strictly improved by iteration, 14 of 17 inconsistent cases detected, 24 of 24 expressible-side cases complete.
- **I4:** 120/120 Goursat symmetry; reduced messages reproduce the effect in 120/120, always with at most c equalities, and exactly c when U forces z = 0. Maximum c was 3.

## 5. Limitations and literature
- Craig interpolation, Nelson–Oppen combination (convexity, stable infiniteness), Goursat's lemma, formal concept analysis closures and one-way communication / residual equivalence are all established.
- The candidate contributions are only the consequence-theoretic packaging:
  - sufficiency of an interface alphabet ⟺ it expresses every T-closed set, with the incompatibility statements as the canonical alphabet;
  - the identification of N147's residual count with that closure system;
  - the expressible-side two-round completeness;
  - the linear width = Goursat coupling.
- No novelty claim; no literature search beyond orientation; no independent review.
- Product semantics is required, and the counterexample shows why.
- The demo is one constructed example. The integer side is a bounded enumerator, not a general integer engine.
- Syntactic expressibility (whether a real language can write N_x) is not addressed. That is where quantifiers enter, which is N181.

## 6. Next (N181, roadmap)
The incompatibility statements N_x are existential: "no completion of T with value x". For quantified statements and functional equations, F(T) is generated by substitution and instantiation closure with a budget. Questions:
- Which interface statements are expressible at budget d?
- Does the I3 exchange still terminate?

Deferred, not started: interface alphabets for inequality cones (the N179 non-modularity barrier), and multi-party / tree interfaces (the N147 tree setting).
