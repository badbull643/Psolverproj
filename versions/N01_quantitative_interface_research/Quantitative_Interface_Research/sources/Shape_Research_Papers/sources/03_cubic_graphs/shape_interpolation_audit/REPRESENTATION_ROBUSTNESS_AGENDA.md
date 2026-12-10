# Representation robustness — retained research agenda

Added 4 December 2026 at the user's request. This is a durable research note, not a claim that work will take place in the background. It supplements, not replaces, the original programme.

## User's research note (retained)

> There are several parts of The Shape of a Problem tackling precisely this question. In fact, I would argue that representation robustness is one of the central threads connecting the entire paper.
>
> The question is whether difficulty belongs to the problem itself or merely to the particular way we have chosen to express and solve it.
>
> Using the PDF page numbers, these are the most relevant sections.
>
> 1. Representation transport — pages 9–11
>
> This is the most direct mathematical treatment of the question.
>
> Theorem 6.1 establishes an exact criterion for determining whether conceptual accessibility is preserved when a problem changes representation.
>
> The paper demonstrates that even a cheap, reversible change of coordinates can alter the difficulty of accessing a concept.
>
> The theorem then establishes conditions under which this difficulty is preserved.
>
> What remains unresolved is whether these conditions can be extended from individual concepts to all possible solution trajectories across substantially different mathematical methods.
>
> 2. Individual bypass theorem — page 7
>
> This tackles the question from the opposite direction.
>
> It demonstrates that an individual concept can be avoided, under specified conditions, without making the solution prohibitively expensive.
>
> This is important because it rules out a naive interpretation of intrinsic difficulty: the fact that a concept appears in many efficient solutions does not necessarily mean that it is essential.
>
> The difficulty may lie somewhere deeper than any individual step.
>
> 3. Collective necessity — pages 8–9
>
> This is where the paper demonstrates that freedom to change methods has limits.
>
> Although individual concepts can be bypassed, avoiding an entire family of concepts can make an otherwise simple computation exponentially expensive.
>
> This suggests that the enduring structure of a problem may reside in relationships between families of concepts, rather than in particular constructions.
>
> 4. Bottlenecks, substitution distance and slack — pages 22–105
>
> This companion manuscript develops the original theoretical machinery for investigating robustness.
>
> Three ideas are particularly relevant:
>
> Concept | Purpose
> --- | ---
> Substitution distance | Measures how different alternative constructions are.
> Slack | Examines how additional resources change what solutions are possible.
> Bottleneck families | Identify collective requirements that individual substitutions cannot eliminate.
>
> These concepts are intended to distinguish temporary obstacles imposed by a particular method from more persistent structural obstacles.
>
> 5. Vertex-cover candidate proof — pages 14–21
>
> This is the strongest quantitative test of the idea.
>
> Rather than merely proposing that difficulty survives alternative methods, it attempts to prove that difficulty persists despite allowing branching, dynamic programming, memoisation, decomposition, LP pruning and proof reuse.
>
> If verified, it establishes robustness across all strategies permitted by that certificate system, though not across unrestricted mathematical methods.
>
> 6. The independent transport obligation — page 12
>
> Section 8.1 explicitly identifies the outstanding research challenge.
>
> It requires a mathematical demonstration that changing representations preserves relevant solution trajectories, resource costs and conceptual encounters.
>
> Section 8 also proposes developing independently verifiable obstruction criteria capable of explaining why efficient bypasses are impossible.
>
> These are the two most important unfinished components of the wider theory.
>
> How they all connect
>
> Bottleneck theory
>
> Identifies what may be collectively unavoidable.
>
> Bypass and collective necessity
>
> Establishes what can and cannot be avoided cheaply.
>
> Representation transport
>
> Establishes conditions under which accessibility survives a change of representation.
>
> Vertex-cover candidate proof
>
> Tests whether substantial difficulty survives multiple proof techniques.
>
> General theory of robust difficulty
>
> Remaining research objective
>
> Characterise which structural obstacles survive an entire specified class of changes in method.
>
> What I think is still missing
>
> The missing piece is a general structural invariance theorem.
>
> Such a theorem would establish conditions under which a fundamentally different method of solving a problem cannot eliminate its underlying costly structure, but can only transform or relocate it.
>
> The manuscript already contains pieces of the mathematics needed to investigate this. However, it does not yet establish the connecting theorem, and what constitutes a reasonable change of method must itself be defined precisely.
>
> If I were directing the next stage of this research, I would concentrate on representation transport and its relationship to collective bottlenecks.
>
> That appears to be the most direct route towards answering the original, fundamental question:
>
> Does a problem have a shape of its own, independent of the particular way we choose to solve it?

