"""Second exact method: CP-SAT (OR-Tools) for the largest corner-free subset of [n]x[n].

Usage: python corner_cpsat.py n mode time_limit_s
Prints: n mode value OPTIMAL|<status> bound=<proved upper bound> set=i,j,...  (cell i = (i // n, i % n))
mode 0: corners with d > 0; mode 1: d != 0. No symmetry breaking, so the model is independent of the others.
"""
import sys
from ortools.sat.python import cp_model

n, mode, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
m = cp_model.CpModel()
x = [m.NewBoolVar(f"c{i}") for i in range(n * n)]
v = lambda a, b: x[a * n + b]
for a in range(n):
    for b in range(n):
        for d in range(-(n - 1), n):
            if d == 0 or (mode == 0 and d < 0):
                continue
            if 0 <= a + d < n and 0 <= b + d < n:
                m.AddBoolOr([v(a, b).Not(), v(a + d, b).Not(), v(a, b + d).Not()])
# Optional sub-square cuts: every k x k sub-square of a corner-free set is corner-free,
# so it holds at most f(k). Pass f as a 4th argument "f1,f2,...,f_{n-1}" (values proved for smaller k).
if len(sys.argv) > 4:
    f = [None] + [int(t) for t in sys.argv[4].split(",")]
    for k in range(2, min(n, len(f))):
        for a in range(n - k + 1):
            for b in range(n - k + 1):
                m.Add(sum(v(a + i, b + j) for i in range(k) for j in range(k)) <= f[k])
m.Maximize(sum(x))
s = cp_model.CpSolver()
s.parameters.max_time_in_seconds = tl
s.parameters.num_workers = 2
st = s.Solve(m)
S = [i for i in range(n * n) if s.Value(x[i])] if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else []
print(n, mode, len(S), s.StatusName(st), f"bound={int(s.BestObjectiveBound())}", f"{s.WallTime():.1f}s",
      "set=" + ",".join(map(str, S)), flush=True)
