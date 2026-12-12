# V69 · Three things a failed distinction can tell us

Internal proofs in finite, specified models · 12 December 2026 · No claim of priority

[Report](V69_RESEARCH_REPORT.md) · [Experiment plan](PROTOCOL.md) · [Additional gate experiment](LIFT.md) · [Related methods](SOURCES.md)

## 1 · Which distinctions are forced?

An observation on a finite set Ω is a column of bits. Apply any of the supplied functions to a point before reading the bit. Repeat to make a word. Add word columns modulo two, also called XOR. A representation is any tuple of such parities. Two points count as the same if their tuples agree. Constant complements never affect equality. Pass to the vector space of columns modulo constants, and take a basis of the word span. Let Xᵢ be the d-bit row of basis readings at i, and vᵢⱼ=Xᵢ+Xⱼ. All additions below are over the two-element field.

Every legal representation equates i and j precisely when vᵢⱼ lies in a subspace K. Indeed the output is a linear map on rows up to a constant, and K is its kernel. Conversely every subspace is the kernel of some linear map. Different subspaces can give the same partition on a restricted set of points. Counts of objectives must deduplicate these.

From a transcript build P, the span of differences of pairs marked same. Reduce every pair difference modulo P and put the residuals of pairs marked different into a set N.

**Criterion.** The transcript is inconsistent with the grammar precisely if 0 belongs to N. Otherwise a zero residual forces same and a residual in N forces different. Every remaining residual q is genuinely undecided.

**Proof.** Any compatible kernel contains P, and cannot contain a forbidden difference. K=P is compatible whenever 0 is absent from N. For an undecided q, one can also extend P by a representative of q, adding just one nonzero coset because the field is binary. This crosses no prohibition and changes the answer to that question. Thus a question is justified by two actual interpretations. No selection probability is required.

**Exact certificate size.** For a specified realizable target, let P* be the span of all actual same-pair differences. Let N* be the set of distinct nonzero residuals of all observed-domain differences modulo P*. The fewest labelled pairs sufficient to single out this partition in the grammar is

    dim P* + |N*|.

Sufficiency follows by teaching a basis of actual equalities and one actual inequality per nonzero residual. For necessity, if the taught equalities fail to span P*, their smaller span remains compatible with every true inequality and loses a true equality. If an inequality direction is missing, enlarge P* by that direction. This gives another compatible answer. The corresponding number of extra examples after truthful evidence is the missing positive rank plus the count of residuals of N* not yet represented by a supplied negative. This uses the target for accounting. It does not tell an uninformed learner which queries to make.

With no grammar promise, for a partition into k classes of n points, the analogous minimum is n−k plus k(k−1)/2. Each true class must be connected by observed equalities or it can be split. Every two classes need an explicit negative or they can be merged. For additional examples contract the observed equalities first and subtract the already represented pairs of true classes. A silent promise violation cannot be ruled out for free.

## 2 · When learning from failure picks the wrong question

Call a bucket the pending pairs with the same nonzero residual q. If q is answered different, only this bucket is forced. If q is answered same, other residuals now coincide in pairs z,z+q. In particular a pending z becomes a forced different answer if z+q belongs to N. Thus the exact number of newly settled pairs on the same branch is

    c(q) + Σ_{v∈N} c(q+v),

where c counts pending pairs. V69 maximizes this quantity, then bucket size, then takes the first pair. The expression ignores the likelihood of the two replies. Different pending questions can merge without becoming settled.

**An exponential loss for this rule.** Use all d-bit vectors, d≥2. Let the true output be the lowest bit. List zero and one first, then 1+2^i and 2^i for i=1,…,d−1 in that order. Append remaining odd vectors and finally remaining even vectors. The two given comparisons are zero against one and three. Both are different. This is an ordering of the same domain for both methods. XOR is the vector sum.

