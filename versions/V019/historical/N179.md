# N179 — General consequence operators: what survives from N171–N177

## Question
Which constructions from the consequence-calculus fragments (N171–N177) are properties of **consequence itself**, holding for arbitrary statements and semantics? Which need extra structure (linear, modular, cone) or a particular semantics? This is the first step of the user-approved roadmap (guide §11). Scope is deliberately narrow: definitions, five general results with proofs, two constructed counterexamples, an audit table and a small executable check. No new engine, no olympiad or Qwen work. Inherited N178 archive: 2468/2468 checksum entries verified.

## 1. Framework
A **consequence system** is (Σ, 𝓜, ⊨): statements, models and a satisfaction relation. Any language and semantics qualifies: Boolean, integer, real, geometric, quantified or mixed.
- Mod(T) = {m : m ⊨ every t ∈ T}.
- Th(K) = {φ : every m ∈ K satisfies φ}.
- F(T) = Th(Mod T).

This is Tarski's consequence operator, a closure operator; it was already used in N172. (Mod, Th) is a Galois connection. Its closed theories and closed model classes correspond bijectively and order-reversingly. This is the extent/intent duality of formal concept analysis (Ganter–Wille).

An **alphabet** A ⊆ Σ is the language consequences are recorded in:
- F_A(T) = F(T) ∩ A;
- the A-hull of a model class is H_A(K) = Mod(Th(K) ∩ A), the models no A-consequence of K can exclude;
- Cl_A(S) = F(S) ∩ A for S ⊆ A is semantic reasoning carried out inside the alphabet.

A **derivation rule system** R is any sound closure R(S) ⊆ Cl_A(S) on A-statements, for example linear combination, the SOS preorder at degree d, or resolution. Budgets give graded systems R_d. These are not needed below.

## 2. Results
**T1 (hidden overlap is a property of the alphabet).**
- *Definition.* For arbitrary T, U ⊆ Σ, the hidden overlap is O_A(T,U) = F_A(T∪U) \ Cl_A(F_A(T) ∪ F_A(U)): the joint A-consequences that A-reasoning cannot recover from the two separate A-consequence sets.
- *Theorem.* O_A(T,U) = ∅ **iff** H_A(Mod T ∩ Mod U) = H_A(Mod T) ∩ H_A(Mod U).
- *Proof.* Mod(F_A T) = H_A(Mod T), so Cl_A(F_A T ∪ F_A U) = Th_A(H_A(Mod T) ∩ H_A(Mod U)). Similarly F_A(T∪U) = Th_A(Mod T ∩ Mod U) = Th_A(H_A(Mod T ∩ Mod U)). Both model classes are A-closed: an intersection of A-closed classes is the Mod of a union of A-statements. Th_A is injective on A-closed classes, and H_A(K₁ ∩ K₂) ⊆ H_A(K₁) ∩ H_A(K₂) always. ∎
- *Corollary.* If T, U ⊆ A, there is never hidden overlap.
- *Reading.* Hidden overlap exists only because the hypotheses are not expressible in the alphabet. It measures how badly the alphabet's hull fails to commute with conjunction. The N172 duality is the special case where A is a set of linear feature equalities, so that H_A is preimage-of-span.

**T1′ (two kinds of missed joint consequence).** For any sound rule system R inside A:

  R(F_A T ∪ F_A U) ⊆ Cl_A(F_A T ∪ F_A U) ⊆ F_A(T∪U).

So every joint consequence an engine misses is exactly one of two kinds:
- a **rule gap**: the rules are incomplete for the semantics on this model class;
- an **alphabet gap**: the T1 hull non-commutation.

For linear alphabets with R = linear span:
- the rule gap is dim(U_T ∩ U_U) − dim span{v(m) : v(m) ∈ U_T ∩ U_U}, where U is the span of the evaluation vectors;
- it is positive only when the model set is too sparse to realise vectors in the intersection, which is the integrality phenomenon that cutting planes address for integer models.

Constructed example: models a = (1,0,0), b = (0,1,0), c = (1,1,1), d = (0,0,1), with T true on {a,b} and U true on {c,d}. Then dim W(T)+W(U) = 2, dim Cl = 3 and dim W(TU) = 3: a rule gap of 1 and no alphabet gap. The N172 pair x ≤ 0, x ≥ 0 with alphabet {x} is the opposite pure case: dims 0, 0, 1.

