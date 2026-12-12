# V66 · What can a paid transcript buy?

Internal arguments in an exact oracle model. The background methods are standard linear algebra. See [prior work](LITERATURE.md). No priority claim.

## 1 · Paid information and a certificate of failure

Let V be an n-dimensional vector space over a field F. An unknown, fixed endomorphism A answers a call x with the whole vector Ax. Any vector can be queried. A trusted transcript lists such pairs, promised consistent. Let S be the span of its **inputs**. The recorded answers specify a unique linear map L on S. Their span need not lie in S. We charge separately for calls and arithmetic. Transpose calls, promises of sparsity, special identities, simulator code and probabilistic error are excluded.

A task is certified by the record if every linear completion of L gives the same answer. To compute Ly, reduce y by the recorded inputs, carrying the same operations on the outputs. A zero residual certifies the result. A nonzero residual yields a linear functional φ zero on S with φ(y)=1 by a basis extension. Thus A and A+uφ agree with the whole record but differ on y for any nonzero u. Equivalently, extend L arbitrarily off S, assigning two distinct images to y. This pair blocks inference without a new observation. Computing the reduction has a cost even when no new call is needed.

**A small example.** Two earlier jobs paid for A(e₁)=e₂ and A(e₂)=e₁+e₂ over the binary field. The combined input e₁+e₂ was never queried. Its image is e₁, and the map cycles with period three on the plane. These two records determine every future power there. A literal cache cannot return the missing one-step value. The linear-combination rule can. On a new direction e₃, two completions can instead send e₃ to zero or to itself. No amount of computation on those two records can distinguish them.

## 2 · Exact marginal calls for whole-vector answers

For a finite batch of requests (vᵢ,hᵢ), with nonnegative integer horizons, define

    Kᵢ = span{ Aʲ vᵢ | 0 ≤ j < hᵢ },    K = sum of the Kᵢ.
    d(S) = dim(S + K) − dim S.

**Theorem.** Every deterministic algorithm correct for every completion needs at least d(S) additional calls on the actual map. A single online algorithm attains that count on every map and every prefix of the batch. It need not know K in advance. The output requested is only the final vector of each job.

**Lower bound.** After any valid run let T span all old and new query inputs. Suppose a requested trajectory first leaves T at y = Aʲv for j < h. All earlier steps are fixed by the transcript. Extend the recorded action in one completion by sending y to zero and in another by sending y to itself. Because y lies outside T, both assignments are possible and y is nonzero. The final vectors differ, zero and y. Every adaptive query and reply was identical on the two maps. This contradicts correctness. Thus every Kᵢ lies in T, and each new call added at most one dimension.

**Upper bound.** Follow each orbit in order. Whenever the current input is outside the recorded span, query it and append the answer. Otherwise combine earlier pairs. The final span is S+K, each paid call increases rank by one, and processing any prefix makes the same argument apply. The zero vector and horizon zero require no special queries. The same argument permits skipping the rest of an orbit at its first linear dependence.

**Consequences.**

- Savings over a cold start equal dim(S ∩ K). Observing an output does not automatically teach the action *on* that output.
- If T is already a subspace on which the action is known and invariant, every future power on T is known. The output of one discovery is now a legal operation with a checkable domain.
- For a stream of additional jobs, the next job costs the rank it adds modulo all preceding jobs and S. The marginal number of calls cannot increase as the available span grows. This is the usual diminishing-returns property of linear rank. The total rank bill for a fixed batch is independent of order, though computational costs need not be.
- Valuing individual historical observations can miss joint utility. For target e₁+e₂, neither individual basis pair alone saves a call, but together they do. Ranking each observation by isolated gain can discard both.

**Broader formulation.** For several named unknown linear maps, if the requested outputs include every visited prefix of each word, the same proof counts new input rank separately for each map. At the first escape one varies that map on the missing direction and the very next prefix differs. For final vectors only, a known zero map at the end can erase every earlier difference. The single-map theorem exploits the freedom to assign y a persistent future under the same operation.

## 3 · Reusable operations and the cost of proof

Let d be the first dependence index for a nonzero seed v. Then Aᵈv is a linear combination of earlier iterates. Equivalently a monic polynomial p of least degree d satisfies p(A)v=0. Write U for the span of the first d iterates. Since the last image reduces to U, this space is invariant. For any polynomial f and x in U,

    p(A)x = 0,       f(A)x = (f mod p)(A)x.

Indeed x is a polynomial in A applied to v, so the operators commute. The proof gives a domain wider than just one seed. To compile J=Aᴴ on U, reduce Xᴴ modulo p, use it for the first answer, then repeatedly multiply the remainder by X and reduce for the next basis images. Extend to an arbitrary x by solving for its coefficients. For a seed with a known component and residual, apply J to the known component and learn only from the residual. The residual and original seed generate the same additional invariant space modulo the old invariant subspace. This is why extending the compiler preserves query optimality for H at least n. Building J for the whole orbit may buy unnecessary directions for shorter horizons.

