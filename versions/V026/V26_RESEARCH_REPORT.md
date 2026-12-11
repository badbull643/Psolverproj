# Shape of a Problem · V26
## How a failed proof can specify the next mathematical object
11 December 2026 · First executable investigation of an elementary grammar of invention

**Main result.** A demand to find a quantity that never changes can hide a simpler object. Ask what must remain true. Several equations can change into one another while their common zero set survives. For finite real affine group actions, the least degree of a separating invariant is between the least degree of an orbit equation and twice that degree. Both bounds are sharp. A five-coordinate example needs degree five for a fixed value but only three for an equation. This is an internal derivation from standard tools. No originality claim.

**Empirical result.** The exact recursive search constructed a determinant, a moment relation and a quartic without their formulas. All four primary procedures found the same 32 separations in 37 inputs. Recursive guidance reduced forward column construction and lost on runtime. After inspecting results, changing the proof requirement gave 34. This improvement also follows from ordinary forward linear closure. No general amplification result. The 37 include paired recodings, constructed controls and two reachable targets. They are not independent tests of mathematical reasoning.

**Reading order.** Sections 1–3 give the general argument. Sections 4–7 separate the frozen test, exploratory change, root control and public transfer. The executable checkpoint includes exact inputs, failures and independent verification code. The human pilot and weaker-model evaluation remain unrun.

## 1. Recurse on the question that produced the subgoal

Given maps T and points p,q, can a finite word in T carry p to q? Include the empty word. To prove impossibility, one might search for a number F with

    F(Tx)=F(x) for all moves and all x,     F(p)≠F(q).

This asks for more than the original claim. Work backwards. A sufficient barrier is a set containing p, closed under each move, excluding q. An equation vanishing on the entire forward orbit and failing at q will do, provided we prove the orbit assertion. A single equation need not define a closed barrier by itself. Its translates generate **additional obligations**. Reify these obligations as a vector space of equations on which the moves act. This gives a new object with a proof of why it is relevant.

For example start at (1,1,1,1,1). Allow permutations and changes of any two signs. Ask whether (−1,1,1,1,1) can occur. The familiar product of all five entries is invariant. The follow-up algorithm instead returned, with one-based indices,

    x₂ x₃ x₄ − x₁ x₅ = 0.

The two products agree on even sign patterns and disagree at the query. The equation can be moved to a different split by a permutation. Record all splits and the equations xᵢ²=1. Permutations reindex them, and a double flip multiplies both sides of each split by the same sign. This closes the proof without asking the displayed polynomial to stay fixed everywhere. The software obtained the equation by spanning reachable evaluations. The concise sign proof and general law below are subsequent mathematical interpretations.

### A working grammar

| Operation | Typed input → output | Legality and return obligation |
|---|---|---|
| Separate | state → component, family → subfamily | A forgotten distinction may be unrecoverable. |
| Combine | functions on one domain → products, tuples or rational sums | Compatible types and shared input. Sums need linear structure. |
| Transform | map and observable → pullback f∘T | Domain and degree bound must survive. |
| Compare | two evaluations → difference or a relation | State exactly where equality is required. |
| Collect | actions, equations or evaluations → family of objects | Allow actions to become arguments of further operations. |
| Abstract | family → span, or words → equivalent actions | Verify substitution respects the discarded relations. |
| Repeat | seeds and operations → generated closure | Supply a finite rank bound or a separate convergence proof. |

This classification overlaps. It is neither minimal nor complete. The implemented structures are rational vector spaces, polynomial rings, finite labelled sets and explicitly presented number fields. No primitive called determinant, recurrence invariant, opposite pair, or winning partition is invoked. The menu still supplies multiplication, linear dependence, an action model, and the proof semantics. The seven verbs alone cannot pick these. A canonical choice of a single point from a bare set of size ≥2 would have to be fixed by every permutation, which a transposition refutes. Collecting the whole family is equivariant. Reordering a bare set alone changes nothing.