**T2 (load-bearing and relevance; no structure needed).** For φ ∈ F(T) with T finite:
- t is load-bearing (φ ∉ F(T∖{t})) **iff** t lies in every inclusion-minimal sufficient subset of T;
- t is relevant iff it lies in some minimal sufficient subset.

*Proof.* If t is missing from some minimal sufficient S, then S ⊆ T∖{t} already entails φ. If T∖{t} entails φ, it contains a minimal sufficient subset without t. ∎

So N177's countermodel test detects only necessity. Relevance can be strictly larger: it was in 126 of the 400 random cases. This is the minimal-unsatisfiable-core / hitting-set duality (Reiter; Liffiton–Sakallah), and fully general.

**T3 (derivatives: synergy minus redundancy, which needs modularity).** Let closed A-theories carry a dimension r. Take the linear case, where they are subspaces W(·), combined by sum and meet by intersection. Define the mixed derivative

  δ(T;U,V) = r W(TUV) − r W(TU) − r W(TV) + r W(T).

Then δ = **S − R**, where:
- synergy S = dim W(TUV) − dim(W(TU) + W(TV)) ≥ 0, the joint consequences neither extension yields alone;
- redundancy R = dim(W(TU) ∩ W(TV)) − dim W(T) ≥ 0, the consequences either extension yields.

*Proof.* Apply the modular law dim(X+Y) + dim(X∩Y) = dim X + dim Y to X = W(TU), Y = W(TV). ∎

Consequences:
- This explains N171's negative mixed derivatives (redundancy).
- A **zero mixed derivative does not mean no interaction.** Constructed example: synergy in x (x ≤ 0 meets x ≥ 0) and redundancy in y (both force y = 0) give δ = 0 with S = R = 1.
- The structure is the same as co-information / interaction information in information theory, which can also be negative. This is an analogy, not a claim about entropy.

*Corollary (complete alphabet).* If A can express the hypotheses (for example the full model-indicator alphabet), T1 gives S = 0, so δ = −R ≤ 0. Positive mixed derivatives come **only** from alphabet restriction. This is the general form of N172's remark that full-indicator mixed differences detect only shared exclusions. Checked: 150/150 complete-alphabet cases have S = 0 and δ ≤ 0.

*Barrier (cones).* For inequality consequences (N171, N175–N177), closed theories are convex cones, and the cone lattice is **not modular**. Take U = {x ≥ 0}, V = {−x ≥ 0} over ℝ², T = ∅, with linear-functional consequences. Then F(U) and F(V) are opposite rays, their meet is {0}, and their join F(U∪V) is a line (the forced equality x = 0, appearing as lineality). With r = dimension of linear span: r(X∨Y) + r(X∧Y) = 1 ≠ 2 = rX + rY. More generally, a lattice with a strictly monotone valuation is modular (Birkhoff). So **no valuation makes δ = S − R exact for inequality consequences**. A different interaction measure is needed there. For example, split each cone into its lineality space (modular: the forced equalities) and its pointed part, then apply T3 to the lineality spaces; this is an open proposal.

**T4 (smallest sufficient alphabet; linear case).** For queries Q, A is sufficient for T when F(T) ∩ Q ⊆ F(F_A T). In general there is **no smallest** sufficient alphabet. Example: T = {x ∧ y}, Q = {x}; both {x} and {x ∧ y} are minimal and their intersection is insufficient. In the linear case with linear-span reasoning (R = span, so no rule gap is exploited), the **minimum dimension** of a sufficient alphabet subspace is dim span(W(T) ∩ Q), attained by that span. (Proof: a sufficient subspace A′ must have span(W(T) ∩ A′) containing every entailed query, and W(T) ∩ A′ ⊆ A′.) With full semantic closure, T1′ rule gaps can make smaller alphabets sufficient. Task-relative alphabet selection is therefore well-posed as an optimisation problem but has no canonical answer, consistent with N147's task-relative residuals.

