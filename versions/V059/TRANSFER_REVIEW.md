# V59 · Transfer review after the proof freeze

The selection was all of [IMO 2012 Day 1](https://www.imo-official.org/assets/documents/problems/2012/2012_eng.pdf), recorded in TRANSFER_PLAN.md. The manual proofs in [TRANSFER_ATTEMPTS.md](TRANSFER_ATTEMPTS.md) were hashed before opening the [official shortlist with solutions](https://www.imo-official.org/assets/documents/problems/2012/IMO2012SL.pdf). The relevant entries are G1, A3 and C6. The article numbers in the shortlist differ from the contest order. This is an internal comparison with public mathematics, with possible prior exposure. No official mark, independence claim or attribution to a weaker model.

## Problem 1 · G1

The official argument places F and G on a circle with diameter AJ using angle relationships. Reflection and equal tangent lengths then prove the midpoint. The frozen coordinate proof uses an implicit tangent equation, so vertical tangents are included. Substituting the two computed coordinates for A verifies the tangent equations. F and G are at half the signed height of A and their horizontal coordinates add to that of A. Hence the intercepts on the base are opposite. The finite check used 291 rational parameter pairs with pq below one including vertical cases. The proof itself is symbolic.

**Assessment.** I found no gap in the frozen proof. Both routes find an auxiliary relationship. This solution gives little evidence for the value of planning two replies. Ordinary analytic geometry was sufficient.

## Problem 2 · A3

The official solution uses cyclic ratios to encode the product constraint and an AM–GM split of each sum. The frozen version splits 1 directly into i−1 equal summands and retains a single copy of a_i. Multiplication cancels the consecutive powers and the equality values have the wrong product. These are close mathematical methods. The direct reduction also proves the sharp auxiliary inequality

    product (1+a_i)^i ≥ n^n product a_i

without the product constraint, with simultaneous equality exactly at a_i = 1/(i−1). Sharpness here concerns the auxiliary inequality, not the original constrained minimum.

**Assessment.** The argument is complete. Matching a necessary exponent guided a standard choice. It cannot establish that this framework improves solving over conventional AM–GM practice.

## Problem 3 · C6

The official upper strategy singles out one candidate, then uses digit questions on a power-of-two block in the branch where needed. It is shorter to describe than our rank strategy. Both use at most 2k+1 questions to discard a candidate in one block. The official lower argument controls the sum of exponentials of current trailing lie counts by choosing a low-potential reply. It gives a stronger constant for the same exponential rate than the frozen forbidden-continuation count. For a common parameter c the official sufficient scale for an impossible N is (2−c)c^(k+1), compared with (2−c)c^k in the frozen counting argument.

**Internal audit of the upper strategy.** At the start of the second phase, the first ranked candidate has a trailing count of k unless elimination is already complete. If two do, they can be split immediately. Otherwise the answer preserving the first one must increment every candidate on the opposite side. For the designated odd prefix, assign that side one more than half rounded down. Use alternating ranks up to the even prefix just before it, then reverse the alternation from that odd rank onward. Every prefix stays balanced to within one. This maintains the previously guaranteed baseline counts while moving an excess of one up a level. A final split removes a candidate. Discarding older run lengths at the start of a block may lose information but cannot certify a false elimination. The finite verifier explores every reply branch, memoising states by the sorted counts and round number. For k from 1 to 10 it finds worst length 2k+1 each time. For k=10 there are 12,278 terminal reply strings and 98 different states. This check supplements the induction and makes no claim that the strategy is optimal.

**Internal audit of the lower strategy.** With the question tree fixed, the prefix plus a designated candidate uniquely determines the suffix in which every answer is false for that candidate. Padding a stopped branch keeps the recurrence well defined. The proof constructs histories compatible with every possible secret simultaneously. A single good infinite path exists by finite branching. In the stopping case choosing a secret omitted by the final list is consistent with committing to it initially, since its complete answer path has already been specified. The ratio 1.99/1.995 is below one, making the integer rounding harmless for sufficiently large k.

**Assessment.** I found no gap in either part. This is the clearest link to the research. Equal partitions alone leave a single threatened candidate. The constructive step is to choose where a surplus goes in anticipation of the reply forced by the adversary's constraints. The selection engine in the main experiment has no representation of lying or of infinite play. The manual solution therefore supplies a possible future extension, not a software result.

## Overall

Three proofs survived this internal check. No personal or model performance score follows. All three should remain available in later checkpoints, including the less successful direct transfer of the research framework to the first two. The next mixed transfer would normally be around V62–64, subject to the strategy guide and the user's priorities.