## 2. Changing the proof requirement has a measurable price

Let a finite group G act by real affine maps. Write r for the least total degree of a real polynomial f vanishing on Gp but nonzero at q. Write s for the least degree of a G-invariant polynomial distinguishing p,q. If q belongs to Gp both tasks are impossible. Otherwise a product over orbit points of squared distances gives finite r.

**Degree comparison.** r ≤ s ≤ 2r. Subtract the value at p from an invariant for the first inequality. For the second, form

    H(x) = Σ_{g∈G} f(gx)².

Right multiplication permutes the terms. Every term vanishes at p. The identity term is positive at q and there is no cancellation. Affine substitution does not increase degree. For rational data and rational f the same construction is rational. This is the classical averaging operation applied to a square. Averaging f itself may give zero, as for an odd function under sign reversal. Equality r=s=1 is possible for the identity group. The upper bound says nothing about term count or evaluation cost. Explicit averaging can use |G| substitutions.

**Sharp family returning to the Fourier motivation.** Let H be a binary linear subspace in n coordinates, acting by sign flips. Start at all ones, query the sign pattern of b outside H. Let d be the minimum weight of a binary vector a orthogonal to H with a·b=1 mod 2. Such a exists by extending a basis of H by b and defining a linear functional. Then

    s = d,       r = ceil(d/2).

Indeed a minimum a gives the invariant product on its support. Conversely, monomials transform diagonally under signs. Every nonzero coefficient of an invariant belongs to a monomial with parity pattern in the orthogonal complement. To distinguish the query some pattern must pair oddly with b. Its weight bounds degree below. For the orbit equation, split the minimum support as evenly as possible. Subtract the two products, taking the empty product as 1. They agree on H and disagree at b. The lower bound follows from averaging. Equivalently, low-degree sign characters must collide on H and separate at b. The certificate invents a relation between two partial observations. Neither observation alone needs to be conserved.

For the even-flip subgroup only the all-ones nonzero dual vector is available. Adding all permutations preserves the full product and does not enlarge the starting orbit. Thus s=n and r=ceil(n/2), including exact doubling for even n. Finding a minimum support can itself be costly. Direct membership uses ordinary binary elimination. The formula concerns degree in this grammar, not the difficulty of the underlying decision.

**Failure of generalisation.** For T(x,y)=(2x,2y), p=(1,0), q=(0,1), the equation y=0 is stable. Any polynomial satisfying F(2x,2y)=F(x,y) has all positive-degree homogeneous components zero. No polynomial invariant separates at any degree. For T(x)=x+2, p=0, q=1 even the orbit equation fails at every degree by infinitely many roots. A residue class resolves this immediately. A change of proof obligation and a change of vocabulary solve different problems.

## 3. Two exact ways to turn a failure into a construction

### 3.1 An unmet distinction tells us which products can matter

Augment points with a final 1. Degree ≤k is represented by homogeneous degree k using this last coordinate. Index monomials by exponent vectors α. Let A have one column per monomial, stacking the coefficients of f(Tx)−f(x) for every move. Let g be the row of monomial differences at p,q. A proof is a column of coefficients c with Ac=0 and gc≠0. A full obstruction is a row λ with g=λA. These alternatives are exhaustive by elementary linear algebra.

Suppose we have solved g=λA only on products built so far. Put D=g−λA. Every possible proof must contain a monomial in supp D since Dc=gc. This is a disjunction. No particular selected monomial is mandatory. A zero coordinate today can matter after the next update.

The guided algorithm chooses the lexicographically first nonzero D coordinate. Reduce its column against the independent columns already built, recording the same operations on formal terms. If dependent, the resulting relation has nonzero g because D was zero on all old columns. Otherwise a new pivot coefficient creates a new obligation. Adjust λ using that row and older rows in reverse pivot order to restore all previous agreements. Recompute the residual by those row differences. In the stored triangular basis the new reduced column has zeros at all prior pivots, so the reverse corrections preserve later agreements. Each continuation increases rank. At most rank(A)+1 column tests suffice per degree. A zero residual certifies impossibility at this degree. This is dual-guided Gaussian elimination. There is no general reduction in total work.