## Integration and status clarification (assistant's additions)

Checked the revised 118-page `Shape_of_a_Problem_Volume_I_Mathematics_Revised.pdf` from the original archive using text extraction. The foundation starts at PDF p.5; individual bypass is on p.7, collective necessity on pp.8–9, transport on pp.9–11, independent obligation §8.1 on p.12, graph candidate on pp.14–21, companion begins p.22. The user's page references are to this revised edition; the original foundation is separately paginated. Keep the original text and status caveats. Theorem 6.1 is a pointwise, finite semantic cylinder-image criterion, not a theorem of solution-trajectory simulation. Its block corollary is a forward lift, not a reverse lower-bound transport. Theorem 5.1 gives an exponential constrained size with an exponentially large explicit forbidden list but succinct membership rule; the free-witness polynomial-list question remains open. The random-cubic result is an internally audited stretched-exponential candidate for the specified B/M/A certificate system, not a result about all algorithms or unrestricted proof methods. The stronger exponential claim remains open.

The user's note is consistent with the programme already recorded in START_HERE.md, RESEARCH_METHOD.md, RESULTS_AND_DEPENDENCIES.md and foundation §8.1. It sharpens the long-term unifying goal: an independently checkable structural obstruction criterion together with transport under an explicit class of admissible changes of method.

The present checkpoint adds a particularly useful negative test: identical inputs and output, identical gate basis, but different witness quantifiers. Polynomially many three-partner prescribed stars enforce an exponential parity computation, whereas the same indicator targets admit an ordinary linear-size avoiding circuit if witnesses may change. Thus a transformation that preserves the required function but fails to preserve the avoidance quantifier does not transport the lower bound. This is not a change of input coordinates; it is a change of admissible trajectories, which the future theory must distinguish from representation transport.

### Focused future tasks

1. Specify the admissible transformation: semantic map of domains and targets, raw/output baseline, allowed intermediate observations, witness quantifier, recovery budget and resource distortion. In particular distinguish a chosen hard witness from existence of some hard witness.
2. Prove forward and reverse trajectory simulations separately. A local certificate equivalence does not imply a circuit or proof simulation. If all new avoiding computations at budget k' yield old avoiding computations at budget k with cost <= a s+b, lower bound G_new >= (G_old-b)/a follows, with feasibility conventions explicit. A forward simulation alone only supplies the opposite upper-bound direction. This inference is already in the foundation; the research task is to establish nontrivial hypotheses ensuring it.
3. Test collective bottlenecks rather than single named concepts; preserve the two quantifier orders (each target has some hard witness, versus a common prescribed collection protected by every gate). Try negative tests first: the cheap parity coordinate change, independent address bits, and the new prescribed/free-witness separation.
4. Search for a structural transport certificate that can be checked independently of enumerating all trajectories, and that controls both cost and encounter-budget distortion. Start in finite Boolean models before making any claim across mathematical methods. Keep candidate graph and mixed-fibre audits separate; seek independent verification rather than treating inherited internal checks as certification.

Open research objective: a general structural invariance theorem for a mathematically specified class of method changes. No such general theorem has been established by this note.

### 4 December 2026 — joint certificates and budget slack

The dense-target checkpoint established block-local full-trajectory reverse transport with distortion b*k. `FORBIDDEN_COEFFICIENTS_AND_SLACK_TRANSPORT.md`, §7, refines this using the actual named preprocessing vocabulary: lambda_A(r) is the worst joint raw-B certificate cost of <=r old preprocessing observations, and tau_A(k)=min(n,max_r(lambda_A(r)+k-r)). This yields G_A(k)<=D_A+G_B(tau_A(k)). The inverse encoder supplies the other direction. One changed block of size b gives additive distortion k+b-1, rather than b*k, for k>=1. Crucially, if tau_A(k_-)<=k and tau_B(k)<=k_+, the inequalities sandwich G_B(k) between G_A(k_-)-D_A and G_A(k_+)+D_B. A superpolynomial lower bound at k_- and feasibility at k_+ therefore transfer finite superpolynomial hardness when encoders have polynomial costs. This is a concrete slack-interval criterion, not a claim that such an interval has been established for the unresolved explicit-list problem. Keep obligations fixed across all budgets, and never infer finite hardness from a lower bound alone. Next transport task: test this criterion on known foundation constructions and seek nonvacuous examples; investigate independently checkable transport certificates beyond block locality. Original note retained unchanged above; general structural invariance and graph/mixed-fibre audits remain outstanding.

