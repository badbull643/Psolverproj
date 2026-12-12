# Computational plan after reading the published solutions

These are diagnostics after manual proof discovery. The extensions were fixed in EXTENSIONS.md before reading solutions. The following two implementation designs are new. They cannot assess unguided discovery.

## Divisor tests

Use the precommitted composite and coefficient grid. Generate sorted divisors once by a sieve, charging every append including primes. For fixed n and coefficients count attempted congruences to first failure, going up and down the same list. Compare to a direct test for a prime power by stripping the least prime from n once, where the coefficient condition permits that classification. Use a separate trial-factorisation check of the promise-restricted classification. On inputs outside the promise retain the direct congruence results. Distinguish cold costs, repeated costs and validation. No extrapolation from counts of unlike operations.

## Finite proof of a bounded inverse for P3

Give the program the set J and the identity that must be certified. For every subset of {1,…,10} of size at least two, form F=(sum of (z^j−1))/(z−1). Seek an exact integer polynomial H and D>0 with ||D−FH||₁<D, where the norm sums absolute coefficients. This sufficient condition was supplied after finding the analytic proof. Keep every candidate through the first success or 256 terms. Coefficients can grow.

Use standard coefficient cancellation at the low end. After m terms H/D is the prefix of 1/F and D=k^m. Compare unfiltered search against a gcd test which can exhibit an obstructing periodic mode. On the latter branch split the indices and construct the certificate for the divided offsets. Also compare the much simpler analytic decision by gcd alone, which needs no polynomial output. Report direct failures separately from successful constructions on different inputs. Verify emitted polynomials from scratch by full convolution. Keep failed attempts, bit sizes, timings and an independent gcd check by enumerated divisors. No optimality claim about certificate size or choice of basis.
