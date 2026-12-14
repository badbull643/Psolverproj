# Held-out S3, track S (literal translation by Claude, before the run; engine V114 frozen). HMMT Nov 2026 Guts 16.
# N is a multiple of m = 2026, written N = m * j, and the answer N / m is j.
PARAMS = {"m": 2026}
m = param("m"); j, k, d = var("j"), var("k"), var("d")
N = m * j
divisor_count = count(d, integers(1, k), k % d == 0)
PROBLEM = minimum(j, integers(1, None), j, forall(k, integers(1, N), (N % k != 0) | (N % divisor_count == 0)))
