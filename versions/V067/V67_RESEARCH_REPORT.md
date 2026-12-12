# Shape of a Problem · V67
## When a failed argument tells us what to separate

12 December 2026 · Strand C, with a return to theory · Internal review

**The main result is a boundary for reuse.** One sequence problem led to a proof for every finite set of positive jumps of size at least two. A common factor among the jumps identifies exactly which terms cannot be compared using the jumps alone. It also tells us how to split the problem so the same argument works again.

[Mathematical proof](V67_THEOREMS.md) · [Interactive examples](V67_Jump_Explorer.html) · [First attempts](ATTEMPTS.md) · [Reproduction](README.md) · [Next checkpoint](CONTINUE_FROM_V67.md)

## 1 · What was tested

V66 supplied a common linear representation. V67 removed that starting assumption. Before retrieving the paper we selected all of [IMO 2023 Day 1](https://www.imo-official.org/assets/documents/problems/2023/2023_eng.pdf). All three first arguments and the proposed extensions were fixed before opening the [published shortlist solutions](https://www.imo-official.org/assets/documents/problems/2023/IMO2023SL.pdf). The execution was a manual mathematical exercise by a language model with symbolic algebra available. Public contest familiarity and pretraining exposure are possible. No blind performance, official marks, autonomous invention or causal improvement can be inferred. Local hashes provide integrity without independent registration.

| Task | Constructed step | Actual limit of the evidence | Internal assessment |
|---|---|---|---|
| P1 · Divisors | Reverse the sorted list using complementary factors, then test the first new prime | A short passing prefix defeats an early inference only | Complete argument. The core move matches published N1 |
| P2 · Geometry | Construct the required intersection before computing tangency, eliminate a point using the common chord | No certified barrier to standard geometry | Complete argument after correcting a transcription before freezing. Published G4 offers a shorter synthetic route |
| P3 · Infinite sequences | Take logs, rewrite jump differences as a weighted sum of adjacent differences, then reuse a bound | A single product loses order. A true periodic obstruction appears for general jump sets | Complete argument. The wider jump theorem was proved after the freeze |

These conclusions are internal proof assessments. A completed proof can be useful even where the framework added little. V67 provides no evidence that it improved all three solutions.

## 2 · The sequence result in practical terms

At each index n take the product of the terms a fixed set of jumps ahead. Require that product to equal P of the current term, with the same monic polynomial of the appropriate degree and nonnegative integer coefficients. All terms must be positive integers. The original problem uses jumps 1 through k.

- **Jumps 2 and 3.** The next term never occurs directly in the equation at n. Still, the entire sequence must be an arithmetic progression.
- **Jumps 2 and 4.** The list 1,4,3,6,5,8,… works with P(X)=(X+2)(X+4). It alternates between two progressions. The jumps cannot compare odd and even starting values.
- **Arbitrary jumps.** Let g be their greatest common divisor. Exactly g intertwined arithmetic progressions are possible, with freely chosen positive starting values and a common nonnegative integer increase per strand. The coefficient just below the leading term fixes that increase when P is given. The complete polynomial must also have the factorisation in [Theorem A](V67_THEOREMS.md).

The obstruction is precise. Considering only jump differences, adding a g-periodic signal leaves the observations unchanged. The least positive displacement whose difference can always be recovered is g. This is a statement about those observations. The full nonlinear equation also requires the progressions to share their increase.

### How this bears on elementary invention

The missing fact was control over adjacent terms. The available equation describes a product, so logarithms turn it into a sum. Subtracting the current value once per jump gives a sum of differences. Splitting each jump into unit steps and grouping repeats forces a particular set of weights. For jumps 2 and 3 the weights are 2,2,1. Two jumps cross each of the first two gaps and one crosses the third.

That construction specifies the polynomial F=2+2z+z². The program found H=4−4z+2z² and D=8. Multiplication gives

    F H = 8 + 2z⁴.

In the estimate, this means that after combining three shifted equations, the unknown remainder has just a quarter of the original weight. Repeating the bound controls the unknown for every input of at most polynomial growth with bounded right side. The proof uses this result three times, first for a coarse logarithmic bound, then for bounded integer differences and finally for exact constant differences. The later uses need no new coefficient search.

A second proof after the first trials constructs such a certificate using only finite sums, shifts, products and cancellation. It gives degree at most m(2m−3)+1, with m the largest jump after division by the common factor. The obstruction rules out every certificate of this type across the unsplit phases. This yields a witness, a precise operation to apply next, and an upper bound on the cost of representing its proof. There is no claim of a minimum degree.

The signed-coefficient extension in the proof note covers positive integer sequences with a monic polynomial. An unbounded solution still has the same form. A bounded solution can cycle. This addresses only part of the variation mentioned in the official A6 commentary. Zero and negative sequence values and the full classification of bounded cycles remain outside the result.

## 3 · Computational comparisons

### Divisors

For the weighted divisor condition, use coefficients a,b on the two following divisors. With least prime p, the uniform prime-power conclusion holds exactly when p does not divide a. If p divides a then n=pq passes for every prime q>p. This creates a sharp second use of the original proof, including a=2,b=−3 on odd inputs.

The predeclared grid contained 4,330 composites through 5,000 and 49 coefficient pairs each. The program recorded 212,170 outcomes. Within the 135,226 cases covered by the theorem, all 1,526 passes were prime powers. Outside the promise 23,620 passing cases had several prime factors.

| Counted congruences | Forward | Reverse |
|---|---:|---:|
| Eligible grid, literal scan | 299,562 | 181,132 |
| Eligible grid, skip the divisor 1 | **164,336** | 179,606 |
| Original problem only, skip 1 | **5,106** | 5,896 |
| Odd inputs, a=2 and b=−3, skip 1 | **2,036** | 2,104 |

The initial reversal advantage disappeared after removing a redundant test. This stronger comparison was added during audit. Forward won 20,484 eligible cases, reverse won 4,426 and 110,316 tied. A tentative audit assertion that forward would always tie or win after that change failed. For n=30 with a=b=1, starting from 2 takes two checks and reversing takes one. The proof only bounds the possible advantage of the forward scan by one check on a mixed input under the promise.

Building all lists cost 43,376 divisor appends. With p already known from each list, stripping that prime once per composite took 11,678 modulus tests and 7,390 divisions. For repeated queries the theorem-based classifier also needs the coefficient promise test, one modulus per pair unless cached, and answer lookup. Outside the promise the direct tests still apply. Trial factorisation used 74,442 modulus tests as a separate check. These operations have different costs. The raw scan timings in times.json include Python call overhead inside the timed region and exclude surrounding table construction. No runtime was inferred for the corrected scan from its counts.

### Sequence certificates

All 1,013 subsets of jumps 1 through 10 of size at least two were used. The experiment supplied the target inequality ||D−FH||₁<D, the transformation and the search procedure. Low-degree coefficient cancellation tried successive prefixes of the reciprocal up to 256 terms. Each successful object received a full convolution check. The second row below changes the requested displacement on the 31 obstructed inputs, as justified by the proof.

| Procedure | Checked certificates | Failed prefixes | Largest D in bits | Verification products |
|---|---:|---:|---:|---:|
| Search directly for a one-step bound | 982 | 10,620 | 595 | 33,347 |
| Split first and use the same search | 1,013 | 2,737 | 38 | 33,712 |
| Later finite construction after splitting | 1,013 | Not a prefix search | 23 | 151,581 |

For the 982 gcd-one inputs both searches were identical. For the other 31 the raw search spent all 7,936 attempts on impossible targets. The theorem proves impossibility independently of that cap. On the reduced jumps the same cases needed 84 attempts in total. Largest successful prefix was 37 terms at jumps 9 and 10. The later construction traded smaller denominators for considerably more verification work.

Single-run timings on the recorded host put the direct search and verification at 15.99 and 6.78 ms. The split search took 4.41 ms plus 6.63 ms for verification, excluding the separately measured gcd calls of 0.15 ms and the list conversion. The later construction including reduction took 24.75 ms plus 16.03 ms for checking. The first two diagnostics together with the divisor run, table output and internal cross-checks took 1.22 s. Separate audit took 1.15 s. These small times are descriptive. The clocks exclude manual proof discovery. No fair speed comparison with a human or independent solver was performed.

**Strong conventional baseline.** With the theorem available, gcd alone decides the possible displacement. It does not need a new polynomial for each input. Computing one is justified here to supply a directly checkable bound with explicit coefficients. If classification is the sole objective, the conventional arithmetic test suffices.

## 4 · Comparison and audit

- [Official shortlist N1, printed page 81](https://www.imo-official.org/assets/documents/problems/2023/IMO2023SL.pdf#page=83) uses the two smallest primes and the complementary divisor test in its first solution. The frozen argument reaches the same contradiction. It also records why naive induction can assume a missing power exists.
- [G4, printed pages 63–66](https://www.imo-official.org/assets/documents/problems/2023/IMO2023SL.pdf#page=65) uses parallel sides and concurrence in its first solution, with other geometric approaches available. Our coordinate proof avoids dividing by a potentially zero direction component. The initial direction transcription failed the common-chord identity. The corrected formula passes ten rational identities. Acuteness, the arc choice, nonzero denominators and distinct circles require the written geometric argument.
- [A6, printed pages 23–26](https://www.imo-official.org/assets/documents/problems/2023/IMO2023SL.pdf#page=25) gives progression proofs via order and via repeated local configurations. The frozen argument also uses finite tuples at the end. Its earlier logarithm and inverse estimate made it possible to handle missing neighbours. The extension replaces sorting by a third application of the estimate. The official commentary discusses signed variations.
- A targeted search on IMO 2023 P3 generalisations, signed coefficients, logarithms and nonconsecutive offsets was inconclusive on priority. The ingredients include classical polynomial algebra, periodicity, gcd and recurrence estimates. Treat the new work here as internal derivations pending a broader audit and external proof review.

## 5 · Research decision

The strongest transfer came from P3. Its proof identified a precise failure mode and a reusable construction for a mathematical family outside V66's original input interface. P1 produced a useful boundary and a cost loss. P2 demonstrated ordinary mathematical problem solving with little evidence for the discovery framework.

The remaining bottleneck is specifying the intermediate problem. The program was told to search for a polynomial certificate. The next useful experiment is to withhold that target and compare generic construction against conventional algebra with the same operations available. Freeze the grammar and independent verification rules before testing. Keep the examples here as development data. V65 remains closed, Qwen stays paused, and the researcher retains the human experiment.
