"""
V89 square-free 9x9 (frozen before running). (1) Prove the optimum: HiGHS with sub-square cuts (every k x k block of a
square-free set is square-free, so holds at most f(k); f computed here exactly for k = 2..8), 240 s.
(2) How close to symmetric can an optimal set be? For each of the 7 non-identity grid symmetries g: minimise |S xor gS|
over square-free S with |S| = OPT (60 s each). 0 would mean a symmetric optimum exists (V88 says none for these).
Usage: python -B squarefree9.py OUT
"""
import sys, os, json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_v87 as R

def model(n, f=None):
    P = R.square_free(n); N = n * n; rows = []
    for c in P.configs: rows.append((list(c), len(c) - 1))
    if f:
        for k in range(2, n):
            for a in range(n - k + 1):
                for b in range(n - k + 1): rows.append(([(a + i) * n + b + j for i in range(k) for j in range(k)], f[k]))
    return P, rows

def build(rows, nvar):
    A = lil_matrix((len(rows), nvar)); ub = []
    for r, (idx, u) in enumerate(rows):
        for i in idx: A[r, i] += 1
        ub.append(u)
    return A.tocsr(), np.array(ub, float)

def maximise(n, f, tl):
    P, rows = model(n, f); A, ub = build(rows, n * n)
    r = milp(-np.ones(n * n), constraints=[LinearConstraint(A, -np.inf, ub)], integrality=np.ones(n * n), bounds=Bounds(0, 1),
             options=dict(time_limit=tl, mip_rel_gap=0))
    S = [i for i in range(n * n) if r.x is not None and r.x[i] > 0.5]
    return P, S, r.status == 0, -r.mip_dual_bound if hasattr(r, "mip_dual_bound") and r.mip_dual_bound is not None else None

def syms(n):
    T = [lambda x, y: (y, x), lambda x, y: (n-1-x, y), lambda x, y: (x, n-1-y), lambda x, y: (n-1-x, n-1-y),
         lambda x, y: (y, n-1-x), lambda x, y: (n-1-y, x), lambda x, y: (n-1-y, n-1-x)]
    names = ["transpose", "flip rows", "flip columns", "rotate 180", "rotate 90", "rotate 270", "anti-transpose"]
    return [(nm, [t(i // n, i % n)[0] * n + t(i // n, i % n)[1] for i in range(n * n)]) for nm, t in zip(names, T)]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); n = 9
    f = {}
    for k in range(2, n):
        _, S, pr, _ = maximise(k, {kk: f[kk] for kk in f} if f else None, 60); assert pr; f[k] = len(S)
    P, S, proved, bound = maximise(n, f, 240)
    res = dict(n=n, f=f, value=len(S), proved=proved, valid=P.valid(S), set=S)
    print({k: v for k, v in res.items() if k != "set"}, flush=True)
    OPT = len(S); near = []
    _, rows = model(n, f); N = n * n
    for name, g in syms(n):
        # variables x (N) and d (N): d_i >= x_i - x_g(i), d_i >= x_g(i) - x_i ; minimise sum d ; sum x = OPT
        R2 = [(list(idx), u) for idx, u in rows]; A = lil_matrix((len(R2) + 2 * N + 1, 2 * N)); lo, hi = [], []
        for r, (idx, u) in enumerate(R2):
            for i in idx: A[r, i] += 1
            lo.append(-np.inf); hi.append(u)
        r0 = len(R2)
        for i in range(N):
            A[r0 + 2*i, i] += 1; A[r0 + 2*i, g[i]] -= 1; A[r0 + 2*i, N + i] -= 1; lo.append(-np.inf); hi.append(0)
            A[r0 + 2*i + 1, g[i]] += 1; A[r0 + 2*i + 1, i] -= 1; A[r0 + 2*i + 1, N + i] -= 1; lo.append(-np.inf); hi.append(0)
        for i in range(N): A[r0 + 2*N, i] = 1
        lo.append(OPT); hi.append(OPT)
        c = np.r_[np.zeros(N), np.ones(N)]
        r = milp(c, constraints=[LinearConstraint(A.tocsr(), np.array(lo), np.array(hi))], integrality=np.r_[np.ones(N), np.zeros(N)],
                 bounds=Bounds(0, 1), options=dict(time_limit=60, mip_rel_gap=0))
        x = [i for i in range(N) if r.x is not None and r.x[i] > 0.5]; gx = {g[i] for i in x}
        row = dict(symmetry=name, min_asymmetry=len(set(x) ^ gx) if r.x is not None else None, proved=r.status == 0,
                   valid=P.valid(x) and len(x) == OPT, set=x)
        near.append(row); print({k: v for k, v in row.items() if k != "set"}, flush=True)
    json.dump(dict(optimum=res, near_symmetry=near), open(os.path.join(out, "squarefree9.json"), "w"))