### 4 December 2026 — exact anchor shifts and admissible translation cost

`LOCAL_PREFIX_ESCAPE_AND_ANCHOR_TRANSPORT.md`, §6, tests the slack criterion on foundation Theorem 5.1. Its list includes a pair parity already recoverable at budget two, so no positive upper feasibility slack exists at k=1. The criterion does not transport finite hardness here. Instead, a direct same-budget theorem: changing the raw anchor from z to z XOR a·x for an allowed coefficient a changes the exact optimum to distance(a,b) in the same permitted graph, with all semantic targets retained and baseline-eligible at budget one. For the duplicated Gray path, moving to the first neighbor preserves exponential avoiding cost, while moving to the final predecessor reduces it to one. In the full Gray-path sparse-endpoint variant the destructive encoder and inverse each cost only three ordinary gates on four bits; its avoiding translation cost is exponential. The example is exponential in input dimension with a succinct forbidden region, not a polynomial explicit-list lower bound. It demonstrates the limits of ordinary cheap reversible representations and supplies a sharply analyzable candidate for admissible translation distance. Next structural task: independently verifiable conditions for joint safe replay after a translation, not just existence of safe encoders in isolation, and composition of such simulations under a specified class of methods. All original objectives and independent audits remain outstanding where previously marked.

### 4 December 2026 — compositional transport and target-relative certificates

`COMPOSITIONAL_TRANSPORT_AND_LOCAL_CONFINEMENT.md` exhibits a nonlinear reversible two-gate encoder (a,b,c)->(a,b,c XOR ab) and two-gate replay, each avoiding alone, but their joint vocabulary exposes the same target completely. Thus inexpensive individually avoiding translations do not suffice. A sufficient same-budget simulation certificate replaces every subset of encoder observations, at every baseline-hard point and for every target, by no more baseline observations in the new representation whose matching opposite-target set is contained in the original matching set. The condition permits weaker, target-relative containment rather than full cylinder containment. At k=1 preserving all baseline-hard points suffices; a nonlinear reversible example satisfies it both ways even when raw-only same-budget cylinder transport fails. For a single target with both fibres >=2 this condition is exact for arbitrary vocabulary extensions, not necessarily for realizable circuits. General lists have an exact saturation test over witness tuples at k=1. Universal replay-safe encoder cost defines a directed extended distance with triangle inequality; in the anchor family it equals permitted graph distance exactly. This connects the earlier substitution-distance idea with compositional trajectory simulation. The operational definition alone is not an independent obstruction certificate; checkable conditions are the substantive task. Need simpler succinct structural criteria, nonvacuous slack-bearing families, and independent graph/mixed-fibre audits. No general invariance claim.

### 4 December 2026 — structural transport through residual colouring

`STRUCTURAL_TRANSPORT_COLOURING.md` gives an exact fixed-witness condition for universal preservation under arbitrary observation-vocabulary extensions at any recovery budget: for an encoder subset of r observations, take its combined exclusion set U, residual R, and q=k-r; a destructive extension exists iff a q-colouring of R has more than k-|J| colours on R outside every baseline union A_J covering U. For q=0 direct cover test. This reduces to polychromatic hypergraph constraints, compressible by capping identical incidence classes at q tokens. For fixed k and explicit truth tables, failure has a polynomial certificate; preserving every hard witness suffices for actual circuit replay. A family of two-gate reversible nonlinear encoders at k=n-1 is universally replay-safe even though the prior equal-cost containment criterion fails: the sole baseline-hard witness has a residual k-point colouring obstruction requiring all k-1 colours on every (k-1)-subset. An explicit O(k^3)-gate B circuit establishes nonvacuity. This is a one-way finite simulation, not superpolynomial hardness or two-sided invariance. Fixed-point arbitrary extensions differ from gate-realizable trajectories and from merely retaining some witness. Next: investigate gate realizability of destructive partitions and independently checkable obstructions. The mixed-fibre and graph candidates were selectively reread; 336 sampled mixed-fibre checks passed, full rerun timed out, external/independent review outstanding. No status upgrade. General structural invariance, positive upper slack on a hard family, and polynomial explicit-list finite hardness remain open.