**Construct the next row without building all columns.** Write α! for the product of coordinate factorials. For matrix M and |α|=|β|=k,

    [x^β](Mx)^α = (α! / β!) [y^α](Mᵀy)^β.

Compare the two expansions of (yᵀMx)^k. Thus a demanded output coefficient generates input products by multiplication through the transposed map, followed by factorial rescaling and identity subtraction. Endpoint differences start the process by expanding (p·y)^k−(q·y)^k and rescaling by α!/k!. Sparse expansions can avoid materialising entire forward columns. Dense expansions can construct essentially the entire vocabulary in the opposite direction.

**Trace.** For (x,y,z)→(x,x+y,x+2y+z), p=(1,0,0), q=(1,1,2), no affine invariant suffices. At degree two the algorithm first selects xy, whose change is x². Its endpoint difference is −1. Charging −1 to the x² row makes the discrepancy at xz equal −2+1=−1. The change of xz is x²+2xy. A second pivot uses the xy row. The change of y² equals that of xz, so the combination y²−xz is fixed and has values 0,−1. This illustrates a rejected product generating the next construction. Replace p by an inaccessible observation identical to q and all initial differences vanish. No deterministic construction on that observation restores the distinction.

### 3.2 Let a failed equation generate a space of equations

For arbitrary affine moves and degree k let v(x) list all lifted monomials. Each move induces a linear map B with v(Tx)=Bv(x). Define W as the span of v(wp) over all finite words w. Start with v(p), extend only independent evaluations by every move and stop at closure or when v(q) enters the span. With N=binomial(n+k,k) for n original coordinates, at most 1+#moves·N states are generated per degree. A discarded linear combination has all successors in the corresponding successor span. This is the reason discarding is safe.

If v(q) lies in W, every degree-k equation valid on the orbit holds at q. Otherwise choose a functional annihilating W but nonzero at v(q). The barrier is v(x)∈W. It contains p, survives each move by construction, and excludes q. Dually W's annihilator is a family of equations closed under pullback. Given one candidate f, the smallest pullback-stable span containing it is generated by its translates. Its elements vanish at p exactly when f vanishes on the orbit. This is a direct recursive test of the obligations created by the candidate itself. The executable follow-up uses the forward version, a conventional lifted linear reachability algorithm.

