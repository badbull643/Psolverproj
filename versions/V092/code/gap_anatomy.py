"""
V88 · Gap anatomy: why does symmetry stop short of the optimum, and what would close the gap?
Frozen 13 December 2026 before any run.

For each instance with a computable optimum (all exact integer programs, HiGHS via scipy, gap 0):
  OPT   : the true optimum.
  SYM_L : for every orbit language L the engine finds automatically (V87 rule), the best set that is a union of
          L-orbits, solved EXACTLY (one variable per orbit). SYM = max over L. So OPT - SYM is the limit of symmetry
          itself, not of our search.
  DIST  : from the best symmetric set s*, the fewest changes (removals r + additions a) to reach SOME optimal set:
          minimise |S xor s*| subject to S valid and |S| >= OPT. Then a - r = OPT - SYM.
Questions: how often is SYM = OPT; when not, is the gap a few local changes (a repair-type operation of radius r+a)
or a different structure altogether (large distance)?
Usage: python -B gap_anatomy.py OUT
"""
import sys, os, json, time, random, itertools
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE)): sys.path.insert(0, p)
import generic as G, run_v87 as R

TL = 60.0

def conflict_rows(P, col_of, ncols):
    rows, cols, vals, ub = [], [], [], []
    for k, c in enumerate(P.configs):
        coef = {}
        for e in c: coef[col_of[e]] = coef.get(col_of[e], 0) + 1
        for j, v in coef.items(): rows.append(k); cols.append(j); vals.append(v)
        ub.append(len(c) - 1)
    A = csr_matrix((vals, (rows, cols)), shape=(len(P.configs), ncols))
    return A, np.array(ub, float)

def solve(c, A, ub, extra=(), tl=None):
    tl = TL if tl is None else tl   # V88 fix: read the module-level cap at call time
    cons = [LinearConstraint(A, -np.inf, ub)] + list(extra)
    r = milp(c, constraints=cons, integrality=np.ones(len(c)), bounds=Bounds(0, 1),
             options=dict(time_limit=tl, mip_rel_gap=0))
    x = None if r.x is None else np.round(r.x).astype(int)
    return x, r.status == 0, r

def optimum(P):
    A, ub = conflict_rows(P, list(range(P.N)), P.N)
    x, proved, r = solve(-np.ones(P.N), A, ub)
    return (int(x.sum()) if x is not None else None), proved, ([i for i in range(P.N) if x[i]] if x is not None else [])

def symmetric_best(P, orb):
    col = [0] * P.N
    for j, o in enumerate(orb):
        for e in o: col[e] = j
    A, ub = conflict_rows(P, col, len(orb))
    x, proved, r = solve(-np.array([len(o) for o in orb], float), A, ub)
    S = [e for j, o in enumerate(orb) if x is not None and x[j] for e in o]
    return S, proved

def distance(P, s, opt):
    A, ub = conflict_rows(P, list(range(P.N)), P.N)
    ins = np.zeros(P.N); ins[list(s)] = 1
    c = 1 - 2 * ins                                     # |S xor s| = |s| + sum c_i x_i
    size = LinearConstraint(np.ones((1, P.N)), opt, np.inf)
    x, proved, r = solve(c, A, ub, extra=[size])
    if x is None: return None
    S = {i for i in range(P.N) if x[i]}; s = set(s)
    return dict(removed=len(s - S), added=len(S - s), distance=len(s ^ S), proved=proved, optimal_set=sorted(S))

def instances():
    for n in range(5, 10): yield "corner d>0", n, G.corner(n, 0)
    for n in range(5, 9): yield "corner d!=0", n, G.corner(n, 1)
    for n in range(5, 10): yield "square-free", n, R.square_free(n)
    for n in range(5, 10): yield "no-three-in-line", n, G.no3(n)
    for n in range(5, 9): yield "rectangle-free", n, G.rect(n)
    for k in (3, 4): yield "cap set", k, R.cap_set(k)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for fam, n, P in instances():
        t0 = time.time(); opt, proved, Sopt = optimum(P)
        gens, order = G.symmetry(P); langs = R.languages_v87(P, gens, random.Random(0))
        sym = []
        for orb in langs:
            S, pr = symmetric_best(P, orb); assert P.valid(S)
            sym.append(dict(orbits=len(orb), value=len(S), proved=pr, set=sorted(S)))
        row = dict(family=fam, n=n, elements=P.N, opt=opt, opt_proved=proved, group_order=order, languages=len(langs))
        if sym:
            b = max(sym, key=lambda d: (d["value"], d["orbits"]))
            row.update(sym_best=b["value"], sym_best_orbits=b["orbits"], sym_values=sorted(d["value"] for d in sym),
                       all_sym_proved=all(d["proved"] for d in sym))
            if opt is not None and proved:
                d = distance(P, b["set"], opt); row.update(gap=opt - b["value"], **{k: v for k, v in d.items() if k != "optimal_set"})
                json.dump(dict(symmetric=b["set"], optimal=d["optimal_set"]), open(os.path.join(out, f"sets_{fam.replace(' ', '_')}_{n}.json"), "w"))
        row["seconds"] = round(time.time() - t0, 1)
        open(os.path.join(out, "v88.jsonl"), "a").write(json.dumps(row) + "\n")
        print({k: row.get(k) for k in ("family", "n", "opt", "opt_proved", "group_order", "languages", "sym_best", "gap",
                                       "removed", "added", "distance", "seconds")}, flush=True)
