"""V97 small-case computations used in the frozen attempts (P1 exhaustive n <= 4; P2 reachable maxima n <= 31). Standard library only."""
import math
def best_odd(S, n):
    return max([(b - a) * (d - c) for a in range(n + 1) for b in range(a + 1, n + 1) for c in range(n + 1) for d in range(c + 1, n + 1)
                if S[b][d] ^ S[a][d] ^ S[b][c] ^ S[a][c]] or [0])
def p1(n):
    pts = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]; worst = None
    for mask in range(1, 2 ** len(pts)):
        S = [[0] * (n + 1) for _ in range(n + 1)]
        for k, (i, j) in enumerate(pts):
            if mask >> k & 1: S[i][j] = 1
        b = best_odd(S, n); worst = b if worst is None else min(worst, b)
    return worst
def nearest(V, j):
    q, r = divmod(V, j); return (q + 1) * j if 2 * r >= j else q * j
def p2(n):
    seen = {1}; stack = [1]
    while stack:
        V = stack.pop()
        for j in range(2, n + 1):
            W = nearest(V, j)
            if W not in seen: seen.add(W); stack.append(W)
    return max(seen)
if __name__ == "__main__":
    P1 = {n: p1(n) for n in (2, 4)}; assert P1 == {2: 1, 4: 4}, P1
    P2 = [p2(n) for n in range(2, 24)]
    assert P2 == [2, 4, 4, 12, 12, 36, 72, 72, 72, 192, 192, 1080, 1080, 1080, 3360, 27120, 28800, 65520, 65520, 65520, 65520, 306000], P2
    print("P1 minima (n=2,4):", P1, "| P2 f(2..23):", P2)
