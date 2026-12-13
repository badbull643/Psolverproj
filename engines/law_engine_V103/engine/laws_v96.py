"""
V96 · Law discovery (frozen 13 December 2026 before any run).
Data: 50 noise-free training points per law in one range; scored ONLY on 200 points in an extrapolation range never seen.
Recovered = max relative error on the extrapolation range < 1e-6. Given to the engine: data and the units of each variable
(constants such as G or c appear as variables with fixed values). That the units are supplied is a real hint, recorded as such.

Engine (unified grammar; ordered simplest first; a failed fit is the witness that moves to the next composition):
  quotient   dimensional analysis: y' = y / (monomial with y's units), dimensionless groups pi_j (integer null space), drop
             groups that do not vary in the data
  transform  factors on a group u: u^a, (1 + k u^a)^b, exp(k u^a), sin(k u^a), cos(k u^a)
  combine    c*F,  c*F1*F2,  c1*F1 + c2*F2  (one or two groups; with two groups, factors may use different groups)
  name       snap exponents and inner constants to simple fractions (halves, thirds, quarters) and refit
  stop       first composition whose snapped fit has training relative error < 1e-9
Comparisons: (a) polynomial regression in the raw variables, degree <= 3; (b) the same engine without the quotient
(power law in the raw varying variables, then the factor grammar on each single raw variable).
Usage: python -B laws_v96.py OUT
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, json, time, itertools, math
from fractions import Fraction
import numpy as np
import sympy as sp
from scipy.optimize import least_squares

D = ["M", "L", "T", "Q", "K", "N"]                      # mass, length, time, charge, temperature, amount
def U(**k): return np.array([k.get(d, 0) for d in D], float)
G_, C_, R_, EPS_, GRAV = 1.3, 3.0, 0.8, 0.7, 2.1         # constants (fixed values, with units)
LAWS = [
 dict(name="Kepler third law", y=U(T=1), vars=dict(a=(U(L=1), (1, 2), (2, 4)), M=(U(M=1), (1, 2), (2, 4)), G=(U(L=3, M=-1, T=-2), G_)),
      f=lambda v: 2 * np.pi * np.sqrt(v["a"] ** 3 / (v["G"] * v["M"]))),
 dict(name="pendulum period", y=U(T=1), vars=dict(L=(U(L=1), (1, 2), (2, 4)), g=(U(L=1, T=-2), (1, 2), (2, 4))), f=lambda v: 2 * np.pi * np.sqrt(v["L"] / v["g"])),
 dict(name="spring-mass period", y=U(T=1), vars=dict(m=(U(M=1), (1, 2), (2, 4)), k=(U(M=1, T=-2), (1, 2), (2, 4))), f=lambda v: 2 * np.pi * np.sqrt(v["m"] / v["k"])),
 dict(name="Newton gravity", y=U(M=1, L=1, T=-2), vars=dict(m1=(U(M=1), (1, 2), (2, 4)), m2=(U(M=1), (1, 2), (2, 4)), r=(U(L=1), (1, 2), (2, 4)), G=(U(L=3, M=-1, T=-2), G_)),
      f=lambda v: v["G"] * v["m1"] * v["m2"] / v["r"] ** 2),
 dict(name="Coulomb law", y=U(M=1, L=1, T=-2), vars=dict(q1=(U(Q=1), (1, 2), (2, 4)), q2=(U(Q=1), (1, 2), (2, 4)), r=(U(L=1), (1, 2), (2, 4)), eps=(U(Q=2, T=2, M=-1, L=-3), EPS_)),
      f=lambda v: v["q1"] * v["q2"] / (4 * np.pi * v["eps"] * v["r"] ** 2)),
 dict(name="ideal gas", y=U(M=1, L=-1, T=-2), vars=dict(n=(U(N=1), (1, 2), (2, 4)), Tk=(U(K=1), (1, 2), (2, 4)), V=(U(L=3), (1, 2), (2, 4)), R=(U(M=1, L=2, T=-2, K=-1, N=-1), R_)),
      f=lambda v: v["n"] * v["R"] * v["Tk"] / v["V"]),
 dict(name="kinetic + potential energy", y=U(M=1, L=2, T=-2), vars=dict(m=(U(M=1), (1, 2), (2, 4)), v=(U(L=1, T=-1), (1, 2), (2, 4)), h=(U(L=1), (1, 2), (2, 4)), g=(U(L=1, T=-2), GRAV)),
      f=lambda v: 0.5 * v["m"] * v["v"] ** 2 + v["m"] * v["g"] * v["h"]),
 dict(name="projectile range", y=U(L=1), vars=dict(v=(U(L=1, T=-1), (1, 2), (2, 4)), th=(U(), (0.1, 0.6), (0.6, 1.4)), g=(U(L=1, T=-2), GRAV)),
      f=lambda v: v["v"] ** 2 * np.sin(2 * v["th"]) / v["g"]),
 dict(name="relativistic energy", y=U(M=1, L=2, T=-2), vars=dict(m=(U(M=1), (1, 2), (2, 4)), v=(U(L=1, T=-1), (0.3, 1.8), (1.8, 2.7)), c=(U(L=1, T=-1), C_)),
      f=lambda v: v["m"] * v["c"] ** 2 / np.sqrt(1 - v["v"] ** 2 / v["c"] ** 2)),
 dict(name="relativistic Doppler", y=U(T=-1), vars=dict(f0=(U(T=-1), (1, 2), (2, 4)), v=(U(L=1, T=-1), (0.3, 1.8), (1.8, 2.7)), c=(U(L=1, T=-1), C_)),
      f=lambda v: v["f0"] * np.sqrt((1 + v["v"] / v["c"]) / (1 - v["v"] / v["c"]))),
 dict(name="exponential decay", y=U(L=1), vars=dict(x0=(U(L=1), (1, 2), (2, 4)), t=(U(T=1), (0.0, 1.0), (1.0, 3.0)), tau=(U(T=1), 0.5)),
      f=lambda v: v["x0"] * np.exp(-v["t"] / v["tau"])),
 dict(name="relativistic velocity addition (stress case)", y=U(L=1, T=-1), vars=dict(u=(U(L=1, T=-1), (0.3, 1.5), (1.5, 2.7)), w=(U(L=1, T=-1), (0.3, 1.5), (1.5, 2.7)), c=(U(L=1, T=-1), C_)),
      f=lambda v: (v["u"] + v["w"]) / (1 + v["u"] * v["w"] / v["c"] ** 2)),
]

def sample(law, rng, n, which):
    v = {}
    for k, spec in law["vars"].items():
        if len(spec) == 2: v[k] = np.full(n, spec[1])
        else: lo, hi = spec[1] if which == "train" else spec[2]; v[k] = rng.uniform(lo, hi, n)
    return v, law["f"](v)

# ------------------------------------------------------------------ quotient (dimensional analysis)
def dimensional(law, v):
    names = list(law["vars"]); Umat = sp.Matrix([[sp.Rational(Fraction(x).limit_denominator(12)) for x in law["vars"][k][0]] for k in names]).T
    p = Umat.gauss_jordan_solve(sp.Matrix([sp.Rational(Fraction(x).limit_denominator(12)) for x in law["y"]]))[0]
    p = p.subs({s: 0 for s in p.free_symbols})
    groups = []
    for ns in Umat.nullspace():
        l = sp.ilcm(*[sp.fraction(e)[1] for e in ns]); ns = [int(e * l) for e in ns]; g = sp.igcd(*ns) or 1; ns = [e // g for e in ns]
        val = np.prod([v[k] ** e for k, e in zip(names, ns)], axis=0)
        if np.std(val) > 1e-12 * max(1e-300, np.abs(np.mean(val))): groups.append(ns)
    scale = lambda vv: np.prod([vv[k] ** float(e) for k, e in zip(names, p)], axis=0)
    pis = lambda vv: [np.prod([vv[k] ** e for k, e in zip(names, ns)], axis=0) for ns in groups]
    return [float(e) for e in p], groups, scale, pis

# ------------------------------------------------------------------ transform / combine grammar
FACTORS = {  # name: (number of params, function(u, params))
    "pow": (1, lambda u, q: np.abs(u) ** q[0]),
    "onep": (3, lambda u, q: np.abs(1 + q[0] * np.abs(u) ** q[1]) ** q[2]),
    "exp": (2, lambda u, q: np.exp(q[0] * np.abs(u) ** q[1])),
    "sin": (2, lambda u, q: np.sin(q[0] * np.abs(u) ** q[1])),
    "cos": (2, lambda u, q: np.cos(q[0] * np.abs(u) ** q[1])),
}
def templates(ngroups):
    out = [("const",)]
    for f in FACTORS:
        for g in range(ngroups): out.append(("mul", (f, g)))
    for (f1, f2) in itertools.combinations_with_replacement(FACTORS, 2):
        for g1 in range(ngroups):
            for g2 in range(ngroups): out.append(("mul", (f1, g1), (f2, g2)))
    for (f1, f2) in itertools.combinations_with_replacement(FACTORS, 2):
        for g1 in range(ngroups):
            for g2 in range(ngroups): out.append(("add", (f1, g1), (f2, g2)))
    cost = lambda t: (0 if t[0] == "const" else sum(FACTORS[f][0] for f, _ in t[1:]) + (1 if t[0] == "add" else 0), len(t))
    return sorted(out, key=cost)

def model(t, U_, q):
    if t[0] == "const": return np.full(len(U_[0]) if U_ else 1, q[0])
    i = 1 if t[0] == "mul" else 2; parts = []
    for f, g in t[1:]:
        n = FACTORS[f][0]; parts.append(FACTORS[f][1](U_[g], q[i:i + n])); i += n
    if t[0] == "mul": return q[0] * np.prod(parts, axis=0)
    return q[0] * parts[0] + q[1] * parts[1]

def nparams(t): return 1 if t[0] == "const" else (1 if t[0] == "mul" else 2) + sum(FACTORS[f][0] for f, _ in t[1:])

def snap(x):
    for den in (1, 2, 3, 4):
        r = round(x * den) / den
        if abs(r - x) < 2e-3: return r
    return x

def fit(t, U_, y, rng, starts=8):
    n = nparams(t); best = None
    lead = 1 if t[0] == "mul" or t[0] == "const" else 2
    for s in range(starts):
        q0 = rng.normal(0, 1, n); q0[:lead] = np.mean(y) if s == 0 else q0[:lead]
        try:
            r = least_squares(lambda q: (model(t, U_, q) - y) / np.abs(y), q0, max_nfev=400 * n)
        except Exception: continue
        if np.all(np.isfinite(r.fun)) and (best is None or r.cost < best.cost): best = r
    if best is None: return None, np.inf
    q = best.x.copy()
    q[lead:] = [snap(x) for x in q[lead:]]                       # name: simple fractions for exponents and inner constants
    try:
        r2 = least_squares(lambda c: (model(t, U_, np.r_[c, q[lead:]]) - y) / np.abs(y), q[:lead])
        q[:lead] = r2.x
    except Exception: pass
    err = np.max(np.abs(model(t, U_, q) / y - 1))
    return q, err

def discover(law, v, y, rng, use_quotient=True, t_budget=30.0):
    t0 = time.perf_counter(); trace = []
    if use_quotient:
        p, groups, scale, pis = dimensional(law, v); yr = y / scale(v); U_ = pis(v)
        trace.append(dict(op="quotient", groups=len(groups)))
    else:
        names = [k for k, s in law["vars"].items() if len(s) == 3]
        X = np.column_stack([np.log(v[k]) for k in names] + [np.ones(len(y))]); a = np.linalg.lstsq(X, np.log(y), rcond=None)[0]
        a = np.array([snap(x) for x in a[:-1]] + [a[-1]])
        mono = lambda vv: np.prod([vv[k] ** e for k, e in zip(names, a[:-1])], axis=0)
        yr = y / mono(v); U_ = [v[k] for k in names]; scale = mono; pis = lambda vv: [vv[k] for k in names]
        trace.append(dict(op="transform.log-power", exponents=[float(x) for x in a[:-1]]))
    for t in templates(len(U_)):
        if time.perf_counter() - t0 > t_budget: trace.append(dict(op="stop", reason="time")); break
        if t[0] != "const" and not U_: continue
        q, err = fit(t, U_, yr, rng)
        trace.append(dict(op="combine/transform", template=str(t), train_err=float(err)))
        if err < 1e-9:
            return dict(template=t, q=q, scale=scale, pis=pis, train_err=float(err), trace=trace)
    return dict(template=None, trace=trace)

def poly_baseline(law, v, y, vt):
    names = [k for k, s in law["vars"].items() if len(s) == 3]
    def feats(vv):
        cols = [np.ones(len(vv[names[0]]))]
        for d in (1, 2, 3):
            for c in itertools.combinations_with_replacement(names, d): cols.append(np.prod([vv[k] for k in c], axis=0))
        return np.column_stack(cols)
    a = np.linalg.lstsq(feats(v), y, rcond=None)[0]; return feats(vt) @ a, float(np.max(np.abs(feats(v) @ a / y - 1)))

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i, law in enumerate(LAWS):
        rng = np.random.default_rng(100 + i); v, y = sample(law, rng, 50, "train"); vt, yt = sample(law, rng, 200, "test")
        row = dict(law=law["name"])
        for arm, uq in (("engine", True), ("no_quotient", False)):
            t0 = time.perf_counter(); res = discover(law, v, y, np.random.default_rng(7), use_quotient=uq)
            if res["template"] is not None:
                pred = res["scale"](vt) * model(res["template"], res["pis"](vt), res["q"]); ext = float(np.max(np.abs(pred / yt - 1)))
                row[arm] = dict(template=str(res["template"]), params=[float(x) for x in res["q"]], train_err=res["train_err"], extrap_err=ext,
                                recovered=ext < 1e-6, steps=len(res["trace"]), seconds=round(time.perf_counter() - t0, 2))
            else:
                row[arm] = dict(template=None, recovered=False, steps=len(res["trace"]), seconds=round(time.perf_counter() - t0, 2))
            row[arm + "_trace"] = res["trace"][:3]
        pred, tr = poly_baseline(law, v, y, vt); ext = float(np.max(np.abs(pred / yt - 1)))
        row["polynomial"] = dict(train_err=tr, extrap_err=ext, recovered=ext < 1e-6)
        open(os.path.join(out, "v96.jsonl"), "a").write(json.dumps(row) + "\n")
        fmt = lambda d: ("RECOVERED" if d["recovered"] else "--") + (f" ext {d['extrap_err']:.1e}" if "extrap_err" in d else "")
        print(f"{law['name']:45s} engine {fmt(row['engine']):22s} no-quotient {fmt(row['no_quotient']):22s} poly {fmt(row['polynomial'])}",
              "|", row["engine"].get("template"), [round(x, 4) for x in row["engine"].get("params", [])], flush=True)