## Latest continuation: observation realizability and closed-library transport

See `REALIZABILITY_AND_CLOSED_LIBRARY_TRANSPORT.md`. The common-witness compiler proves that any admissible vocabulary extension can be realised at a protected point with all gates dominated there by raw or desired observations. Hence for one target (including freely chosen witnesses) the arbitrary-vocabulary and actual-circuit universal replay tests agree, at all budgets. For lists, a three-input, 30-target reversible counterexample establishes strict separation, even with finite one-gate B solution and two-gate encoder. A seven-class inductive library certifies actual universal replay while an unreachable singleton observation destroys abstract avoidance. General exact finite trajectory criterion: enumerate hard-witness tuples and maximal compatible families; saturate from actual raw operands and constants inside each family; only consider closures containing f, then test their union with encoder. Not efficient in general; next direction is succinct closed-library invariants for globally dependent computation, with an explicit connection to generation cost and robust lower bounds. No new finite-hardness slack example, no resolution of polynomial explicit-list finite hardness, no new audit of outstanding candidates. All new proofs internal. Verification scripts and actual logs included in checkpoint. This entry supplements the preserved user note.

## Latest continuation: direct prohibition and quantitative frontiers

See `DIRECT_PROHIBITION_AND_QUANTITATIVE_FRONTIERS.md`. New direct-only compiler: a seed library with >m(n+1) classes permits any allowed parity by shifting its XOR chain by a suitable already constructed seed; shared affine buffers and three-copy decoding then give O(nm+n^2+L) for feasible direct prohibition with polynomial m and sufficient dimension. This is NOT actual avoidance, which is stronger. Consequence: any jointly avoiding library containing a real solution and with a polynomial-size one-gate frontier admits polynomial-size actual avoidance, at any recovery budget. An independent Boolean-ring small-doubling dichotomy gives a quadratic library-size bound unless the library is almost the full function space. At k=1 indirect destructive single-gate exits are exactly fibre-subset intervals for one-sided hard residuals (count 2^already-exposed-on-that-side); two-sided residuals admit only direct target exposure. A maximal safe library with polynomially many such exits cannot certify finite superpolynomial hardness. If a common avoiding library confines all replayed computations and contains a realizable encoder, its frontier can be used to compress the encoder when polynomial in size. This does not prove general invariance or transport a hard family; a hard-family certificate would need a succinct description of a large frontier and genuinely accumulated exposure. Next focus on residual-set dynamics and quantitative invariants; preserve graph and mixed-fibre audit statuses. All proofs internal, finite tests and actual logs retained. No new positive-slack or explicit-list lower bound.

## Accumulated-exposure checkpoint

`ACCUMULATED_EXPOSURE_AND_SINGLETON_OFFSETS.md`: internal proof of unconditional O(n^2+L) bypass for all polynomial lists of balanced targets at k=1, and for mixed lists when each unbalanced minority has a point outside the smaller output fibre and one raw corner. Nested-fibre lemma and exact nonlocal affine-shift rank diagnostic. A fixed selected witness tuple is protected throughout the new prefix and compiler; this illustrates a compositional certificate without assuming independent avoidance composes. No new general representation transport or positive-slack hard family. All earlier transport obligations and candidate audit statuses unchanged. Next address the obstruction from unbalanced minority sets to nested preparation, not mere target density; if no bridge to original objective, pivot to independent obstruction and representation audit tasks. Tests and actual log retained; no independent review.

## Nonlocal escape checkpoint

