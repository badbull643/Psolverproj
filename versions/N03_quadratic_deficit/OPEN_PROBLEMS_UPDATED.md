# Open problems and research agenda

“Open” means unresolved within this branch; literature novelty has not been established. The main research thread is mathematical, not engine implementation.

## Immediate priorities

### P1. Exact five-message deficit
T20 proves D(5)>=2, T23 gives D(5)<=25. All deficit-three patterns with <=5 incident vertices have been excluded by completed exact checks (T21, F1). Larger patterns remain open; no exact value claimed. To prove D(5)=2, rule out every four 3-edge omission pattern (up to 24 vertices) for the eight nested forms. If a construction exists, raise d and repeat. T21 provides an exact fixed-support checker, T22 proves eventual stabilization. Audit new proofs before treating them as established externally.

### P2. Optimal private-leaf selection
s(t)=Theta(t²) remains known. T23 improves the upper threshold to 1+floor((6t-7)floor(5(t-1)/4)/2) for t>=3. The old lower bound binom(t,2)+1 still applies. Exact thresholds and constants remain open; now the quadratic order of the actual exchange deficit is also known, so this selection approach need not be replaced merely to obtain correct asymptotic order.

### P3. Sharp asymptotic deficit (order resolved)
T20 anchor/probe construction and T18/T23 upper bound establish D(r)=Theta(r²). In particular liminf D(r)/r²>=1/4 and limsup D(r)/r²<=15/4 from self-contained proofs. T22 establishes D(r) is eventually constant at fixed r as min(k,M-k) grows. Determine the sharp coefficient, existence of limit as r grows, exact finite values, and whether floor((r-2)^2/4) is optimal. Study the two-alternation construction's quantitative representation cost. No literature novelty claim.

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

## Checkpoint-specific priorities
Audit T20–T23; use exact type pruning for remaining finite patterns; improve symmetry and incidence-pattern enumeration. Keep original savepoint and audit unchanged. See RESEARCH_REPORT.md and test logs.