Until the first same reply, all buckets have equal size. If all observed negatives are odd, every fresh odd q gets the full possible score. Indeed its sum with each past odd direction is even and still pending. Each early even 2^i, by the time it appears ahead of the next fresh odd vector, is already the sum of the two negatives 1 and 1+2^i. Its score is strictly smaller because two terms point at known negatives. Later evens cannot beat fresh odds and lose ties. Induction gives 2^(d−1) different replies before the rule asks a single same question. After that it needs exactly d−1 independent even directions. In contrast, the first unresolved rule asks the same interleaved prefix, processing each even vector as it appears. Before 2^i is known, 1+2^i is a new unresolved direction. Once all even basis vectors are known, the existing negative at 1 suffices.

    Failure score uses 2^(d−1)+d−1 answers.
    First unresolved uses 2d−1 answers.

The same-branch benefit is calculated correctly but at the wrong time. A rule that looks only at this possible benefit can prefer questions for which the beneficial reply never occurs. This is a worst-case statement about the specified ordering and rule. It puts no such bound on all uses of failure witnesses.

## 3 · Which new expression repairs a failure?

Now fix a fully specified target partition. Use the current list of observations as row coordinates, even if dependent. Let P be the span of all required equalities. If a required separation has its difference in P, then every legal tuple consistent with the equalities misses it. Express this difference as a sum of required same-pair differences. XOR the two endpoints of the lost separation and all the endpoints in that expression, cancelling repeated points. The resulting even set w has two properties.

- Every present observation has even sum over w.
- Exactly two target classes occur an odd number of times in w.

Hence **every successful extension must add an observation with odd sum on w**. The condition is necessary for that failure and may leave others. Conversely if no required separation is lost, reducing the rows modulo P is a constructive solution. The checker can verify w independently of the sequence of row operations.

### Choosing a word

For a move A, let Aᵀw denote the parity set obtained by moving each point in w along A, cancelling repeats. For any column c,

    w · (c after A) = (Aᵀw) · c.

This identity holds for a many-to-one map. A literal set image would lose the multiplicity information. Push w forward through the two moves, shortest words first. At any node test the original bit against the current parity set. Retain a basis of reached sets. Discarding a linear combination is safe. For any continuation that gives odd parity on the discarded vector, at least one older basis vector gives odd parity under that continuation, at no greater total depth. Exhaustion with no odd hit proves impossibility for the whole additive grammar. This is the familiar forward/backward calculation for linear representations of word actions.

**Depth result.** If the least possible maximum word length is h, each new failed w must be detected by some member of a solution of depth h. Otherwise its entire tuple would fail. Choosing a shortest word at each failure therefore never exceeds h. Each choice increases rank modulo constants, because w annihilates previous columns and constants. After at most d total independent columns the process must finish. On success the maximum length used cannot be below h by definition. This gives optimal maximum depth, with no guarantee about number of moves tried, number of columns, or elapsed time. Forward breadth-first basis construction can attain the same depth.

### Why a pair is sometimes insufficient

In case 69240_2 the observed rows after three words are 001,100,101,011,000 at states 0 through 4. No two rows are identical. States 1 and 2 must be together, while 0 and 4 must be apart. Both pair differences are 001. Cancelling one forces cancellation of the other. The four-state witness {0,1,2,4} makes the obligation visible. Reading after move 0 twice gives 01000 on the five states and has odd parity on the witness. The old third column XOR this new column now keeps 1 with 2 and separates 0 from 4.

There is no fixed size bound on such witnesses across state spaces. For even n≥4 use states 0,…,n−1, a single move i↦max(0,i−1) and a probe true at 1 and 2. Up to depth n−3 the columns are successive adjacent pairs on 1,…,n−1. They span all even columns on these n−1 states. An annihilating vector is constant there. To have even support it must also take that same value at 0. The only nonzero even witness therefore uses all n states. Require the pairs (1,2),(3,4),…,(n−3,n−2) to stay together and leave 0 and n−1 as separate singleton classes. The all-state set obstructs exactly this type of request. At depth n−2 the new singleton column on n−1 completes the span modulo constants. These claims use parity-based output. Arbitrary nonlinear recoding could solve a different problem.