At k=1, a fixed witness tuple yields target-relative affine quotient classes on T_i=O_i union {w_i}. A seed g has every affine shift safe iff [g|T_i] differs from [h_i|T_i] modulo restricted affine functions for each i. Invertible affine changes preserve this quotient test and difference ranks; constructibility of g, ordinary encoding cost, and admissible translation cost remain separate. Under the cardinality hypothesis in `NONLOCAL_ESCAPE_AND_AFFINE_ORBITS.md`, a clean seed or sufficiently many safely available shifts in one affine orbit yields a polynomial-size continuation. A small number of affine orbits in a feasible circuit also yields a polynomial bound under a high-rank condition. No lower-bound transport or general invariance theorem claimed. The counterexample to universal singleton construction is a method-specific obstruction with one-gate optimum. Next: study global transitions among target-relative affine cylinders, not singleton refinement. Previous independent proof audits remain outstanding.

### Relative affine orbits and diverse reservoirs

`RELATIVE_ORBITS_AND_DIVERSE_RESERVOIRS.md` replaces global affine-orbit counts by orbits of signatures on the union of protected witnesses and opposite sets. The bound depends on ranks relative to the affine hull of that union. Safe representative substitution plus finite-signature discrepancy lifting preserves full output equality. A diverse reservoir of actual signals with distinct witness-relative difference patterns on every star allows parity synthesis even across different global affine orbits; its failure has a polynomial-size cover by exact restriction slices, but the slices themselves may be enormous. These combinatorial relations are invariant under invertible affine point relabelling, not automatically under arbitrary computational representations. Gate-realizability and cost still need separate transport proof. No new general lower bound or independent proof audit. Preserve original agenda and outstanding transport, slack and audit obligations. Next test whether restriction slices permit a genuine constraint-elimination theorem; avoid indefinite further conditional seed counting.

### Restriction-slice traps and exact budget slack

`RESTRICTION_SLICE_TRAPS_AND_BUDGET_SLACK.md`: the proposed automatic difference-mask elimination fails even with exponential opposite-set cardinality. The paired-coordinate anchored parity library has 2^r signals in one restriction slice, each pairwise XOR exposing a different prescribed star; the whole actual prefix has a linear-size restriction cover. The optimum is nevertheless linear, so no hardness conclusion or impossibility of other decompositions. Park the affine-offset/cover route unless a genuinely new bridge to finite feasibility emerges. Exact macro-closure theorem: allowing every Boolean function of <=t existing observations divides pointwise certificate complexity by t with ceiling, hence divides the maximum common avoiding budget by t with floor. A single actual binary gate erodes certificate complexity and common budget by at most one; any d gates are safe given d units of slack. Terminal/maximal avoiding libraries at budget k have no upper slack. These exact bounds apply to fixed obligations and expose why maximal-library arguments alone cannot preserve positive slack. They do not supply a finite hard family. The original CMM geometric theorem was checked against the source PDF and its use in the random-cubic candidate's local Gaussian kernel re-audited internally; no full or independent proof audit or status upgrade. Next prioritise original certificate-rule and addition-elimination audit, and hard-family invariants stable under bounded macro expansions. All prior open obligations remain.

### Graph slack, edit robustness and witness resilience

`GRAPH_SLACK_EDIT_ROBUSTNESS_AND_WITNESS_RESILIENCE.md`: conditional extension of random-cubic candidate to every true upper bound t<=floor(.47n) and uniformly to edited graphs whose symmetric edge difference is incident to <=floor(n/200) vertices. A common induced core inherits the same locally consistent laws; the lower-bound potential retains a linear margin. At relaxed endpoint graph slack >=.005n-O(1) even after edits. This is graph proof slack, NOT recovery-budget slack; same certificate rules with explicitly relaxed root, not all algorithms. Deterministic whole-proof projection/padding in B/M and B/M/A gives two-way cost inequality P_B(t+d)<=P_A(t)+2d+1 for graphs agreeing after deleting d vertices (and reverse); does not give reverse full-system simulation or tight-bound equivalence. Candidate remains conditional, no independent review. Exact original reduction.tex source rules reopened and fact geometry, LP, addition elimination re-audited; actual inherited and new replays passed. Circuit pointwise destructive distance equals max(0,C-k) for k>=1 and actual operands. Free-witness destruction can be exponentially more expensive in slack: multiplexer with r address bits, 2^r data bits has raw Cmax=r+1 but needs Theta(2^r) new binary gates to expose all points at k=1. This measures destruction, not the constrained cost of a required solution. No new positive-recovery-slack finite-hard family or explicit-list lower bound. Next prioritize independent review of graph candidate and the relationship between whole-target resilience and actual avoiding cost; keep general structural invariance and mixed-fibre independent audit outstanding.

