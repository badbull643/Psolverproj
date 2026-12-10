# Obstruction-to-definition calculus: Boolean conservation synthesis

## Scope and lineage

Additive checkpoint after quantitative T33. The O-series below is separate from the width-deficit T-series. Original source archive consulted: N182_RESEARCH_NOTE.md, N212 ALGORITHMS.md and README.md, N223_DIRECTION.md. N182 establishes cost-model dependence of lemma value; N212 formalises CEGAR-Def over restricted schemas, and N223 proposes feedback and vocabulary-growth loops. Here a breaking transition is used to generate an exact linear constraint on a candidate definition. No prior mathematical checkpoint is modified or independently recertified in this stage. N224 is not run. This is a restricted theoretical/algorithmic prototype, not an LLM experiment or an unrestricted insight mechanism.

## O1. Dual certificates for a finite feature vocabulary

Let X be a finite state set, E a directed transition relation, and phi:X->F_2^N a feature map. Let L be the span of phi(x)+phi(y) for (x,y) in E. Write delta=phi(s)+phi(t). Exactly one of:

* There exists c orthogonal to L with c·delta=1. Then I(x)=c·phi(x) is conserved on every transition and separates s,t, proving no directed path from s to t.
* delta lies in L. Then delta is an XOR of at most N transition signatures, and no conserved linear combination of the selected features separates s,t.

Proof: I is conserved iff c annihilates L. The annihilator of L-perp is L; if delta is outside L, extend a basis of L by delta and define a functional taking value 0 on L and 1 on delta. Conversely a span representation prevents separation. Choose a basis of transition signatures to obtain the N-term certificate. Over arbitrary fields replace XOR with signed differences and arbitrary coefficients, and normalise the separating functional to 1. A span certificate is not a path. This is an application of elementary linear duality, not a claimed new theorem of linear algebra.

## O2. Counterexample-driven rank refinement

Maintain the span L' of observed transition signatures, initially zero. If delta lies in L', return the span representation. Otherwise solve for c annihilating L' with c·delta=1 and check all permitted rules. If the check succeeds, return I. If it fails, get an actual transition x->y with c·(phi(x)+phi(y))=1; its signature cannot lie in L', so add it to L'. Every failure increases rank. At most N failed candidates (and at most N candidate verification rounds: a final successful candidate requires rank at most N-1). The negative certificate contains only actual transitions. Exactness requires a complete conservation verifier and a finite feature vocabulary. A timeout would be OPEN, not a negative certificate. The implementation uses integer bitsets and Gaussian elimination with provenance.

## O3. Exact symbolic checking of guarded Boolean polynomial rules

States are n Boolean bits; use the ring F_2[x_1,...,x_n]/(x_i^2-x_i). Each polynomial has a unique square-free multilinear normal form (prove by induction on n, restricting the last variable to 0 and 1). For rule with guard g and updates F=(F_1,...,F_n), conservation of I holds iff the multilinear normal form of g*(I(F(x))+I(x)) is zero. The rule is enabled exactly when g(x)=1. A nonzero polynomial has a support-minimal monomial m; setting precisely its variables to 1 makes that polynomial 1 because no other support is contained in m. The resulting state is an enabled breaking transition. Thus verification and counterexample generation are exact without enumerating states. The implementation picks a minimum-cardinality monomial (hence support-minimal). For fixed degree d, fixed rule-coordinate degree D and guard degree G, every intermediate polynomial has degree bounded by a constant depending on d,D,G (take max(d,dD)+G, with D>=1), hence polynomially many terms in n. There are N=sum_{j=1}^d C(n,j) features. With polynomially many rules, compilation, rank refinement, symbolic verification and certificate checking run in polynomial time in n for fixed degrees. This is not a polynomial-time result for arbitrary degree or arbitrary transition languages.

The implementation compiles residual columns for every rule once per degree, uses them for candidate verification, then independently re-expands the candidate for positive certificate verification. The direct symbolic baseline builds coefficient rows of those columns and solves the entire row space. No external dependencies. Negative certificate verification recomputes concrete transitions and their XOR, not a claimed absence of a path.

## O4. Canonical vocabulary quotient and limits

For any basis c_1,...,c_k of L-perp, define J(x)=(c_i·phi(x))_i. Then J(x)=J(y) iff phi(x)+phi(y) belongs to L. Every conserved linear observable in this vocabulary is a linear functional of J. Thus compiling J once allows many reachability-obstruction queries, though compiling it may cost more than finding a single targeted separator. No general claim of amortised net benefit is made here. This quotient is universal only among conserved linear observables in the selected feature space.

For Boolean monomials of full degree n, every function X->F_2 is representable (constant irrelevant to differences). Equal J values then characterise weakly connected components of the transition graph: all conserved functions are constant along undirected edges, and the component indicator separates different components. For reversible systems the components are precisely reachability classes; for arbitrary directed systems this fails. Explicit control: 0->1 only, start 1 target 0, unreachable but every globally conserved function takes equal values on both states. Inductive predicates or monotone potentials are needed to go further. This is a limitation of conservation invariants, not of all possible proofs.

## O5. Explicit family with exponentially large reachable components but low-degree discovery

Let x consist of n-1 ordinary bits u and one anchor z. Choose a nonconstant square-free polynomial p(u) of exact degree d>=1. For each ordinary bit i, permit u_i->u_i+1 and z->z+p(u)+p(u+e_i). Other bits unchanged. The rules are involutions and preserve I=z+p(u). Each fibre of I is connected: any u can be reached by flips, with z then uniquely determined. Thus the only nonconstant Boolean conserved quantity up to a constant is I. For s=0 and t having only z=1, no separator of degree <d exists; a degree-d separator exists. Exhaustive BFS of s's component must visit 2^(n-1) states on this negative query. For fixed d the updates have degree at most max(1,d-1), so O3 gives polynomial total symbolic discovery/checking cost (including preceding degree attempts). This is a separation from exhaustive state exploration, not from every reachability method or general proof system.

