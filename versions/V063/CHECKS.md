# Reproducible checks after the official comparison

This phase is exploratory. We know the contest methods. Do not claim blind discovery from it.

1. Check the six-point calculation on exact rational triangles and its converse with displaced points. Test the equality family with exact arithmetic and non-equality inputs too. Test the c extension for 1..32 and odd primes up to 5,000. Numerical checks are separate from proof.
2. Search even M up to 10,000 for the smallest modulus forcing k >= 4c+1 from odd d and k ≡ d²+4c modulo M. Compare direct testing with local prime-power coverage, including precomputation. Freeze the same goal for c=1..32. Record failures and timing. Explore a change to the permitted progression after this fixed comparison.
3. Check an independent collision argument inspired by the product comment on the official solution and the larger sieve. Include T²+1, T²+5, T²−2, T³−2, T⁴+T+1, and a reducible negative control T²−1. Count collision multiplicity with actual integer determinants and compare brute pair enumeration with grouping by answer. Check separately the large-factor frequencies for modest cutoffs, with no use of the numbers as a proof of density. The broader large-prime results have precedents. Identify the scope of our elementary derivation and its limitations.