## 4 · Which kind of operation is necessary?

This is the later diagnostic. On the full binary cube of dimension d, write δ for a nonzero displacement. Only pairs x,x+δ may be merged. Let M be the set of endpoints of merged pairs, assumed nonempty and invariant under adding δ. Allow the previous linear grammar plus a single non-nested layer of two-input Boolean gates on arbitrary linear forms, followed by any linear combinations and tuple formation. Each added gate produces one bit. Charge gates, not additions or output width, in the next result.

**Theorem.** Such a partition is representable exactly when M is an affine subspace. If M=a+U has dimension r, the minimum number of added gates is d−r. When M is empty, identity coordinates suffice and the formula is not needed.

**Lower bound and obstruction.** Every binary truth table has form c+su+tv+huv. The constant, u and v parts already belong to the old language modulo constants. A failed even parity witness annihilates them. Consequently a gate that breaks it must have h=1, equivalently an odd number of ones in its four-entry truth table. Even among those gates the arguments must have an odd joint count on the witness. This predicts an interaction before choosing the exact gate.

For an output bit f consider f(x+δ)+f(x). Linear bits have constant difference. Each additional gate contributes an affine function of x to this difference, since every quadratic term cancels at degree two. M is the simultaneous zero set of all output differences. The linear parts of these affine equations are spanned by at most one vector per added gate. A nonempty such zero set is affine and has codimension at most the number of gates. In particular, merging three of four parallel pairs on a square of cosets forces the fourth. The negative control requests precisely this impossible exception.

**Upper bound.** Retain linear outputs separating every pair outside displacement δ by projecting modulo its span. Choose a linear h with h(δ)=1 and a basis tᵢ of forms annihilating U. Each of the d−r gates

    h(x) · (tᵢ(x) + tᵢ(a))

is allowed, since complementing one argument is included in the truth-table menu. Its δ-difference is tᵢ(x)+tᵢ(a). Together the zero sets intersect in exactly M. This proves the count.

**Why the preservation rule attains the bound on this family.** With all initial coordinates present, the lost separation in a failure witness must also have displacement δ. All required equalities have that displacement and their sums are zero or δ. If every added gate has individually respected all required equalities, then every lost δ-pair has zero difference on all previously added gates. Any next gate that also respects the equalities and breaks the witness must separate that very pair. Its affine δ-difference therefore adds an independent equation vanishing on M. The upper-bound construction ensures that some legal such gate exists until the intersection is exactly M. Dimension drops once per accepted gate. Gate order does not matter for this count.

This is a minimality result within one explicitly enlarged grammar. It does not show that this gate layer is always the right response, or that every successful composition in other tasks must preserve intermediate answers. A search that insists on individual preservation can miss cancellations. Its exhaustion alone cannot certify impossibility.

## 5 · Why a silent exception can survive every internal proof check

On the full cube in dimension d≥2, the all-singleton target belongs to the linear language. Joining only two states while keeping all others distinct does not. One required equality would force the same equality at every translate. Consider the promise that the truth is either the singleton relation or a single exceptional merged pair of unknown location.

Along the all-different transcript, any unasked pair may still be that exception. Every deterministic procedure that must always certify the singleton answer needs all n(n−1)/2 comparisons on that target. This remains true after it has a complete proof **conditional on linearity**. If the sole exception is uniform among pairs, a procedure following the all-different path for q distinct comparisons detects it with probability exactly q divided by n(n−1)/2. Averaging over internal random choices gives the same bound for randomized checks with at most q comparisons. This is detection by finding a discrepant label, without false alarms.

In contrast, if at least a fraction ε of pairs disagree with a proposed result and fresh pairs are drawn independently and uniformly after the proposal is fixed, m checks miss every error with probability at most (1−ε)^m. Neither a density promise nor a stronger teacher interface was used in the primary trial. The usefulness of a cheap safeguard depends on which errors the task permits.