**What counts as reuse?** A formula valid for one seed of a new map B holds on that seed's cyclic subspace precisely when its minimal annihilator divides the formula. This follows by dividing with remainder and using minimality. The old coefficient vector alone gives no promise about B. A valid relation of degree m can be checked by following the new orbit up to first dependence or m. In the V66 streams, this takes max(0,min(d,m)−8) new calls after the eight prior steps, since every input before first dependence is independent. If it passes, m ≥ d. Exactly max(0,d−8) new calls were needed, the whole vector prediction budget at H ≥ n.

There is a stronger information statement which holds regardless of the validation algorithm. **If a candidate formula is only a guess, a correct system cannot count it as independent information about a fresh unknown operator.** The lower bound in section 2 applies to the entire computation including validation. This does not prevent a guess from saving arithmetic. A trusted structural promise tying two maps together would change the space of completions.

For a costed stream, let D be incremental preparation, bᵢ the cost of the competing method on job i and aᵢ the cost of applying, checking and extending the new method. Both methods may retain their work. Compilation pays by prefix m exactly when the sum of bᵢ−aᵢ over that prefix exceeds D. A historical cost common to both cancels. A competitor's own preprocessing belongs on its side of the comparison. This is accounting, not a new amortisation theorem.

## 4 · When one output can be cheaper

Ask for just w(Aʰv) for a fixed nonzero linear functional w. The final vector need not be determined. For one request write d(S) as above. For a transcript with first escape y=Aʲv, j<h, put b=h−j.

**Bound.** The number of new calls needed to certify a scalar answer on a particular instance lies between max(0,d(S)−1) and d(S). The upper bound uses the vector procedure. The lower bound also holds for each run of any universally correct deterministic algorithm. It extends to a batch with a nonzero functional for every job. These are information bounds, with no guarantee that recognising an exceptional transcript is cheap.

**Proof.** If w(y) is nonzero, the zero and fixed-point completions already disagree. Otherwise, if T has codimension at least two, there exists z outside T+span(y) with w(z) nonzero. For if w vanished on every vector outside that proper subspace, translations by vectors inside it would show w vanished everywhere. Assign y ↦ z and z ↦ z in one completion, and y ↦ 0 in another. Independence modulo T permits these assignments. The scalar differs. Thus either all required inputs lie in T or T already has dimension at least n−1. Both imply the lower bound. When S+K is proper the vector count is still necessary.

**Larger fields.** In fact the full vector count is necessary if the field has more elements than the maximum horizon. For an escape choose φ as in section 1 for T and choose u with φ(u) and w(u) nonzero. Two proper hyperplanes cannot cover a vector space. For any reference completion B, all B+λuφ remain consistent. On y, the scalar after b further steps is a polynomial in λ with leading coefficient w(u)φ(u)^(b−1)φ(y), nonzero. Its degree b is below the field size so it cannot be constant on the field. The earlier orbit to y is unchanged. This also works whenever the field has more than b elements at the actual escape.

**Sharp finite-field exception.** Over the binary field, take A(e₁)=e₂ as known, v=e₁+e₂, w(x)=x₁+x₂ and h=3. The four possible second columns give final vectors in {0,e₁+e₂}, with both attained. The scalar is always zero. No further call is needed for this answer. One more call is necessary for the vector. A universal algorithm can recognise this record by enumerating the completions and fall back to full prediction otherwise.

For any finite field of size q and characteristic p, keep the same known pair, take v=e₂ and read its first coordinate after h=p(q²−1) steps. The second column is (b,c). If b=0 every image has zero first coordinate. If b is nonzero the map is invertible. Its two eigenvalues lie in the field of size q², so raising to q²−1 makes them both one. The remaining unipotent part has square-zero nilpotent part in dimension two. Raising to p kills that part. Hence the result is e₂. Again the first coordinate is always zero, whereas the zero second column and an invertible completion give different vectors.

## 5 · Checks and limits

[theory_test.py](theory_test.py) enumerated 512 binary maps, 16 initial subspaces and 1,017 distinct restrictions summed over subspaces. For each restriction it grouped all completions and tested seven nonzero seeds at six horizons. The 42,714 vector tests matched the criterion. Of 298,998 scalar tests, 1,176 fixed the requested bit despite an ambiguous vector, all at codimension one, 336 for horizon three and 840 for horizon six. Grouped restrictions are counted once each, not weighted by number of completions. There were 208 additional direct checks of the finite-field family for five prime fields. Finite tests audit the statements, not their proofs.

The known-data guarantee is essential. If an old record can contain errors or refers to a different operator, a checksum does not prove its mathematical validity. The oracle prices, storage and verifier counts in [the report](V66_RESEARCH_REPORT.md) are implementation measures separate from these information results.
