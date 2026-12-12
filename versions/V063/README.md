# V63 · Reading and reproduction guide

Start with the unchanged [RESEARCH_STRATEGY_GUIDE.md](RESEARCH_STRATEGY_GUIDE.md). Read [ATTEMPTS.md](ATTEMPTS.md) first to see the unamended pre-comparison proofs. [V63_RESEARCH_REPORT.md](V63_RESEARCH_REPORT.md) contains the subsequent official comparison and follow-ups. [COLLISION_ARGUMENT.md](COLLISION_ARGUMENT.md) develops the general counting proof. Open V63_Transfer_Lab.html locally with JavaScript enabled for the three illustrative scenes. The third is a post-comparison construction.

Extract the checkpoint ZIP and open a terminal in the extracted folder. No third-party modules, model, network or original problem PDF are needed for the scripts. Run with ordinary CPython 3.12.16, standard library and assertions enabled.

    python replay.py

On Windows py -3.12 replay.py is an alternative. Allow roughly a minute on a comparable computer. The wrapper verifies the hashes and re-creates 12 deterministic logs, CSV and JSON files in a temporary directory, comparing the bytes with the distributed versions. Timing files ending in _ns.json preserve one run's nanoseconds and are excluded from byte comparison. Individual scripts overwrite their own outputs if run in place. Different interpreters and platforms may affect byte matching. An optional page logic test uses Node.js.

    node test_lab.js

This uses simulated controls and verifies 225 positions, 11 equality examples and three grid settings. Rendered browser layout was not verified.

## Files and cost conventions

- PLAN.md and PLAN.sha256 fix the public contest selection. ATTEMPTS.sha256 covers the plan and all submissions before solution comparison. EXTENSION.md and CHECKS.md specify post-comparison work. CODE.sha256 captures the experiment scripts. SHA256SUMS.txt covers every other top-level file. Local hashes are integrity records. The official online papers are linked in the proofs and report and are not copied into the checkpoint.
- check.py recreates checks.json and roots.csv. The three tests use exact arithmetic. Geometry checks all acute triangles among 36 integer points on a radius-65 circle. The grid of rational inputs uses numerators −7 to 7 and denominators 1 to 7 with invalid triples removed. For c from 1 through 32, the roots table lists smaller nonzero roots n for odd primes p up to 5,000, the gap d, cofactor k and whether the original strict inequality holds. Primes dividing c have only the zero root and are omitted.
- moduli.py recreates moduli.csv, cover.json, work.json and progression.json. The cover records the permitted prime powers and all odd deficits each rules out. Square counts include precomputation for new prime powers. The direct method tests only one representative of each sign pair until an obstruction to the current candidate is found. Both methods reuse smaller indices. Times exclude serialisation. The alternate progression is a separate post hoc search. Every checked input is generated in the scripts.
- collision.py recreates collisions.csv and frequency.csv. A channel is a pair of prime and distinct root of the polynomial modulo it. Each vector is the coefficient list of a polynomial, constant coefficient first. The bucket count and direct comparison count ordered pairs of distinct grid points, though direct evaluations use sign symmetry and are charged once per unordered pair. repeated pairs in repeat_pairs have more than one agreement at some single prime. peak is the largest absolute multiplication determinant. The direct audit includes the determinant calculations and divisibility assertions. Unlike elapsed time, the table evaluation counts isolate only answer-map evaluations. Values in the frequency table are counts of inputs whose largest factor exceeds the named fixed bound, using natural logs. x2-1 is excluded from that table.
- audit.py tests primitive fractional linear maps by formally expanding the cleared product-one identity. It checks every smaller even modulus independently, confirms the progression, and directly factors 10,000 polynomial values. The classification and limiting arguments use proofs. No finite test substitutes for them.
- The continuation ZIP includes the complete current checkpoint and the unchanged V62 continuation, preserving prior checkpoints and model work. Start a new session with CONTINUE_FROM_V63.md.
