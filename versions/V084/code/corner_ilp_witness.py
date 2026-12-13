"""Independent check of the exact corner-free values by integer programming (HiGHS via SciPy).
maximise sum x_p  s.t.  x_a + x_b + x_c <= 2 for every corner {a,b,c} in the n x n grid.
Usage: python corner_ilp.py n mode [time_limit]     mode 0: d > 0; mode 1: d != 0"""
import sys, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
n, mode = int(sys.argv[1]), int(sys.argv[2]); tl = float(sys.argv[3]) if len(sys.argv) > 3 else 600
idx = lambda x, y: x * n + y
cons = set()
for x in range(n):
    for y in range(n):
        for d in range(-(n - 1), n):
            if d == 0 or (mode == 0 and d < 0): continue
            if 0 <= x + d < n and 0 <= y + d < n:
                cons.add(tuple(sorted((idx(x, y), idx(x + d, y), idx(x, y + d)))))
A = lil_matrix((len(cons), n * n))
for r, c in enumerate(cons):
    for v in c: A[r, v] = 1
res = milp(-np.ones(n * n), constraints=LinearConstraint(A.tocsr(), -np.inf, 2), integrality=np.ones(n * n),
           bounds=Bounds(0, 1), options=dict(time_limit=tl, mip_rel_gap=0))
proved = res.status == 0
S = [i for i in range(n * n) if res.x is not None and res.x[i] > 0.5]
print(n, mode, len(S), "proved" if proved else f"status {res.status}: {res.message}", "set=" + ",".join(map(str, S)))
