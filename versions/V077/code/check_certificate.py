"""
Standalone checker for a language-ceiling certificate (plain Python, integers only, no libraries).

A certificate file (JSON) states: orbit weights w (the orbit sizes), the incompatible orbit pairs, a
denominator Q, an integer tQ, and integer matrices Yq (on incompatible pairs only) and Nq (>= 0).
It proves: every union of these orbits that is a valid set has at most floor(tQ / Q) points,
because M = tQ*diag(w) - Q*w w^T - Yq - Nq is positive definite (checked exactly here), and for the
rank-one matrix X of any valid union, <M, X> >= 0 forces size <= tQ/Q.

The certificate does not check that the orbits and the incompatible pairs were computed correctly from the
problem; for that, rerun the orbit computation (general_escalation.py) or recompute them independently.
Usage: python check_certificate.py certificate.json
"""
import json, sys

def bareiss_pd(A):
    A = [row[:] for row in A]; n = len(A); prev = 1
    for k in range(n):
        if A[k][k] <= 0: return False
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return True

def check(c):
    w, Q, tQ = c["w"], c["Q"], c["tQ"]; K = len(w)
    inc = {(a, b) for a, b in c["incompatible_pairs"]} | {(b, a) for a, b in c["incompatible_pairs"]}
    Y = c["Yq"]; N = c["Nq"]
    for a in range(K):
        for b in range(K):
            assert Y[a][b] == Y[b][a] and N[a][b] == N[b][a], "matrices must be symmetric"
            assert N[a][b] >= 0, "N must be non-negative"
            if Y[a][b] != 0: assert (a, b) in inc, "Y may only be non-zero on incompatible pairs"
    M = [[(tQ * w[a] if a == b else 0) - Q * w[a] * w[b] - Y[a][b] - N[a][b] for b in range(K)] for a in range(K)]
    assert bareiss_pd(M), "matrix is not positive definite"
    return tQ // Q                                   # floor of the certified bound

if __name__ == "__main__":
    c = json.load(open(sys.argv[1]))
    bound = check(c)
    print(f"VALID: every valid union of these {len(c['w'])} orbits has at most {c['tQ'] / c['Q']:.6f}, "
          f"so at most {bound} points; claimed closure below {c.get('target')}: {bound < c.get('target', 10**9)}")
