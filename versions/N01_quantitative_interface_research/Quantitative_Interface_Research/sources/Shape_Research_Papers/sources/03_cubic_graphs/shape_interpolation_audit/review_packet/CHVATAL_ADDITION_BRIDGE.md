# Chvatal's system with addition: a narrower whole-proof target

## Scope and sources

Goal: exponential size for the full certificate at budget tau(G)-1 on a uniform simple cubic graph. This checkpoint derives a one-way simulation into a simple unweighted proof system. No asymptotic lower bound for that system is established. The exact source certificate definitions were reopened in `reduction.tex` inside `shape_of_a_problem_latex(2).zip` in the original stages 1–23 archive. The earlier Cutting Planes bridge was reopened as well. The literature comparison uses:

- V. Chvatal, *Determining the Stability Number of a Graph*, SIAM J. Comput. 6 (1977), 643–662, https://doi.org/10.1137/0206046. Preprint STAN-CS-76-583 (Dec 1976), https://ftpmirror.your.org/pub/misc/bitsavers/pdf/stanford/Stanford_CS_TR_Collection_2025-12-12/OCR/CS-TR-76-583-ocr.pdf . Section 4.1 specifies the recursive system; Proposition 4.3 composes two standalone disjoint proofs by lifting one; Theorem 6.1 has, among other conditions, n>=2000t; Section 7 explicitly proposes addition on unions as an extension. Theorem 6.3 uses sufficiently large constant edge density, not the cubic case. Its proof unfolds a DAG and bounds how often a label can repeat among selected leaves (Section 6); counting paths alone is not its argument.
- Beame, Impagliazzo, Sabharwal, *The Resolution Complexity of Independent Sets and Vertex Covers in Random Graphs*, Comput. Complexity (2007), https://homes.cs.washington.edu/~beame/papers/indset.pdf . Section 4.3 gives block encodings, Section 5 gives the simulation of Chvatal proofs by resolution on equal-block encodings (Lemma 5.3), Theorem 10.2 applies to k<=n/3 in G(n,p), with divisibility hypotheses. It does not imply a lower bound at k=alpha(G)+1 on random cubic graphs. We study a natural unequal-block extension below, not a claim about the original theorem's validity.

The simulation and the block obstruction below are mathematical derivations in this checkpoint, not claims of publication priority. Literature search targeted, not exhaustive. No external proof checker or independent peer review used.

## 1. Three-rule system

Fix the ambient graph G for the whole proof. A line (W,t), W subset V(G), integer t>=0, asserts alpha(G[W])<=t. Axiom (empty,0). Rules, in upper-bound notation as in Chvatal's original preprint:

- M (monotonicity): from (B,t) infer (W,t') for W subset B and t'>=t.
- B (dichotomy): for v in W, from (W-v,a) and (W-N_G[v],b) infer (W,max(a,1+b)).
- A (addition): from (A,a),(B,b) with disjoint A,B infer (A union B,a+b).

The third rule is a restriction of the union rule explicitly suggested by Chvatal; disjointness suffices. Write C_+(G) for the minimum number of lines proving (V,alpha(G)). All rules are sound; DAG reuse is unrestricted. To pad a known bound on W with one arbitrary new vertex v, use M on W-N_G(v) and then B to add v, increasing its bound by one. Repeating costs at most 2n lines. Trivial bounds |W| cost O(n). We can use stronger bounds instead of exactly specified ones; when a target bound is >=|W|, use a trivial proof. Thus needed right sides can be bounded by n (except a harmless intermediate sum that may be replaced by the trivial bound). The compiler below uses stronger bounds and its lines all have 0<=t<=n.

## 2. Full-system simulation

**Theorem.** For any full certificate of S nodes on ambient G, C_+(G)<=O(nS+n). This holds for all degree bounds, in particular cubic G. Only the original composition rule needs addition in the construction; the other rules can be translated using M and B alone. The proof is bottom-up with one derived line per original nondead state, with auxiliary lines. There is no unfolding of shared states. We do not prove a converse, nor that a lower bound for the original system implies one for the larger system.

Instance (H,b): designate W=V(H), r=|W|-b-1. Since H is a subgraph of G, the desired upper bound on G[W] is valid whenever the instance is true. We prove it by translating the given certificate, not by invoking truth as an axiom. Soundness implies r>=0.

Fact F=(C,g) in segment (H_s,b_s), processed set A, U=V(H_s) minus A. Write D=E(H_s) minus C and Phi=N_D(A) minus A (the corrected forced set from the source). For a nondead F designate

    W_F=U minus Phi,
    r_F=|U|-b_s+g-1.

The residual graph H_F is the graph on W_F with uncovered edges, with isolates removed. If Z=W_F minus V(H_F), then r_F=(|V(H_F)|-b_F-1)+|Z|, since b_F=b_s-g-|Phi|. No edge information is retained in the translated statement. Ambient G can have more edges than H_F, which only strengthens an upper bound. Soundness gives r_F>=0 for nondead facts. Dead facts have no target; they will not be needed in the branch choices below.

### Fact extension (the crucial step)

Let v be next, and let subscripts t and s denote the take and skip dominators respectively. Then D_t subset D minus incident(v), D_s subset D, and g_t<=g+1, g_s<=g. The unprocessed set loses just v. Thus r_t<=r_F and r_s<=r_F-1.

For the take child, no new forced vertices can appear and no previously processed uncovered edge can appear: it is nondead and W_F minus {v} subset W_t. If v is already forced (not in W_F), W_F subset W_t, so M on the take child alone proves the desired bound. The skip dominator may be dead, but it is not needed. If v belongs to W_F, no edge from v to A is uncovered. The skip child is then nondead. New forced vertices can only be neighbours of v along uncovered edges, and other forced vertices may be released. Therefore W_F minus N_G[v] subset W_s. Use M to bound W_F minus v by r_t and W_F minus N_G[v] by r_s; B proves W_F has independence bound at most max(r_t,1+r_s)<=r_F. This works for arbitrary legal domination, not just canonical merging. Stronger derived child bounds can be used. Dead facts are never needed to establish the nondead targets. In the r_F=0 case with v in W_F, safety would be contradicted; hence this case does not arise.

In particular, a released forced vertex can enlarge the child support, but the monotone rule allows us to restrict that support back to the required one. This is the key reason the translation avoids tracking the entire earlier segment.

### Remaining rules

- Closed nondead fact: pad the closing instance bound by |Z| using B/M as above. Terminal nondead fact: empty support and nonnegative bound, use axiom. Ignore dead leaves and dead subproofs not needed above.
- Segment entry: choose a fact dominating (empty,0). Its W is the entire segment support and g<=0, so its bound is at most the instance target.
- Weakening: pad by the vertices isolated and removed by edge deletion. The budget is unchanged. Ambient edges never need removal in the translated system.
- Exact branching at v: let N=N_H[v]. Restore isolates in the take child to W-v, giving upper bound <=r; restore isolates in skip child to W-N, giving <=r-1. Use M to further restrict to W-N_G[v] (ambient may have extra neighbours) and B. Cost arithmetic follows directly from the source child budgets b-1 and b-deg_H(v). If r=0 and W nonempty no true such instance exists.
- Composition: nonempty child supports partition W, and the budget equation sum_i(b_i+1)=b+1 gives sum_i r_i=r. Add child lines via A; empty child bounds are nonnegative and can be omitted. There are at most n nonempty children, even with arbitrary empty obligations. If all supports empty use axiom.
- Trivial closure: empty support, axiom.
- LP closure: see next section; O(n) using B/M without A.

Each source node needs O(n) lines or fewer. Memoize translated lines keyed by original node; choose a topological order of the original DAG. Root bound is alpha(G), since root budget tau(G)-1. This proves the theorem. Source proof validity, not a new optimizer, is assumed. All fact extensions can be translated even with arbitrary over-coverage and cost decreases; no assumption of canonicalization is necessary.

### LP closure needs no addition rule

Take a maximum matching in the bipartite double cover of H (one left and one right copy of each vertex, an edge from left u to right v for each oriented H-edge). Its cardinality is 2 LP(H) by bipartite vertex-cover duality: a half-integral fractional cover of H gives a double-cover fractional cover of twice its size; symmetrizing a minimum double-cover vertex cover gives a feasible H fractional cover of half its size. Equivalently, lifting a fractional optimum and using bipartite integrality proves equality.

Map each matched edge to a directed arc in H. In- and out-degrees are at most one, so components consist of directed paths, directed cycles (including length two, a pair of opposite arcs), and isolated vertices. In a path with l arcs choose ceil(l/2) pairwise disjoint edges; an even cycle has alternating matching; an odd cycle of length 2a+1 contributes cover lower bound a+1. The sum of these integral cover lower bounds is at least ceil(LP(H)). The corresponding independent-set upper bound is <= |V(H)|-ceil(LP(H)) <= |V(H)|-b-1 for an LP leaf.

We can derive this bound by M and B directly in ambient G. Given (P,t) for previously handled vertices and an edge vw disjoint from P, pad by w to obtain (P+w,t+1); use M from (P,t) on (P+v+w)-N_G[v] and branch at v. This extends P by the edge at cost one in the bound. Handle an unmatched vertex by the padding rule. For an odd cycle C of length 2a+1, branch at v; prove (P union (C-v), t+a) by the path matching, and (P union (C minus its three cycle vertices v and its two neighbours), t+a-1) by the shorter path matching. M handles any additional ambient neighbours; B combines. Both path derivations start from the same earlier P line, so their costs are linear in |C|, not duplicated earlier proofs. Iterate over the disjoint blocks. Total O(n) lines. This also explains why the simulation only uses the addition rule for original composition, rather than for LP, padding or facts.

## 3. Limitation of the published resolution route at cubic density

BIS use equal-size blocks, selecting one vertex per block. Their theorem is in G(n,p), with k<=n/3; our target is ~0.45n. Consider the natural balanced unequal-block extension to k between 4n/9 and n/2, with k blocks of sizes 2 or 3. There are m=3k-n two-vertex blocks. Fix the partition independently of the random graph. Under the inherited lower independence-density premise (alpha>=0.44529n-o(n)), k=alpha+1 is in this range with high probability using the inherited upper bound; no premise is needed for a predetermined k in this range.

**Theorem.** Uniformly for predetermined such k and any graph-independent balanced partition, the two-vertex blocks alone give an unsatisfiable 2-CNF with probability 1-exp(-Omega(n)) on a uniform simple cubic graph. Thus the full block formula has an O(n)-line resolution refutation with high probability, even without the three-vertex block constraints. One may fix one partition for every possible k in advance; a union bound permits choosing k=alpha(G)+1 after seeing G. This does not claim the same for partitions designed after seeing G, other encodings, or for the unrestricted cardinality problem.

Proof. In the configuration model, a fixed set of m vertices is independent with probability

    P = [ (3(n-m))! / (3(n-2m))! ] * (3(n-2m)-1)!! / (3n-1)!!.

This counts injections from its 3m stubs to outside stubs, then pairings of the remaining stubs; (-1)!!=1. There are exactly 2^m possible selections of one endpoint from each two-vertex block. Put x=m/n>=1/3. By Stirling, uniformly for x in [1/3,1/2], their expected independent count is exp(n f(x)+O(log n)), where

    f(x)=x log 2 + 3(1-x) log(1-x) - (3/2)(1-2x) log(1-2x),

with 0 log 0=0. The derivative is log 2+3 log((1-2x)/(1-x)), negative on [1/3,1/2). At x=1/3,

    f(1/3)=(14 log 2-9 log 3)/6 <0,

since 2^14=16384<19683=3^9. Markov and conditioning on simplicity (probability bounded below by a positive constant for fixed degree) prove the claimed exponential bound. There are O(n) candidate k's, so the union bound retains exponential decay. A satisfying assignment to the two-block clauses and the graph-edge clauses restricted to their vertices would yield a transversal by deleting any superfluous selected endpoints; conversely a transversal satisfies them. Those clauses have width two (also true with within-block at-most-one constraints). Unsatisfiable 2-CNF has a linear-line resolution refutation: there are implication paths from some literal to its negation and back, choose simple paths of length O(n), resolve along them to derive opposing units, then resolve the units. Only O(n) initial clauses are needed because the ambient graph is cubic. Hence the reduced formula is easy to refute; no exponential resolution lower bound on these encodings can hold with high probability.

This is not a statement about every possible graph-dependent block partition. For example, when k=alpha+1<n/2, select m distinct vertices of a maximum independent set and pair them with m distinct outside vertices. Partition remaining vertices into triples. The pair-only subformula is then satisfiable (but the whole formula is not, because k>alpha). This shows why graph-independent is essential; it does not assert that such an adaptive partition gives a hard formula.

## 4. What to do with the result

The exact sufficient target is now: on random simple cubic G, every proof of alpha(G[V])<=alpha(G) from the empty bound using B, M, and disjoint A has 2^{Omega(n)} lines (or 2^{n^{Omega(1)}} for the weaker target). The simulation yields Cert(G)>=C_+(G)/O(n). The target has no edge-mask states, contexts, budgets, LP values, or nesting depth. The three rules retain every original certificate as a short derivation, not only single routes. But this is a stronger sufficient problem, not an equivalence; a small proof here would not by itself give a small certificate.

The original literature does not solve this target. Chvatal's Section 7 already flags additive reuse as an extension, and the original restricted proof cannot simply be copied for cubic density. The standalone composition lemma (Prop 4.3) can lift one proof onto a disjoint support, but repeating that operation across an unrestricted DAG may duplicate derivations in different contexts. This checkpoint has no polynomial bound on such duplication, and makes no claim that addition necessarily causes an exponential separation.

Recommended next step: inspect one specific question before committing further: whether disjoint-addition can be eliminated with controlled overhead on a shared proof, or whether its unrestricted use is genuinely essential. Do not pursue the fixed graph-independent block encoding at the required density. Retain the previous CP bridge as a separate stronger simulation. No PG, local-rule, or LP-guided walk assumption is used in the simulation. The application of the block obstruction to the actual k uses the inherited density premise; it does not independently recertify that premise. No new certificate lower bound is claimed.

## 5. Verification

Run `python check_bridge.py` in this directory. The local reference files are copied unchanged from Stage 35 audit (not modified). The checker independently verifies source certificates using the existing checker, translates them, and replays every M/B/A inference from its declared premises. Tests: 44 complete certificates, 453 source nodes, 661 derived lines including 44 axioms; 527 branch, 68 monotonicity, 22 addition lines. LP-only test on all 768 labelled maximum-degree-three edge sets on five labelled vertices (isolates dropped, as in the certificate convention) produced 5,650 lines, no addition. Exact factorial pairing formula agrees with the sequential conditional probability formula in 135 finite (n,m) cases; sign verified via integer powers. These are finite regression tests, not a proof of the general theorem or of asymptotic hardness. The proofs above establish the claimed general statements. No inherited files modified.