**T5 (symmetry reduction is general).** Let a group G act on models and statements, preserving ⊨, with T a G-invariant set and φ G-invariant. If R meets every G-orbit of Mod T, then φ ∈ F(T) iff R ∩ Mod T ⊨ φ.

*Proof.* Each model of T is g·r for some r ∈ R ∩ Mod T, and g·r ⊨ φ iff r ⊨ g⁻¹φ = φ. ∎

N177's chain/max WLOG is this lemma with R = the ordered region. Checked on 300/300 random group-closed systems.

## 3. Audit of N171–N177 against the framework
| earlier result | status in general framework |
|---|---|
| N172 Tarski operator F, feature slice W(T) = ker E(T) | the definition (§1); a linear alphabet is one choice of A |
| N172 hidden-overlap quotient W(T∪U)/(W(T)+W(U)) and its duality | **generalised** by T1/T1′; splits into alphabet gap (general) and rule gap (rule-system-specific) |
| N171 projector first derivative (rank = new forced dimension) | general for any lattice of closed theories with a rank (subspaces); the projector form is linear-specific |
| N171 mixed derivatives, possibly negative | **explained** by T3 (S − R); requires modularity; the zero-δ caveat is new |
| N173 feature algebra = fibre-constant functions | alphabet-generation result; fits §1 as "A closed under algebra operations"; not further generalised here |
| N174 observational quotient under pullback | instance of hull/closure for dynamic alphabets (bisimulation-type); not audited in detail |
| N175 signed-moment PSD cone, N176 copositive cone and zero alphabet | cone-specific; the cone lattice is non-modular (T3 barrier); the lineality/forced-equality parts are the modular piece |
| N172 trace radical, N177 real-radical square alphabet | semantics-specific (ℂ versus ℝ). The real case shows the alphabet choice ({f} versus {f²}) decides certifiability, which is a rule-gap phenomenon in T1′ terms |
| N177 load-bearing via countermodels | general (T2); it detects necessity, not relevance |
| N177 symmetry WLOG | general (T5) |
| N147 task-relative residual classes | analogous to T4; the link is deferred to N180 interfaces |

**Summary.** Hull commutation, the two-gap filtration, load-bearing/relevance and symmetry reduction hold for arbitrary statements. Derivative decompositions need modular (linear) structure. Cone and specific-semantics results remain fragment-specific.

## 4. Executable check (`tests.py`, seeded, 1 s)
- T1: 600/600 random finite systems satisfy the iff; 110 had nonempty overlap; 0/600 overlaps when hypotheses are in the alphabet.
- T1′: 150/150 ordered.
  - In random grid instances only alphabet gaps occurred (58 cases); the rule gap needed the constructed sparse example.
  - Constructed rule gap: dims 2, 3, 3; x ≤ 0 / x ≥ 0: dims 0, 0, 1.
- T3: identity 150/150. Synergy was positive in 36 cases and redundancy in 3. Constructed cancellation: δ = 0, S = R = 1. Complete alphabet: S = 0 in 150/150.
- T2: 400/400; relevance exceeded necessity in 126.
- T5: 300/300.

Finite checks test the proofs; they are not the proofs.

## 5. Limitations and literature
- These are elementary results. The base framework (consequence operators, Galois connections, formal concept analysis, modular lattices and Birkhoff's valuation theorem, MUS/hitting-set duality, cutting planes) is all established.
- The candidate contributions are only the specific decompositions for the project's quantities: hull commutation as the overlap criterion, the rule-gap/alphabet-gap filtration, S − R and the complete-alphabet corollary, and the cone barrier.
- There was no literature search beyond this orientation, so no novelty claim. No independent review.
- Finite model sets in the checks; the theorems are stated for arbitrary model classes.

## 6. Next (N180, per roadmap)
**Interfaces.** Take A = the shared vocabulary of two statement sets. Questions for N180:
- Do F_A(T) and F_A(U) characterise what a combination procedure must exchange (Craig interpolation)?
- When is the exchange finite or small?
- Relate its size to N147/N151 interface and communication measures.

Then build one combinator over two existing engines (for example N159 divisibility with N177 real inequalities) that exchanges shared-vocabulary consequences and reports rule and alphabet gaps separately. Deferred, not started: the lineality-split interaction measure for cones, and budget-graded versions of T1′.