## New explicit research strand: false statements and impossible proofs

User instruction: “Go for it (also as a research note make sure impossible proofs are handled as well so the graphs of wrong statements are analysed)”.

Study proof-search graphs of false statements as mathematical objects in their own right, not just as infinite values of proof size. Distinguish semantic falsity, true but unreachable/unprovable in a specified system, unresolved status, and finite but expensive proofs. For each model specify soundness, completeness, permitted inferences, proof cost, countermodel/refutation cost, and which structural obstruction is certified. Never infer falsity from a timeout or a failed route. Analyse both the true and false regions, transitions, sharing, countermodel transport, and distance from the truth boundary; distinguish finding a witness from checking one. For arbitrary systems use least derivability fixed points and backwards blocking sets; cycles alone do not establish finite proofs. For graph independence bounds use the countermodel basins and full-system cover-guided obstruction route in FALSE_STATEMENTS_AND_PROOF_GRAPHS.md. Retain independent review of random-cubic candidate; false-root analysis does not establish its finite lower bound. Keep Boolean whole-target resilience distinct from avoiding solution cost. Park affine-offset refinements.

### Truth boundary and countermodel repair

`TRUTH_BOUNDARY_AND_COUNTERMODEL_REPAIR.md`: exact directional vertex-supported edge-edit thresholds on fixed vertex set. True to false costs t+1-alpha(G) if alpha<=t<n; false to true (t>=1) costs transversal number of independent (t+1)-sets, also exact deletion repair. Falsity can survive edits beyond its signed defect via redundant countermodels, even when no single witness survives all edits. Complete multipartite example has defect 1 and arbitrarily large repair distance but linear correct-bound proof in B/M/A. For tight false root of exact-threshold all-pivot branching, each union of untouched components is forced into any explicit universal false blocker, hence >=2^r states for r components; equality for disjoint K4s, while fixed-order false DAG and true proof linear. This is NOT a symbolic description lower bound or full original-system blocker optimum. Given vertex order of frontier width w, O(n2^w) supports suffice for an actual B proof of the tight true bound and an O(n2^w) max-plus conditional representation evaluates all induced-support truth boundaries with witnesses; arbitrary threshold fixed-order graph O(n(t+2)2^w). Edits supported on d vertices allow width <=w+d by putting edited vertices first. Standard frontier DP and search-to-decision are background, no novelty claim. Exact tests and log preserved. Next study symbolic countermodel strategies and their connection to nearby true proof size, not merely counts of explicit states. No new graph candidate status upgrade, independent review, mixed-fibre audit or Boolean finite-hardness theorem. Preserve user's false-statement instruction and separate truth from derivability and discovery from verification.

### Symbolic false-region complexity

`SYMBOLIC_FALSE_REGION_COMPLEXITY.md`: specify exact monotone (binary AND/OR, shared DAG) circuit for all induced-support falsity at threshold t. A fixed selector conflict graph G(M,k), with q=binom(k,2) clique groups and N=qM(M-1), admits a zero-gate monotone projection from CLIQUE(M,k) to F_{G,q-1}. Using the published monotone clique lower bound (CCC 2025 Corollary 5, earlier CKR theorem also sufficient) at k=floor(M^{1/4}), size is 2^{Theta(N^{1/10} log N)} with matching exponent DNF upper. The dual true-region function in deletion bits has identical complexity. Yet tight full-graph true proof is O(N) in B/M/A and individual false root has a short explicit countermodel. Thus this is a lower bound on exact classification of all supports in a restricted language, NOT short-root disproof or arbitrary symbolic obstruction size, nor proof verification complexity. Numerical defect 1 but exact repair distance M(M-1) for k>=3 by counting incidence of injective countermodels. Uniform monotone lower survives arbitrary edits supported on <=floor(M/4) selector vertices: remove their underlying labels, restrict to intact induced selector graph. Relaxed true bound q+d remains easy; exact q preserved for addition-only edits. Fully expanded support branching DAG B compiles to <=2qB monotone gates via threshold recurrence; stretched-exponential B lower with sharing but not for threshold pruning or general certificate system. This connects with earlier width upper bound. Actual finite checks preserved. Established external dependency, no claim of independent reproof or novelty. No new random-cubic status upgrade, mixed-fibre audit, Boolean avoiding-cost theorem or unrestricted invariance. Next test exact conditions for compiling uniform locally checkable proof/countermodel constructions into symbolic classifiers, maintaining distinction between all-support classification and single-root proof size. Preserve user instruction to analyse impossible proofs, including true-but-unprovable in incomplete systems.

