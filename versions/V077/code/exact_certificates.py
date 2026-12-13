"""
Shape of a Problem - exact certificates for the language ceilings of general_escalation.py (13 December 2026)

The language ceiling is the weighted Schrijver theta' of the orbit compatibility graph (orbits a, weights w_a):
    max  sum_ab w_a w_b X_ab   s.t.  sum_a w_a X_aa = 1,  X psd,  X >= 0,  X_ab = 0 for incompatible a != b.
Weak duality: for any symmetric Y supported on incompatible pairs, any elementwise N >= 0 and any t with
    M = t*diag(w) - w w^T - Y - N  positive definite,
every union of orbits that is a valid set has size <= t.  (<M, X> >= 0 for the rank-one X of the set.)
A certificate is therefore (t, Y, N) with all entries rational over one denominator Q; the checker verifies
N >= 0, the support of Y, and positive definiteness of the integer matrix Q*M exactly, by fraction-free
(Bareiss) elimination: all leading principal minors positive (Sylvester's criterion). No floating point is
used in the check.

Usage: python exact_certificates.py [output_folder] [seconds_per_problem]   (needs numpy, cvxpy, scs)
"""
import sys, os, csv, math, random, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import general_escalation as ge

Q = 10 ** 6

def numeric_dual(C, w):
    import cvxpy as cp
    K = len(w); w = np.asarray(w, float); D = np.diag(w); WW = np.outer(w, w)
    inc = (~C) & ~np.eye(K, dtype=bool)
    t = cp.Variable(); Y = cp.Variable((K, K), symmetric=True); N = cp.Variable((K, K), symmetric=True)
    cons = [t * D - WW - Y - N >> 0, N >= 0, cp.multiply(Y, (~inc).astype(float)) == 0]
    cp.Problem(cp.Minimize(t), cons).solve(solver="SCS", eps_abs=1e-7, eps_rel=1e-7, max_iters=100000)
    return t.value, Y.value, N.value, inc

def bareiss_pd(M):
    """Exact test that the integer symmetric matrix M is positive definite."""
    A = [list(map(int, r)) for r in M]; n = len(A); prev = 1
    for k in range(n):
        if A[k][k] <= 0: return False
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return True

def certify(C, w, target):
    """Try to certify exactly that every valid union of orbits has size < target. Returns (ok, t_exact)."""
    t, Y, N, inc = numeric_dual(C, w)
    if t is None: return False, None
    K = len(w); w_int = np.asarray(w, dtype=object)
    Yi = np.where(inc, np.rint(Y * Q), 0).astype(np.int64).astype(object); Yi = (Yi + Yi.T) // 2 if False else Yi
    Yi = np.triu(Yi, 1); Yi = Yi + Yi.T
    Ni = np.maximum(np.rint(N * Q), 0).astype(np.int64).astype(object); Ni = np.triu(Ni); Ni = Ni + np.triu(Ni, 1).T
    A = np.outer(w_int, w_int) * Q + Yi + Ni                       # Q * (w w^T + Y + N), exact integers
    Af = np.array(A, float) / Q; s = 1 / np.sqrt(np.asarray(w, float))
    lam = np.linalg.eigvalsh(Af * np.outer(s, s)).max()             # numeric guess for the smallest t
    for bump in (1e-6, 1e-5, 1e-4, 1e-3):
        tQ = int(math.ceil((lam + bump) * Q))                       # t = tQ / Q
        if tQ >= target * Q: return False, tQ / Q
        M = np.diag([tQ * int(x) for x in w]) - A
        if bareiss_pd(M.tolist()):
            certify.last = dict(w=[int(x) for x in w], Q=Q, tQ=tQ, target=int(target),
                                incompatible_pairs=[[int(a), int(b)] for a, b in zip(*np.nonzero(np.triu(inc, 1)))],
                                Yq=[[int(v) for v in r] for r in Yi], Nq=[[int(v) for v in r] for r in Ni])
            return True, tQ / Q
    return False, None

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    rows = []
    for kind, q, d, known in (("code:3", 2, 9, 40), ("code:3", 2, 10, 72), ("code:4", 2, 11, 72), ("oddcycle", 7, 4, 17)):
        P = ge.Problem(kind, q, d); ceiling = math.floor(ge.full_theta_prime(P) + 1e-6)
        rng = random.Random(7); t0 = time.perf_counter(); seen = set()
        stats = dict(numerically_closed=0, exactly_certified=0, not_certified=0, max_orbits=0)
        while time.perf_counter() - t0 < T:
            gens = [ge.random_element(P, rng, 0.5) for _ in range(rng.choice((1, 2)))]
            maps = [P.act(g) for g in gens]; lab = ge.orbit_labels(maps); h = hash(lab.tobytes())
            if h in seen: continue
            seen.add(h)
            orbits = [o for o in ge.orbits_from_labels(lab) if len(o) <= ceiling]
            good = [o for o in orbits if P.independent(o)]
            if not good or len(good) > 120: continue
            w = [len(o) for o in good]; C = ge.compat_matrix(P, good)
            th = ge.weighted_theta_prime(C, w)
            if th is None or th + 1e-3 >= known + 1: continue          # only languages closed at the known value
            stats["numerically_closed"] += 1; stats["max_orbits"] = max(stats["max_orbits"], len(w))
            ok, t_exact = certify(C, w, known + 1)
            stats["exactly_certified" if ok else "not_certified"] += 1
            if ok and not os.path.exists(os.path.join(OUT, f"L_certificate_{kind.replace(':', '')}_q{q}_d{d}.json")) and len(w) >= 20:
                import json
                with open(os.path.join(OUT, f"L_certificate_{kind.replace(':', '')}_q{q}_d{d}.json"), "w") as fh:
                    json.dump(certify.last, fh)
        row = dict(problem=P.name, known=known, languages_seen=len(seen), seconds=round(time.perf_counter() - t0, 1), **stats)
        print(row, flush=True); rows.append(row)
    with open(os.path.join(OUT, "L_exact_certificates.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
