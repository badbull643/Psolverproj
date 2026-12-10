# Open problems and research agenda

“Open” means unresolved within this branch; literature novelty has not been established. The main research thread is mathematical, not engine implementation.

## Immediate priorities

### P1. Exact five-message deficit
Determine Delta_5(M,k)=m-W_5 for sufficiently large k and M-k, or D(5)=limsup Delta_5. Existing exact values: W2=W3=m; W4=m-1 for 6<=k<=M-2 (draft proof in T14). T14 passed internal proof audit. Thus Delta5>=1 and refined T18 (A1/A2, see AUDIT_REPORT.md) gives Delta5<=72 for k>=9 and M-k>=4. Is a width m-2 transcript possible with five messages? Compression reduces the problem to a monotone nested AND/OR expression on at most four increasing predicates, each omitting at least two coordinates. T14 audit complete; classify forms and omitted-edge patterns, attempt witness-based exclusion or explicit construction. Do not mistake a lower bound on the first informative message for a bound on total transcript length.

### P2. Optimal private-leaf selection
Let s(t) be smallest integer such that any t edge sets each of size >=s(t) admit representatives forming a star forest with distinct private leaves and no leaf a centre. T17 proves s(t)<=9t²+1; audit refinement A1 gives binom(t,2)+1<=s(t)<=8(t-1)^2+1 for t>=2. Thus s(t)=Theta(t^2). Find optimal constants and exact thresholds. This improves Delta_r<=s(r-1)-1 under the same graph hypotheses but may not be sharp for actual exchange. Possible links: rainbow star forests, multicoloured matchings, extremal graph theory. Compare literature before novelty claims.

### P3. Asymptotic deficit
D(r)=limsup_{min(k,M-k)→infinity} Delta_r. Current Omega(log r)<=D(r)<=O(r²). Determine order or improve either side. Generalize witness-preservation proof beyond private-leaf selections, or exploit clique–colouring structure in constructions rather than universal Shannon restrictions. Check all parameter orders and uniformity.

## Width–cost and architecture

P4. Exact W for general M,k when D=m-ex(M,K_k)<A=binom(k,2). Current min(A,D)<=W<=A. First informative message width is exactly min(A,D), but complete exchange equality is unresolved.

P5. Full width-cost function B_d*, message-count R_d*. Tight leading log asymptotics only A<=d<=M²/(32k) at Paper 03 parameters; unrestricted B* equivalent to kappa up to constants. Estimate intermediate regime and sharper prefix covering number gamma_d*; find matching lower and upper bounds.

P6. Arbitrary nonmonotone messages. Does W_r^arb>=m-O_r(1) still hold? T18 needs monotonicity in comparisons of minimal clique and complete multipartite witnesses. Cannot simply remove it. Projection lower bound survives without monotonicity.

P7. Alternation hierarchy. Define B_{d,a}*, R_{d,a}* with <=a changes of transmitting side (specify whether terminal message counts); prove trade-offs. Known one-sided thresholds vs four-message alternating threshold are for message count at width m-1, not circuit-size savings. Explore restricted decision-list analogues.

P8. Proof-system extraction (major long-term goal). Seek theorem mapping specified proofs to sound width-restricted transcripts with quantitative bounds on length and support. Must define exact proof language and extraction; no automatic transfer from host-edge transcript lower bounds to arbitrary CP/B&B on cubic graphs. Existing feasible interpolation only bounds separator size, not necessarily width of individual messages.

## Representation and discovery

P9. Charged vocabulary extension: min_g [cost(g)+B_d*(P_g,Q_g)], where P_g,Q_g are conservative graph-of-g extensions. T4 rules out inexpensive monotone circuit extensions defeating original monotone representation barrier. Study nonmonotone/algebraic/quantified/SDP features, with costs explicitly charged and reusable versus one-off definitions distinguished.

P10. Width in extended coordinates versus expanded original supports. Characterise trade-offs in width reduction and cost of definitions; avoid treating arbitrary global features as free atoms. Connect to N182 lemma cost and N212 CEGAR-Def.

P11. Explicit SDP consequence certificates for clique–colouring. Define representation, arithmetic precision and certificate verification. Polynomial-time promise separation via theta does not imply polynomial-cost local proof exchange without further work. Seek efficient stronger certificates and compare with monotone circuits in a matched model.

## General theory

P12. Distinguish representation, local derivation, search, verification and reuse. Develop resource-bounded consequence operators without free uncharged intermediate lemmas. Study exact derivability and search costs separately; N182's cost model is relevant.

P13. Other interfaces: rank, polynomial identities, matching, satisfiability, modular arithmetic, geometry. Generalise full-projection and witness-preservation obstructions; identify which hypotheses are graph-specific.

## Research discipline
- Internal audit of T1, T12–T14 and T17–T19 passed; secondary argument-level review found no gaps. Seek external review or formalization; see AUDIT_REPORT.md and check_audit.log. Consider formalization after clean proof simplification.
- Run finite computational checks where tractable; record code, exact ranges and negative findings. Do not treat a finite check as proof.
- Literature leads: Pudlak monotone real-circuit lower bounds, feasible interpolation (Hrubes, Glaser–Pfetsch), monotone-query decision trees/decision lists, alternation depth of threshold decision lists, covering designs, rainbow forests. These are leads, not an exhaustive bibliography or a novelty verdict.
- Preserve the original N223 Qwen plan as a separate research branch. Do not silently label this work N224.
