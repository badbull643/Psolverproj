"""
V99 · Closing the loop: certified failure -> generated operation -> retry (frozen 13 December 2026 before any run).

V98 could prove "no product or sum of single-group factors fits this law" (non-separable) and name the missing
operation, but had no way to add it. V99 closes the loop without a hand-picked list:

  1. Certificates as in V98, extended: with three or more relevant groups the separability test runs on every pair
     (the other groups held at a data row's values).
  2. On a non-separable certificate for groups (i, j), new operations are GENERATED from the engine's own grammar:
       compose (V26 Combine/Transform; V77 'compose'):  c * OUT( inner ) * prod_k u_k^e_k  (k = other relevant groups)
         inner = every existing template on two factors that uses BOTH groups i and j (mul and add forms of V96);
         OUT   = every existing factor function applied to the inner expression (pow, onep, exp, sin, cos), plus the
                 grammar's 'reverse' of each (pow -> pow, exp -> log, sin -> arcsin, cos -> arccos; onep has no
                 elementary reverse and is skipped).
  3. Return obligation (V26), i.e. the certificate applied to the new operations themselves: a generated template is
     kept only if random instances of it are themselves non-separable in (i, j). Templates that could never satisfy
     the certificate (e.g. pow of a product, log of a product) are discarded before any fitting.
  4. Survivors are fitted cheapest first (number of parameters) in the time left of the same 30 s budget.
Statuses: recovered / certified: missing operation, composition exhausted / uncertified: out of time (composition) /
everything else as V98. Uncertified failures are handled exactly as in V98 (no change).

Test: a FRESH holdout of 20 Feynman laws (seed 99) never used in V96, V96b or V98: arms V98 and V99.
Also V99 on the 7 laws V98 certified non-separable (exposed: these motivated V99; reported separately).
Scoring exactly as V96b/V98 (extrapolation, 1e-6).   Usage: python -B laws_v99.py ARM SET OUT
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, json, time, glob, itertools
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import laws_v98 as V
L, B = V.L, V.B
_CERTS_V98 = V.certificates                                  # crash fix after first launch: keep the original

# ------------------------------------------------------------------ certificates, pairwise
def certificates_v99(R, rng):
    certs, relevant = _CERTS_V98(R, rng)                     # V98 (handles exactly two relevant groups)
    if R.oracle and len(relevant) > 2:
        for g1, g2 in itertools.combinations(relevant, 2):
            mul_ok = add_ok = True; tested = 0
            for _ in range(12):
                b = rng.integers(len(R.yr)); c = rng.integers(len(R.yr))
                a1, c1 = R.U[g1][b], R.U[g1][c]; b2, d2 = R.U[g2][b], R.U[g2][c]
                vals = [R.at(b, {g1: a1, g2: b2}), R.at(b, {g1: c1, g2: d2}), R.at(b, {g1: a1, g2: d2}), R.at(b, {g1: c1, g2: b2})]
                if any(v is None for v in vals): continue
                tested += 1; A, Bv, C, D = vals
                if abs(A * Bv - C * D) > 1e-8 * max(abs(A * Bv), 1e-300): mul_ok = False
                if abs((A + Bv) - (C + D)) > 1e-8 * max(abs(A) + abs(Bv), 1e-300): add_ok = False
            if tested >= 4 and not mul_ok and not add_ok:
                certs.append(dict(kind="non-separable", groups=[g1, g2], tests=tested,
                                  missing="an operation combining two groups non-separably"))
    return certs, relevant

# ------------------------------------------------------------------ generated operations
OUTER = {   # name: (params, function of the inner expression)
    "pow":    (1, lambda w, q: np.abs(w) ** q[0]),
    "onep":   (1, lambda w, q: np.abs(1 + w) ** q[0]),
    "exp":    (0, lambda w, q: np.exp(w)),
    "sin":    (0, lambda w, q: np.sin(w)),
    "cos":    (0, lambda w, q: np.cos(w)),
    "log":    (0, lambda w, q: np.log(np.abs(w))),          # reverse of exp
    "arcsin": (0, lambda w, q: np.arcsin(w)),               # reverse of sin
    "arccos": (0, lambda w, q: np.arccos(w)),               # reverse of cos
}

def inner_templates(i, j):
    out = set()
    for t in L.templates(max(i, j) + 1):
        if t[0] == "const" or len(t) != 3: continue
        gs = {g for _, g in t[1:]}
        if gs == {i, j}: out.add((t[0],) + tuple(sorted(t[1:])))   # mul and add commute: one canonical order (pre-run smoke-test fix)
    return sorted(out, key=lambda t: (L.nparams(t), str(t)))

def ncomp(t): return 1 + OUTER[t[1]][0] + L.nparams(t[2]) + len(t[3])

def model_comp(t, U, q):
    _, o, inner, others = t; no = OUTER[o][0]; ni = L.nparams(inner)
    w = L.model(inner, U, q[1 + no:1 + no + ni])
    y = q[0] * OUTER[o][1](w, q[1:1 + no])
    for k, g in enumerate(others): y = y * np.abs(U[g]) ** q[1 + no + ni + k]
    return y

def non_separable_instance(t, i, j, rng, ngroups):
    """Return obligation: does a random instance of t violate both separability identities in (i, j)?"""
    for _ in range(10):
        q = rng.normal(0, 1, ncomp(t)); q[0] = 1.0
        pts = rng.uniform(0.5, 2.0, (3, 2, 2)); good = 0
        for (a, c), (b, d) in pts:
            def f(x, z):
                U = [np.array([1.3])] * ngroups; U = list(U); U[i] = np.array([x]); U[j] = np.array([z])
                with np.errstate(all="ignore"): return float(model_comp(t, U, q)[0])
            A, Bv, C, D = f(a, b), f(c, d), f(a, d), f(c, b)
            if not np.all(np.isfinite([A, Bv, C, D])) or min(abs(A), abs(Bv), abs(C), abs(D)) < 1e-9: break
            if abs(A * Bv - C * D) > 1e-6 * abs(A * Bv) and abs((A + Bv) - (C + D)) > 1e-6 * (abs(A) + abs(Bv)): good += 1
        if good == 3: return True
    return False

def generate(pair, relevant, ngroups, rng):
    i, j = pair; others = tuple(g for g in relevant if g not in pair); kept, dropped = [], 0
    for inner in inner_templates(i, j):
        for o in OUTER:
            t = ("comp", o, inner, others)
            if non_separable_instance(t, i, j, rng, ngroups): kept.append(t)
            else: dropped += 1
    return sorted(kept, key=lambda t: (ncomp(t), list(OUTER).index(t[1]), str(t[2]))), dropped

def fit_comp(t, U, y, rng, starts=8):
    n = ncomp(t); best = None
    def res(q, fixed=None, qf=None):
        qq = q if fixed is None else np.where(fixed, qf, np.zeros(n))
        if fixed is not None: qq[~fixed] = q
        with np.errstate(all="ignore"): r = (model_comp(t, U, qq) - y) / np.abs(y)
        return np.where(np.isfinite(r), r, 1e3)
    for s in range(starts):
        q0 = rng.normal(0, 1, n); q0[0] = np.mean(y) if s == 0 else q0[0]
        if s % 2: q0[1 + OUTER[t[1]][0]] *= 0.3                     # small inner scale: keeps arcsin/arccos/log in domain
        try: r = least_squares(res, q0, max_nfev=300 * n)
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
    if best is None: return None, np.inf
    q = best.x.copy(); fixed = np.zeros(n, bool)
    for k in range(1, n):
        s = L.snap(q[k])
        if s != q[k]: q[k] = s; fixed[k] = True
    if fixed.any() and (~fixed).any():
        try:
            r2 = least_squares(lambda z: res(z, fixed, q), q[~fixed]); q[~fixed] = r2.x
        except Exception: pass
    with np.errstate(all="ignore"): err = np.max(np.abs(model_comp(t, U, q) / y - 1))
    return q, (err if np.isfinite(err) else np.inf)

def discover_v99(law, v, y, rng, redundant, t_budget=30.0):
    t0 = time.perf_counter(); orig = V.certificates
    V.certificates = certificates_v99
    try: res = V.discover_v98(law, v, y, rng, oracle=True, redundant=redundant, t_budget=t_budget)
    finally: V.certificates = orig
    res["model"] = None; res["stats"]["generated"] = 0; res["stats"]["generated_dropped"] = 0; res["stats"]["comp_fits"] = 0
    if res["found"] or res["status"] != "certified: missing operation": return res
    R = res["R"]; temps = []
    for c in res["certs"]:
        if c["kind"] != "non-separable": continue
        kept, dropped = generate(tuple(c["groups"]), res["relevant"], len(R.groups), np.random.default_rng(99))
        temps += kept; res["stats"]["generated"] += len(kept); res["stats"]["generated_dropped"] += dropped
    done = 0
    for t in temps:
        if time.perf_counter() - t0 > t_budget: break
        q, err = fit_comp(t, R.U, R.yr, rng); res["stats"]["comp_fits"] += 1; done += 1
        if err < 1e-9: res["found"] = (t, q, err); res["model"] = "comp"; break
    if res["found"]: res["status"] = "recovered-candidate"
    elif done == len(temps): res["status"] = "certified: missing operation, composition exhausted"
    else: res["status"] = "uncertified: out of time (composition)"
    return res

# ------------------------------------------------------------------ sets and runs
def fresh_set():
    paths = sorted(glob.glob(DATA + "/pmlb_feynman/feynman_*/metadata.yaml")); names = [p.split("/")[-2] for p in paths]
    _, dev_b, hold98 = V.law_sets(); used = set(dev_b) | set(hold98)
    rest = [i for i in range(len(names)) if i not in used]
    return paths, sorted(np.random.default_rng(99).choice(rest, 20, replace=False))

CERTIFIED = ["V96:relativistic velocity addition (stress case)", "feynman_I_30_5", "feynman_test_10", "feynman_test_18",
             "feynman_I_16_6", "feynman_test_7", "feynman_test_8"]

def run(arm, which, out, redundant):
    paths, fresh = fresh_set(); items = []
    if which == "fresh":
        for i in fresh: items.append(("PMLB:" + paths[i].split("/")[-2], B.make_law(B.load_law(paths[i]), True), 1000 + i))
    else:
        names = [p.split("/")[-2] for p in paths]
        for i, law in enumerate(L.LAWS):
            if "V96:" + law["name"] in CERTIFIED: items.append(("V96:" + law["name"], law, 100 + i))
        for n in CERTIFIED[1:]:
            i = names.index(n); items.append(("PMLB:" + n, B.make_law(B.load_law(paths[i]), True), 1000 + i))
    for name, law, s in items:
        rng = np.random.default_rng(s)
        with np.errstate(all="ignore"):                       # crash fix: domain warnings inside eval (I_26_2)
            v, y = L.sample(law, rng, 50, "train"); vt, yt = L.sample(law, rng, 200, "test")
        with np.errstate(all="ignore"): ok = np.isfinite(yt) & (np.abs(yt) > 0)
        scored = "extrapolation"
        if ok.sum() < 100:
            with np.errstate(all="ignore"): vt, yt = L.sample(law, rng, 200, "train")
            ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "in-range"
        vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
        t0 = time.perf_counter(); row = dict(law=name, arm=arm, scored=scored)
        try:
            if arm == "v98": res = V.discover_v98(law, v, y, np.random.default_rng(7), oracle=True, redundant=redundant)
            else: res = discover_v99(law, v, y, np.random.default_rng(7), redundant)
            row.update(status=res["status"], certificates=res["certs"], stats=res["stats"], queries=res["queries"])
            if res["found"]:
                t, q, err = res["found"]; R = res["R"]
                with np.errstate(all="ignore"):
                    pred = R.scale(vt) * (model_comp(t, R.pis(vt), q) if res.get("model") == "comp" else L.model(t, R.pis(vt), q))
                row.update(template=str(t), params=list(map(float, q)))
                row["extrap_err"] = float(np.nanmax(np.abs(pred / yt - 1))) if np.all(np.isfinite(pred)) else float("inf")
        except Exception as e:
            row["status"] = "error: " + str(e)[:150]
        row["recovered"] = bool(row.get("extrap_err", 1) < 1e-6)
        if row["status"] == "recovered-candidate" and not row["recovered"]: row["status"] = "wrong law (fits training, fails extrapolation)"
        row["seconds"] = round(time.perf_counter() - t0, 1)
        open(os.path.join(out, f"v99_{which}_{arm}.jsonl"), "a").write(json.dumps(row, default=float) + "\n")
        print(which, arm, f"{name:50s}", "OK" if row["recovered"] else "--", row["status"],
              {k: row["stats"].get(k) for k in ("fits", "generated", "generated_dropped", "comp_fits")} if "stats" in row else "", flush=True)

if __name__ == "__main__":
    arm, which, out = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
    redundant = set(json.load(open(DATA + "/operation_laws.json"))["redundant"])
    run(arm, which, out, redundant)