### Local certificates and uniform obstructions

`LOCAL_CERTIFICATES_AND_UNIFORM_OBSTRUCTIONS.md`: exact identity alpha(G[W])=max over full injections a of |I_a intersect W| for all supports of selector G(M,k). A full injection certifies false bound; a c-colouring of labels separating every retained selector certifies alpha<=q-L(k,c), where L is minimum sum of binom(colour-class sizes,2). For even k=Theta(M^{1/4}), c=k/2, L=c. Both certificate types are short independently checkable explanations, not claims about B/M/A proof sizes. Positive supports upward closed, negative downward closed. Using de Rezende–Vinyals CCC 2025 Theorem 3 clique-colouring lower bound, every monotone separator even just on this promise is M^{Omega(k)}; exact all thresholds q-c..q-1 have size 2^{Theta(N^{1/10} log N)} by counting available selectors for every injection. Same promise labels persist under arbitrary vertex-supported edits d with q-c+d<=t<=q-d-1; midpoint and d<=floor(c/4) give both true and false slack Omega(k), uniform lower bound without changing projection. Not positive-slack root proof hardness. Quantitative assembly: with b certificate bits, fixed-certificate AND/OR verifier size p, at most r distinct negatively used raw support coordinates per mode, monotone separator of size <=2^{b+r}(p+r+2) via guarded cofactors/upward closure (negative promise downward closed); thus b+r+log2(p+r+2)>=Omega(k log M). Natural injection bit length optimal in order for polynomial positive verification. No claim for arbitrary intermediate negation. Finite explicit ground positive rule systems compile via <=A rounds to <=2AR gates (A atoms, R total rule arities+heads), linear if acyclic; conversely monotone circuits yield acyclic ground rules with linear overhead. Rule schemata may hide exponentially many ground instances; no per-input proof lower bound. Actual checks in log. Source theorem checked, no independent graph or mixed-fibre audit, no new Boolean avoiding-cost result. Next: test exact simulation of original proof operations into uniform classifiers or isolate which operations break it; avoid further parameter refinements without such a bridge. Retain independent review and false-statement strand.

### Parametric certificates and cubic uniform obstructions

`PARAMETRIC_CERTIFICATES_AND_CUBIC_OBSTRUCTIONS.md`: every fixed valid original E/W/C/L/T/S certificate P of (H,b) gives monotone unary-threshold upper estimator a_H(x)<=U_P(x)<=x(V(H)), U_P(1)<=|H|-b-1, size O(n^3(s+1)). E is max of weighted branches, W pads isolated vertices, C sums, L fixes half-integral fractional matching and uses weighted edge OR plus residual singleton weights, T=0. S propagates max weighted independent-prefix estimates on chosen take/skip dominator edges, caps at j-g, then uses corrected forced-set residual at closed facts and terminal cap. Handles overcoverage, decreased costs and sharing; no search for P. E/T and complete exact-coverage segments exact on all supports; legal overcoverage on P3 and fixed LP on P4 show precision loss even with tight full-support proofs. A library of fixed templates U_P+x(outside H) covering promised true supports compiles (by duality) to monotone false-region separator of size O(n^3 total nodes), hence lower on uniform grounded library, not any individual proof or all algorithms. New direct cubic support projection for arbitrary simple A: odd path gadget with distinct ports, first port controlled by x_v, all others retained; baseline d_v-1 plus bonus iff all ports chosen; cubic padding via K4 with subdivided edge, attached at subdivision vertex, adds 2 independent of external endpoint. Exact alpha(C(A)[projected W])=B+alpha(A[W]), n=O(|V|+|E|). Combine selector clique-colouring promise and published de Rezende–Vinyals Theorem 3: cubic monotone classifier and original-system template library require 2^{Omega(n^{1/20} log n)}; positive slack and bounded vertex-supported edits preserve promise as before. Short explanations both sides, not necessarily short original-system proofs; no claim on full cubic root cost. Actual tests preserved. Next prioritize a genuine individual-proof bridge (communication/interpolation, accounting for input-dependent rule selection) and independent random-cubic/mixed-fibre review rather than further uniform refinements. Original false-proof strand retained, no Boolean hardness or general invariance resolution.

