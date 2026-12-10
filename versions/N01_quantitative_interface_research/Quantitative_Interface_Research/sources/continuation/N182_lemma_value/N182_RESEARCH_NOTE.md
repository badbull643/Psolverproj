# N182 — Lemma value: when a consequence is worth having

## Question
This is roadmap step 4 (guide §11). When does adding a derived consequence (a lemma) reduce total cost, under which cost model, and can its value be computed mechanically?

Scope:
- One general theorem, then measurements on a single test domain: Cauchy queries f(q) = q·f(1) under N181's goal-directed instantiation scheme.
- No olympiad or Qwen work.
- All 2506 N181 checksum entries verified on inheritance.

## 1. Definitions
- A cost model c gives each query family Q a cost c_T(Q) of answering it from theory T.
- For a lemma ℓ ∈ F(T):

  value(ℓ; Q) = c_T(Q) − [c_T(ℓ) + c_{T+ℓ}(Q)].

  The lemma is paid for once and then used as an axiom. For a lemma set, all of their proofs are paid for.
- Interaction: I(a, b) = value({a,b}) − value(a) − value(b). This is N179's mixed difference applied to lemma value.

## 2. Results
**V1 (closure costs: no lemma ever has positive value).** Let F be any closure operator, and let c_T(Q) be the least number of axioms of T whose closure contains Q. Reuse is free, as in DAG proof size or N177 certificate support. Then value(ℓ; Q) ≤ 0 for every lemma and every family.

*Proof.* Suppose S₁ ⊆ T derives ℓ and S₂ ⊆ T ∪ {ℓ} derives Q. Then Q ⊆ F(F(S₁) ∪ S₂ ∖ {ℓ}) = F(S₁ ∪ S₂ ∖ {ℓ}), by idempotence and monotonicity, and |S₁ ∪ S₂∖{ℓ}| ≤ |S₁| + |S₂| − 1. ∎

So "lemma value" is **not a property of consequence alone**. It exists only under cost models that charge for search, or that forbid reuse (tree-like proofs, where cut-introduction compression is classical). Checked on 400 random finite closure systems: maximum value 0.

**V2 (search cost: value is reach, not difficulty).** Search cost is the number of instances the goal-directed scheme generates before the query enters the span. A lemma ∀x f(kx) = k f(x) is added as an extra schema, and its proof cost is the search cost of f(k) = k f(1). Proof costs transfer from ground to term level because Cauchy's equation is invariant under x ↦ cx.

*Proposition (redundant schemas).* Suppose every instance of a lemma schema at a point set P is a base instance at P introducing the same points. Then adding it never lowers a query's level, so its value is ≤ 0.

*Proof.* By induction on levels, the spans and point sets coincide; the lemma only adds instances. ∎

The lemma L₂ (f(2x) = 2f(x)) is exactly the Cauchy instance (x, x). Its levels were never lower (checked), and its value was −660.

Measured single-lemma values. The baseline total is 35,608 instances over 18 queries (2 to 20, ½, 5/2, ¾, −1, −3, −5).

| lemma | proof cost | value | queries improved / worse |
|---|---|---|---|
| f(x/2) = f(x)/2 | 4 | **32,916** | 13 / 5 |
| f(5x) = 5f(x) | 225 | 32,563 | 13 / 5 |
| f(6x) = 6f(x) | 225 | 32,563 | 13 / 5 |
| f(4x) = 4f(x) | 29 | 32,077 | 13 / 5 |
| f(3x) = 3f(x) | 29 | 30,731 | 12 / 6 |
| f(10x) = 10f(x) | 2161 | 29,579 | 11 / 7 |
| f(−x) = −f(x) | 29 | 1,943 | 7 / 11 |
| f(2x) = 2f(x) | 4 | −660 | 0 / 18 |

The most valuable lemma is logically trivial: f(x/2) = f(x)/2 is a single Cauchy instance at (x/2, x/2). Its value comes from the *new points it lets the search reach*, since goal-directed closure never halves. Value tracks the change in the search frontier, not derivation difficulty: an expensive lemma (L₁₀) is worth less than a trivial one.

Rows L₅ and L₆ are identical because the cost counts instances, which depend only on point-set sizes. This shows how coarse the cost measure is.

**V3 (interactions of both signs; no modular law).**
- Of 28 lemma pairs, 22 interact negatively (redundancy: lemmas competing for the same queries) and 6 positively (synergy).
- Every positive pair contains L₂, which is harmful alone: L₂ + L₅ gives +467, so L₂ composes with other scalings.
- So a lemma's value depends on context.
- As N179 T3 predicted for non-modular cost structures, no synergy-minus-redundancy identity holds. Positive interactions mean value is not submodular, so greedy selection has no classical (1 − 1/e) guarantee.
- Greedy selection by marginal value picked f(x/2) = f(x)/2 (32,916), then f(6x) = 6f(x) (total 34,146), then stopped.

**V4 (amortisation: schematic beats ground).** Query family f(5a) = 5f(a), for 8 growing scales a. Proving L₅ costs 225 and is paid for once.

| n | baseline | with schematic L₅ | with ground fact f(5) = 5f(1) |
|---|---|---|---|
| 1 | 225 | 231 | 225 |
| 2 | 2,386 | 293 | 2,386 |
| 4 | 4,772 | 1,353 | 4,551 |
| 5 | 30,037 | 1,415 | 29,816 |
| 8 | 32,427 | 2,537 | 32,206 |

A ground lemma helps only derivations that pass through its own points, at most 221 here. A universal lemma's single proof serves every scale. Value lives in **quantified** lemmas, consistent with V1: within one ground closure, lemmas are only reuse.

## 3. Consequences for the tool
For a weak model, the useful lemmas are short schematic consequences that change what a cheap search can reach, such as "f(x/2) = f(x)/2" or "f(nx) = n f(x)". Hard-to-prove facts are not the target. Lemmas can be ranked mechanically by marginal search-cost value on a query family. Because value depends on context, the ranking must be recomputed when lemmas are combined.

## 4. Limitations
- One functional equation, one search scheme (goal-directed, which N181 Q3 showed is incomplete), and a query family I chose.
- The cost is an instance count dominated by the hardest queries. It is exponential in level, so totals mostly reflect level changes.
- The lemma candidates are the scaling family only. Lemma *generation* (proposing candidates) is not addressed.
- Search-cost value depends on the scheme. Under the exhaustive height scheme the numbers would differ, which I did not test.
- V1 is elementary. Cut-introduction and proof compression are established fields. No novelty claim; no independent review.

## 5. Next (N183, roadmap)
Consolidated manuscript of the general theory (N179–N182), with N171–N177 as instances. The same scope rule applies: consolidation, not new results.

Carried as open questions:
- universal-consequence completeness (N181);
- interface alphabets for cones (N179/N180);
- lemma generation (N182).