The generator chooses anchor and polynomial terms by seeded pseudorandom sampling. Solver receives only rules and states, not p, seed, or required degree. Degree escalation is externally fixed from 1 up to a cap; the runner stops at first separator, with the planted degree used as a test assertion and cap. These are deliberately favourable synthetic examples. The experiment was exploratory, not independently preregistered or blinded.

## O6. Transfer: adjacent swaps and exact minimum invariant degree

On n bits, allow every adjacent swap. Orbits are precisely weight classes because adjacent transpositions generate all permutations. Any globally conserved polynomial is symmetric; uniqueness of the multilinear form implies its coefficients depend only on monomial size. Hence a degree-d invariant is a combination of elementary symmetric polynomials e_j for j<=d (and a constant). At weight w, e_j evaluates to binomial(w,j) modulo 2.

For distinct weights a,b the minimum separating degree is q=2^v2(|a-b|). To see this, the coefficient of Z^j in (1+Z)^w over F_2 is determined by the binary digits of w: write (1+Z)^w=product_{i:w_i=1}(1+Z^(2^i)). Therefore all binomial coefficients at j<q agree for a and b, while at j=q they differ. e_q separates and every smaller-degree invariant fails. This proves exact degree, not minimal term count or optimal general proof cost. This domain was not built by planting a polynomial into its move rules; however it is still a selected, small, Boolean transition domain, not independent cross-domain mathematical generalisation.

## Experiments (actual logs in this checkpoint)

* 30 planted positive problems: degree 1,2,3; sizes 8 through 24; three seeds per configuration. All 30 recovered the planted invariant exactly (constant omitted). All 30 matched reachable controls returned NO_CONSERVATION_SEPARATOR. All 60 degree attempts matched the required outcomes. For n<=12, exhaustive state/rule checking of returned positive polynomials and BFS of the unreachable query were also run. Larger sizes were symbolically checked, not exhaustively explored.
* 60 randomly generated small guarded systems, n=3 or 4: 210 concrete versus symbolic row-span comparisons, 1050 query comparisons, and exhaustive checking of every returned positive certificate. No mismatches. The implementations share GF(2) algebra code, so this is not independent formal verification.
* Adjacent swaps: 6 positive transfer cases, 2 reachable controls, all passed. Required degree 1,2,4; the degree-four invariants have 70 terms for n=8 and 210 for n=10. Exhaustive state checks performed for positives.
* Direct baseline comparison: 30 cases, matching outputs. At n=24,d=2 median adaptive observed rank 39 vs direct rank 299. At n=16,d=3 median 80 vs 695. Adaptive compiles all residual columns too, so this is not a total-work ratio. Timings are single-machine exploratory, not a controlled performance claim. Baseline comparisons are at known fixed degree, not cumulative degree escalation.
* Directed counterexample confirmed: NO_CONSERVATION_SEPARATOR does not mean reachable.

## Cost and interpretation

Charge feature generation, symbolic compilation, candidate solving, counterexample extraction, certificate verification, and subsequent use. The logs record independent constraints, candidate rounds, rule residual checks, compiled/residual term counts and elapsed synthesis time; they do not count every bit operation or memory access. BFS rule applications and symbolic rule checks are different units. For n=24 the BFS state count of 8,388,608 is theoretical from O5, not measured. No weak-model amplification has been measured, no comparison to all state-of-the-art solvers, and no cost-optimal vocabulary search. The feature grammar is pre-specified; the polynomial expression is generated automatically inside it. Degree growth is vocabulary growth within this grammar, not invention of a new grammar. The discovery procedure is target-directed and exact only for global conservation.

## Literature context (preliminary search, no novelty claim)

- Sankaranarayanan, Sipma, Manna, Non-linear loop invariant generation using Gröbner bases, POPL 2004: https://theory.stanford.edu/~sipma/papers/popl04.pdf
- Nguyen et al., A Counterexample-guided Approach to Finding Numerical Invariants: https://arxiv.org/abs/1903.12113
- Counterexample-Guided Polynomial Loop Invariant Generation by Lagrange Interpolation, CAV 2015: https://lcs.ios.ac.cn/~zhanglj/papers/cav15.pdf
These are relevant established methods. The results here are elementary specialisations and integration with the project's definition-search and vocabulary-gap programme. A complete literature comparison remains outstanding.

## Next steps

1. Generalise conservation to directed inductive predicates: learn from initial-state, bad-state and transition implications, and distinguish a missing invariant from a missing grammar. Investigate exact finite certificate duality (Horn implication closure) and symbolic verification without state enumeration.
2. Extend to integer/lattice and modular feature maps; compare with N213/N220 Smith-form invariants instead of duplicating them. Add monotone ranking/potential functions and constructive witness-generation for reachable states.
3. Separate proposer, solver and independent verifier; add a small proof checker or Lean export. Lock new domains and resource metrics before running transfer tests. Include unguided controls, hard negative instances and non-polynomial properties.
4. Measure amortisation of quotient compilation on independent query families against direct synthesis; pursue dynamic feature generation from the negative span certificate (e.g. select higher-degree monomials that break the specific certificate) rather than uniform escalation.
5. Only after controlled transfer, integrate as a generic vocabulary item in N223 Loop B; N224 Loop A remains a distinct approved experiment.