## Latest continuation: individual proof interpolation and explicit cubic hardness

`INDIVIDUAL_PROOF_INTERPOLATION_AND_CUBIC_HARDNESS.md` replaces the need for a uniform library by one fixed graph of labeled cross-conflicts between two private certificate families. For any B/M/A proof of a true bound t less than the sum of the private witness sizes, rectangular threshold interpolation constructs a binary monotone separator of size O(n^3 s), including arbitrary sharing and addition. Build left position-pair injection selectors and right label-pair colouring selectors; exact optimum is a+b-D, with D the balanced monochromatic-pair count, D=k/2 for even k,c=k/2. CCC 2025 Theorem 3 of de Rezende–Vinyals gives individual proof lower bound exp(Omega(N^{1/10} log N)) at all true thresholds up to a+b-1. The path/filler cubic embedding preserves both private independent witnesses and cross-label implications, not just optimum, giving exp(Omega(n^{1/20} log n)) on an explicit cubic family. Earlier B/M/A bridge transfers to original E/W/C/L/T/S system with polynomial overhead, subject to its correctness. Common induced-core restriction transports the interpolation obstruction after d supported vertex edits; t in [T-c+d,T-d-1] remains finitely hard, including positive slack at midpoint for d<=floor(c/4). The result is independent of the random-cubic candidate, not an exponential-in-n or all-algorithms theorem. False bounds have explicit countermodels in the unedited family and no sound proof; retain user's wrong-statement strand. A separate source-audit guardrail flags the apparent pigeonhole counterexample to Lemma 5.3 in the accessible BIS manuscript; no new result relies on it. Actual finite tests and logs included. Priority: adversarial independent review of this new proof and earlier original-system bridge; preserve the random-cubic independent review packet and mixed-fibre audit separately. No new general Boolean avoidance theorem or general structural invariance claim.

### Adversarial audit of individual interpolation and interaction bottlenecks

`INTERPOLATION_AUDIT_AND_INTERACTION_BOTTLENECKS.md`: reopened exact original rules and prior full-system bridge, prior interpolation proof, CCC 2025 Theorem 3(4). No fatal issue found in focused internal audit; independent review outstanding, external theorem not reproved. New diagonal interpolation stores only i+j=t+1, with Delta_p=max(0,A_W+B_W-t) active states for private witness maxima A_W,B_W. S_mon <=(2n+4) sum_{B,A} Delta_p+O(1) <=(2n+4) sum_{B,A} mu(W_p)+O(1), where mu is maximum matching across labelled partition. Thus superpolynomially many cross-supported B/A lines even with all true separable facts free, no counting unfolded paths. Matching volume is independently checkable but not a sufficient hardness condition on arbitrary graphs. New O(n^2) B/M/A proof of relaxed endpoint T on the cubic family: induct over original clique groups, branch successively on odd ports of one path, first missing port reduces path bound, all chosen ports block one port in every remaining gadget; reuse rest proof by M, use disjoint path matchings and filler bounds. Complete unedited three regimes in B/M/A: false t<T-c (explicit maximum countermodel), finite hard T-c<=t<T, polynomial t>=T. Edits retain false t<T-c-d, hard T-c+d<=t<=T-d-1 and polynomial t>=T+d; unspecified strips not classified by these inequalities. Full-system hard transfer depends on earlier bridge, no converse upper-bound claim. Actual regression logs included; relaxed source-root assertion changed only in copied checker to allow stronger bounds. Prepare explicit individual-proof review packet separate from random-cubic packet. Next investigate original-system easy endpoint only if a direct simulation can be proved, then return to general structural invariance and original Boolean explicit-list objective; no new mixed-fibre/random-cubic review or Boolean lower bound. Retain explicit false-statement strand. All prior archives unchanged.
