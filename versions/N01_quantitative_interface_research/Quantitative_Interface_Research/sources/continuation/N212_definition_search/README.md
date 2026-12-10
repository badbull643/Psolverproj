# N212 — CEGAR-Def: algorithms for joint vocabulary-and-proof search
The user's formulation (find F₁, …, F_k with T, D_F ⊢_𝓡 q) as concrete algorithms. Read ALGORITHMS.md:
- the problem DEFSEARCH, with a degeneracy result that forces fixed schemas and a bounded certifier;
- abstraction and countermodels; refinement as set cover;
- the CEGAR-Def algorithm, with soundness, termination, relative completeness and H(n) approximation;
- the residue fragment F1, implemented in full (cegar_def.py), producing RUN_LOG.txt and results.json;
- Lean-checked proof steps: Fragment.lean and AXIOMS.txt;
- the instantiation for the five operators, and limitations.

The plan was locked first (PLAN_LOCKED.md, PLAN_HASHES.txt). 6/6 expectations held. No Qwen inference.
