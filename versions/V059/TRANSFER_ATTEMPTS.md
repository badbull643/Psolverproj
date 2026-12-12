# V59 manual transfer · first proof attempts

Selected before opening the paper. [Official 2012 English paper, Day 1](https://www.imo-official.org/assets/documents/problems/2012/2012_eng.pdf). This note records my mathematical arguments before consulting solutions, with short descriptions of the tasks. The public problems may be familiar from training. I recognised the game and the excircle configuration as familiar, and initially misremembered the topic of the second problem. No blind claim. No credit to the software for these manual proofs. A search for the official questions also displayed the shortlist title and snippets of other problem statements. I did not open the solution booklet before freezing this note.

## 1 · Geometry

Use the problem's letters. Centre the coordinates at M and scale and orient so the excircle centre J is (0,1) and the base line is y = 0. Put B = (−p,0) and C = (q,0) with p,q positive. The goal is that S,T have opposite abscissas.

For the exterior point (t,0) the other tangent meets the circle at
(2t/(1+t²), 2t²/(1+t²)). The point lies on the circle, and its radius is perpendicular to the segment to (t,0), as a substitution verifies. Its line from M is y = tx. The tangent line itself has equation (1−t²)y = 2t(x−t). This also covers t = ±1 without division by zero.

At t = −p and t = q intersect the two tangents to obtain

    A = ((p−q)/(pq−1), 2pq/(pq−1)).

Since a nondegenerate finite A exists, the two distinct tangents cannot be parallel, so pq ≠ 1. Intersect y = qx with BJ given by y = 1 + x/p. Intersect y = −px with CJ given by y = 1 − x/q. The results are

    F = (p/(pq−1), pq/(pq−1)),
    G = (−q/(pq−1), pq/(pq−1)).

Thus A = F + G as position vectors. In particular F and G are at half the height of A. On the base we have S = 2F − A = F − G and T = 2G − A = G − F. The midpoint is the origin M.

**Role of structure.** The choice of variables made the desired midpoint a cancellation identity. Standard tangent coordinates supplied it. I did not find it useful to treat this as a decision between two possible replies. A slope-only approach to tangents would require a separate vertical case. The implicit line avoids it.

## 2 · Inequality

The product of the a_i for i = 2 through n is 1. The desired lower bound suggests making successive powers cancel. For each i use the i numbers consisting of a_i and i−1 copies of 1/(i−1). Arithmetic–geometric mean gives

    (1+a_i)^i ≥ a_i i^i / (i−1)^(i−1).

The product telescopes to n^n. Equality would force a_i = 1/(i−1) simultaneously. Those values have product 1/(n−1)! < 1 when n ≥ 3. This proves strictness.

**Role of structure.** A common split into equal halves on every factor leaves incompatible exponents of the independent variables. Requiring the exponent of each a_i to be exactly one selects the single copy in the arithmetic mean. This is conventional AM–GM with a cancellation target.

## 3 · A bounded run of lies

The secret is between 1 and the announced N. A legal secret never requires k+1 consecutive false answers. For each candidate track the number of consecutive answers that would be false for it at the end of the transcript. An answer resets one side of a queried partition to zero and increments every candidate on the other side. Reaching k+1 eliminates that candidate.

### Sufficient list size

It suffices to eliminate one from an arbitrary block of 2^k+1 currently possible candidates. Repeat while there are more than 2^k. We may disregard previously accumulated trailing counts at the start of a block. A locally established elimination still certifies impossibility in the whole history.

Sort the block by decreasing trailing count. During k rounds, put alternating ranks on opposite sides. For each i the number with count at least i is a prefix length. Either reply increments at least half rounded down of every prefix. By induction after k rounds there are at least 2^(k−i) candidates at level i or higher, for 1 ≤ i ≤ k, unless an elimination has already occurred. Any division balancing every prefix within one maintains these bounds thereafter.

There is now a candidate at level k at rank one. If two reach that level, split them and one must be eliminated. Otherwise any reply avoiding elimination keeps rank one truthful and increments the opposite side. We can exploit the forced answer to transmit the extra candidate up one level each round.

For i = 1,...,k assume there are at least M = 2^(k−i+1)+1 candidates at level i−1 or higher, starting with the entire block. Split the first M−1 ranks alternately. M is odd and at least three. Put rank M on the side opposite rank one. Continue balancing all longer prefixes to within one. This does not disturb the persistent lower bounds. A reply avoiding elimination now increments (M+1)/2 = 2^(k−i)+1 of the first M ranks, establishing the next stronger bound. At i=k two candidates reach level k. One more split forces the elimination. Thus at most 2k+1 queries suffice per block. Stopping with at most 2^k possible secrets wins for every allowed list size n ≥ 2^k.

**The failed simple idea.** Repeated even splitting alone only guarantees one candidate with k consecutive false replies. Deliberately putting the extra rank on the side that must be incremented is the missing step.

### Insufficient list size for large k

Let n = ceiling(1.99^k), N = n + 1. Fix any deterministic question strategy. Extend it past any stopping node by asking dummy questions. Call an answer string good if all N candidates are still possible. Let A_t count the good strings of length t. For t ≤ k this is 2^t. For t ≥ k+1,

    A_t ≥ 2A_(t−1) − N A_(t−k−1).

Indeed a newly spoiled continuation of a good string has a last block of k+1 lies for some particular candidate. From a specified good prefix of length t−k−1 and a fixed candidate there is exactly one continuation lying at every step of that block, even though the next question depends on earlier replies. The count removed is an upper bound by union over candidates.

Choose c = 1.995. For every sufficiently large k, N ≤ (2−c)c^k, since 1.99/c < 1. Inductively A_t ≥ c A_(t−1), using A_(t−1) ≥ c^k A_(t−k−1). Hence there are arbitrarily long good strings. The finitely branching prefix tree then has an infinite good path, by always picking a child with arbitrarily deep descendants.

If the questioner stops on this path, at least one of the N candidates is left out of the proposed list. Choose that candidate as the secret from the start and follow this path to the stopping point. This is legitimate since the path and list can be computed against the fixed strategy and every candidate is consistent with the path. If the strategy never stops it cannot guarantee a win. This establishes the requested impossibility. A guarantee against every reply and every choice of any random bits would also include deterministic choices.

**Role of structure.** Counts by trailing run length are the recursive obligations. One answer eventually becomes forced in the upper bound. For the lower bound the fixed-prefix argument counts forbidden continuations without assuming independence. The same recurrence works whenever each good prefix admits at most R forbidden continuations of length k+1 that can first invalidate a path at its newest step. This is an adversarial game, unlike the noiseless finite simulations.