The rank bound covers neither bit growth nor search for the lift. Dense elimination can require order (#moves)·N³ scalar work and N² basis space. The primary matrix has (#moves)·N rows. The direct column and dual procedures can incur similar cubic work with very different constants. Word length of an accepted state is bounded by N, while coordinate sizes can grow exponentially in length. For integer matrices with maximum absolute row sum L≥1, after l steps the lifted coordinates are bounded by (L^l max(1,‖p‖∞))^k. Elimination introduces further growth.

## 4. Frozen primary experiment

The protocol, deterministic generator and primary solver were hashed before execution. Separate files record later runs. Hashes are internal integrity records, not external timestamps. Python 3.12.16, SymPy 1.14.0. The same matrices and points went to every procedure. Names are removed at the solver call. No target formula, target degree, reference classification or representation tag. The formalisation and selection of affine moves were manual. Conservation and polynomial features were supplied. Thus the experiment addresses product selection within a language. It cannot establish independent choice of that language.

Thirteen development inputs include moves on counts, a lattice, planar rotation and scaling, a linear recurrence, moments, paired shears and sign actions. S0–S11 are generated signed permutation pairs in five dimensions. Starts are shuffles of (0,0,0,3,4), queries of (0,0,0,0,5). They deliberately share squared norm. D0–D11 are the same tasks after invertible integer changes of basis, unknown to the procedures. The construction makes a quartic available by design. These are prospective generated transfer controls, not an independently curated holdout. Results are paired by construction.

| Stratum and procedure | Proofs | Forward columns | Reverse rows | Expansion products | Sum of median ms |
|---|---:|---:|---:|---:|---:|
| Development, fixed | 8/13 | 484 | 0 | 4,072 | 11.60 |
| Development, first difference | 8/13 | 472 | 0 | 3,938 | 11.47 |
| Development, recursive | 8/13 | 360 | 352 | 7,925 | 61.08 |
| Development, full kernel | 8/13 | 578 | 0 | 5,004 | 14.74 |
| S, fixed | 12/12 | 1,992 | 0 | 14,248 | 57.01 |
| S, first difference | 12/12 | 1,896 | 0 | 13,200 | 56.46 |
| S, recursive | 12/12 | 1,020 | 1,008 | 11,961 | 149.44 |
| S, full kernel | 12/12 | 2,144 | 0 | 15,372 | 38.58 |
| D, fixed | 12/12 | 2,029 | 0 | 726,553 | 7,759.85 |
| D, first difference | 12/12 | 2,047 | 0 | 734,271 | 7,506.35 |
| D, recursive | 12/12 | 1,969 | 1,957 | 963,466 | 14,819.65 |
| D, full kernel | 12/12 | 2,144 | 0 | 744,985 | 1,392.81 |

Fixed streams all monomials lexicographically until first success. First difference orders endpoint-distinguishing terms first, then retains the rest. Full kernel constructs the coefficient matrix and tests a conventional SymPy nullspace basis. The recursive arm picked 3,349 forward columns versus 4,505 fixed, but also constructed 3,317 reverse rows. It did not eliminate the cost of discovery. Lexicographic choice inside the residual support is heuristic. Requiring every term to distinguish endpoints would be unsound. For example under a coordinate swap, between (0,0) and (1,0) a linear invariant requires y as well as x, although y alone makes no distinction.

All arms agree on first successful degree. Removing products leaves one success in 37. Development degree counts are 1,3,1,3 at degrees 1–4. Each generated stratum has two quadratic and ten quartic successes. Counts of proofs in four arms are repeated verification of the same decisions. There is no coverage advantage.

**Concrete discoveries.** For the two simultaneous shears on (a,b) and (c,d), one adds second entries to firsts and the other adds firsts to seconds. The solver returns ad−bc. Substitution cancels the extra bd or ac. The initial pair of basis vectors has value one and the all-ones target has zero. For (x,y)→(y,x+y) the solver gives x⁴+2x³y−x²y²−2xy³+y⁴. This factors as (x²+xy−y²)². The quadratic changes sign under the move and the square has values 1 and 25 at (1,0) and (2,1). Factorisation is retrospective. It was not needed to verify the certificate. In the fourfold rotation case x²+y² suffices. Under independent sign flips and interchange in two dimensions the first certificate for (5,0) versus (3,4) is x²y².

**Cost interpretation.** Three rotations of four methods, identical per-method output asserted. Exact fractions, cap degree four and no extra wall cap. Timings include expansions, unsuccessful degrees, routing and proof replay. They exclude imports, human reasoning, encoding, independent audit and file output. The 9,301-byte input took about 29 ms to generate and write. The full primary process from setup through repeated JSON writes took 96.45 s, peak RSS 53,236 KiB. No per-arm RSS was measured. Expansion products count nonzero intermediate term times nonzero substitution coefficient, including replay, endpoint expansion for guidance and transposed rows. They exclude elimination, sorting, and direct endpoint arithmetic. Columns exclude replay. For D the guide retained up to 17,772 recorded basis and row entries against 11,922 fixed. Up to 130 bits were observed in recorded normalised coefficients. The kernel's basis counter covers only output, not its internal elimination. These are partial proxies, not upper bounds on peak intermediates. For a certificate with m terms and degree k, a direct unshared formula needs at most m(k−1) binary variable multiplications, m scalings and m−1 additions, balanced product depth at most ceil(log₂ k). Stored monomial lists permit direct recounting. Shared DAG minimisation was not performed.

## 5. Exploratory revision and failures

After seeing development results, the root control and partial transfer timings, we froze the forward orbit-span test in FOLLOWUP.md. The solver is conventional linear closure. It receives the same points and moves. It neither needs the winning relation nor asks for a conserved scalar. Selecting the weaker requirement was a researcher intervention.

| Development input | First fixed degree | First orbit degree | Interpretation |
|---|---:|---:|---|
| transfer | 1 | 1 | x+y already solves it |
| reachable | — | — | two transfers reach (3,0) |
| parity | — | — | use mod 2 |
| lost | — | — | identity on identical inputs, empty word works |
| turn | 2 | 2 | xy vanishes on the four axes points |
| dilation | — | 1 | y stays zero |
| orbit | 4 | 2 | xy stays zero on this particular orbit |
| recurrence | 4 | 4 | changing the demand does not always help |
| moments | 2 | 2 | y²−xz |
| shears | 2 | 2 | determinant minus initial value |
| sign3 | 3 | 2 | split 1+2 |
| sign4 | 4 | 2 | split 2+2 |
| sign5 | — | 3 | split 2+3 |

A dash denotes no certificate through degree four. The lost input models two descriptions collapsed to the same observation. There are no hidden labels in the executable instance. For example the unsigned observation x² loses the distinction between +1 and −1, even under the identity map. The program did not discover a richer anchor.

The revision adds two separations and lowers degree on three other development inputs. In each generated stratum two quadratic results become linear and ten remain quartic. The single-pass times for development, S and D were 5.25, 243.45 and 811.35 ms respectively. They include lifting, basis construction and successful relation replay against the basis. They exclude separate closure audit. Generated states across degrees 303, 2,310, 2,310. Processed states 275, 1,861, 1,861. Max stored basis cells 896, 7,434, 7,434. Largest sampled reduced integer sizes 18, 42, 100 bits. RSS 9,344 KiB. Different implementation, one pass and different obligations preclude a matched timing claim.

**Direct controls.** For S and D ordinary breadth-first enumeration, given no conjugating map, closed every actual orbit in 8–80 states, about 22.42 ms total across 24 queries including a single noisy 11 ms case. It is enough to decide all 24, far cheaper than polynomial search. For the original S inputs even the multiset of absolute values suffices. For even flips check sign parity. For the recurrence an ordinary sign-changing quadratic immediately suggests squaring. None of these finite controls is evidence for a general-purpose speedup. BFS may run forever on dilation.

**Exhaustive stress check.** Separate post hoc test on all 90 binary subspaces in dimensions 1–4 and all 1,224 queries. Direct membership agreed with the dual formula. Rank tests of all squarefree degree filtrations on the sign cube independently agreed for both degree minima. Reducing xᵢ² to 1 never raises degree, and sign flips commute with this reduction. Thus these rank tests suffice here. There were 372 reachable queries and 464, 304, 76, 8 with distinguishing weight 1,2,3,4 respectively. About 94 ms including subgroup generation and rank tests. No extrapolation from frequencies.

## 6. Can actions themselves be constructed?

The known quartics in the handover are development controls. The starting resource is expensive. We supply exact roots in rational field coordinates and a multiplication table rule. We ask which assignments of roots extend to unital rational field maps. This supplies the extension question. The program does not infer it from the words “solve by radicals”.

**From assignments to permutations.** A unital homomorphism from a field has proper kernel, hence zero kernel. Roots map to roots by the rational polynomial equation. Injectivity on a finite root set forces bijectivity. The search forms all 4⁴ assignments and discards 232 by injectivity for each run. No known group or relation filter is supplied to elimination. The retained maps become objects whose action on expressions must be consistent.

**General extension rule.** In a finite-dimensional rational algebra generated by a tuple, pair 1 and each generator with their proposed images. Keep a source basis with paired images. If a dependent source expression does not have the same dependence among images, return this failed relation. When a basis element is added, append its products by every generator on both sides. At closure the linear map on the span is well-defined, takes 1 to 1 and intertwines each generator multiplication. Induct on words and extend linearly to prove multiplicativity on the whole generated commutative algebra. Conversely any homomorphism must respect every tested relation. With dimension D and m generators, at most 1+m+mD pairs are scheduled per candidate. The map search still grows as nⁿ in this implementation. Testing a few relations without proving closure would be insufficient.

For x⁴−2 use α positive, α⁴=2, roots αiʲ. Eisenstein gives degree four and the real field lacks i, so the splitting field has degree eight. For x⁴+1 use ζ a primitive eighth root and roots ζ^(2j+1). Translating x by one gives an Eisenstein polynomial at 2, and all roots are powers of ζ, giving degree four. In each case the splitting field is normal and separable. The action on generators is faithful. The degrees independently certify the expected orders.

| Polynomial | Linear only | Product closure | Pairs processed at closure | Median ms linear / closure / SymPy |
|---|---:|---:|---:|---:|
| x⁴−2 | 8 | 8 | 360 | 2.16 / 9.16 / 2.37 |
| x⁴+1 | 8 | 4 | 192 | 1.26 / 3.00 / 2.33 |

Each linear run processed 104 pairs. Both linear spans capture opposite roots. In the second field, all four additional rejections arose from the constructed relation 1+r₀r₁=0. E.g. assignment 0321 sends this to 1+ζ⁸=2. Closure and the direct SymPy group orders agree. The latter starts from a polynomial and reports an order here, while our output also lists assignments and rejected relations. Three runs in fixed blocks, medians, no caching control. Constructing the presentations by hand was unpriced. The distinction connects to section 3.2: on one side discarded evaluation dependencies must survive every move, on the other side dependencies must survive substitution of proposed images. Reifying operations makes both checks possible. No radical criterion, general field presentation or historical rediscovery followed from these controls.

## 7. Public transfer and a preserved error

The full [2017 IMO Day 1 paper](https://www.imo-official.org/assets/documents/problems/2017/2017_eng.pdf) was selected before statement lookup. The written attempts were hashed before opening the [official shortlist and solutions](https://www.imo-official.org/assets/documents/problems/2017/IMO2017SL.pdf). See selection.md and attempts.md. Public exposure is possible. These were manual mathematical attempts, with no automatic formalisation or controlled comparison. No grade.

1. **Sequence.** Initial candidate agrees with the official residue and descent strategy (shortlist number theory, PDF page 77). Compress the +3 steps to the next square. For x≥6 in residues 0 or 1 the next root is strictly less than √x+3<x. Residue 2 escapes. Multiples of three reach the 3,6,9 cycle, the other class eventually escapes via residue 2. Here routine number theory already gives the representation.
2. **Functional equation. Initial attempt invalid.** Setting c=f(0), the frozen attempt substituted a zero a into f(c f(a))=c−f(a) and incorrectly inferred c=0. Both sides equal c. It missed both nonzero solutions. This was a proof execution and obligation error. A simple test of affine functions would have exposed it. The next argument follows shortlist A6. First use the sign symmetry: −f is a solution whenever f is, since the inner product is unchanged. Choose c≤0 without loss. The full answer is 0 and ±(x−1).
   
   For completeness, if c=0 substitute y=0. Otherwise x+y=xy has a partner y for every x≠1, forcing f(f(x)f(y))=0. A zero other than 1 would therefore force c=0. Since f(c²)=0, we have c=−1 and the unique zero is 1. Putting y=1 gives f(x+1)=f(x)+1. If f(a)=f(b) for a≠b, choose integer N with b+N<0. Take real roots u,v of the quadratic with sum a+N+1 and product b+N. Neither is 1. Substitution yields f(f(u)f(v))=−1, hence f(f(u)f(v)+1)=0, forcing a zero among u,v, a contradiction. Injectivity now gives f(t)f(−t)=1−t² and f(t)f(1−t)=t(1−t) by substituting the respective pairs. Subtract using the unit shift. This yields f(t)=t−1. All three solutions check directly. The uniqueness and injectivity bridge was learned from the published solution.
3. **Pursuit.** The frozen two-path proof agrees in mechanism with shortlist C5. Identical reports are the shared-information constraint. A 200-step block makes the forward cost of a unit lateral ambiguity small. For distance d and δ=200−√39999 the next squared distance is at least 1+max(0,d−δ)². For d≤100 the gain exceeds 0.49. For larger d the bound keeps distance above 100. Five million full blocks suffice. The argument works against each fixed guaranteeing strategy by precomputing a compatible path in each block. The idea felt familiar. No inference about independent discovery.

No executable arm solved the natural-language paper. The finite-dimensional grammar does not itself select residue descent, substitutions with exceptional values, or a family of indistinguishable histories.

## 8. Provenance, related work and next question

The unchanged guide and master handover, V23 synthesis, V24 and V25 reports were read. All 52 inherited manifest entries and 34, 39, 34 entries in the V22, V24, V25 standalone manifests checked. The original master ZIP is included byte-for-byte in the continuation. Its historical results remain in force, including earlier losses to conventional comparators, V24's timeout and stronger matched coverage, V25's prime-power, nonlinear and overlap failures, and the earlier 48-output pilots with no complete proofs. The complete original N176 was unavailable. No claim of recovery.

**Verification.** audit.py uses a separate polynomial-ring implementation for 128 proofs, 98 guided obstructions across 2,108 coefficient identities, and an independent exponent test for 96 root records including 68 rejected relations. About 1.82 s. An initial audit was launched before the last input finished and stopped at the completeness assertion. Its log is retained. The unchanged audit then passed. orbit_audit.py checks 117 degree profiles by exact ranks, attainable basis states and containment of successors on positive cases or query membership on negative cases, about 1.79 s. Internal checks share Python and SymPy and do not constitute peer review. Manual derivation, literature review, environment preparation and interpretation are unmetered. No end-to-end human cost advantage can be inferred.

**Closest precedents consulted.** These connections constrain the claims of this checkpoint.

- [Colton, Automated Theory Formation in Pure Mathematics](https://era.ed.ac.uk/items/907e65a9-0410-4e9f-9923-58e572aec62d) and [Llano, Ireland and Pease, Discovery of Invariants through Automated Theory Formation](https://arxiv.org/abs/1106.4090) precede this work on generating concepts and using proof obligations to seek invariants.
- [Alur et al., Syntax-guided synthesis](https://escholarship.org/uc/item/1g67m7hp) separates a syntactic search language from a semantic specification. That distinction is central to the supplied-grammar limitation here.
- [Hrushovski et al., Polynomial Invariants for Affine Programs](https://arxiv.org/abs/1802.01810) treats a much broader algebraic invariant problem. [Kiefer, Notes on Equivalence and Minimization of Weighted Automata](https://arxiv.org/abs/2009.01217) provides context for linear forward spaces. Span closure, linear elimination and the validity of extension through preserved relations are established techniques.
- [Domokos, Degree bound for separating invariants of abelian groups](https://arxiv.org/abs/1602.06597) concerns separating invariants and zero-sum structure. Here r and s concern one specified pair and two different proof requirements. The averaging, character and basis arguments are given in full to make the scope checkable.

**Next falsifiable question.** Can the engine decide from an unlabelled task whether to construct a fixed observable, a family of relations, or an action on possible witnesses? The choice was made manually here. Start with problems where zero-set closure, sign/order, modular information and ordinary direct proof compete. Require the system to expose a failed obligation and derive a legal next operation before any candidate list tailored to that problem is shown. Include a failure like the functional equation where substitution provides no new constraint. Charge the price of recognising when the old language suffices. Compare against plain counterexample-guided synthesis and a conventional portfolio. Keep this separate from the pending human pilot.
