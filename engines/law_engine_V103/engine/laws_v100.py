"""
V100 · Levels of abstraction: bridges as objects, family-free certificates, rival explanations and a reusable library
(design written 13 December 2026; frozen before the fresh-set run, hash in FROZEN_SHA256.txt).

Built from the savepoint read-through (origins V26 §6 reification; V23 review (iii)-(v) bridges, anchors and the
four kinds of failure; DIRECTION_AT_V65; V27 "an entire next level cannot help"; V54 recursive higher-level operations;
V77 proposal "useful formula vs fit"; tensor-notes P2/P3/P7). Level 1 = V98/V99 engine. New:

 1. LOST-INFORMATION certificate (anchor rule, V23 (iii)/(v)). Move the raw variables along directions that keep every
    dimensionless group fixed; if y' = y/scale changes, the reduced description lost information. No operation on that
    description can succeed, so the engine returns to the raw variables (V96 log-power route) instead of searching.
 2. FAMILY-FREE LEVEL CERTIFICATE (Thomsen condition; classical). If y'(a,b) = F(g(a)+h(b)) with F injective, then
    y'(x1,w)=y'(z,v) and y'(z,u)=y'(x2,w) imply y'(x1,u)=y'(x2,v). One violated configuration (found with the oracle by
    root-finding) proves that NO change of variables of this kind separates the pair: the bridge level cannot help, and
    it is skipped (the V27 stop rule). Passing it is evidence (not proof) that a bridge exists.
 3. BRIDGES AS OBJECTS (reification; level 2). A bridge is an invertible output map phi with
      lift:   phi(y'(a,b)) = psi_a(a) + psi_b(b) + c      (checked on 24 fitting and 8 fresh rectangles)
      return: phi strictly monotone on the observed range, so y' = phi^-1(...) (inverted numerically).
    phi is CONSTRUCTED FROM THE WITNESS: the failing rectangles of the separability certificate are the equations phi must
    satisfy (fitted directly), not a filter applied after enumeration. phi ranges over the engine's own one-variable
    operations reified as maps: id or log of every one-group template (V96 grammar). psi_g are then found as ordinary
    one-variable problems on oracle slices, with library objects, V96 one-group templates and V99 compositions as candidates.
    JOINT check: the separately found pieces must fit jointly on training rows and on fresh oracle points (V23: separate
    lifts do not make a joint lift); joint failures are counted.
 4. RIVAL EXPLANATIONS (V77 proposal; P3). After any recovery the engine keeps scanning (<= 3 s) for other explanations
    that fit the same data. If any rival disagrees on the query inputs (inputs only; no labels), it ABSTAINS.
 5. LIBRARY (reuse; research question 2nd half). Every accepted map (phi, psi) and recovered composition is stored and
    offered FIRST on later laws (object reuse). Arm v100nolib empties it for every law (procedure reuse only).
 6. GRAMMAR FIX from V99: the (1+w)^b outer form keeps the sign of 1+w (it was |1+w|^b).
 7. STRUCTURAL PROFILE per law: pairwise additive / multiplicative / quasi-sum (Thomsen) / none, and the level reached.
Climbing rule: go above level 1 only on a certificate; uncertified failures are unchanged (V98). Every status says which
kind of failure: lost information / missing vocabulary / no bridge exists / cost (out of time) / inconclusive.
Usage: python -B laws_v100.py ARM SET OUT     ARM in v99 v100 v100nolib; SET in fresh exposed
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, json, time, glob, itertools, copy
import numpy as np
from scipy.optimize import least_squares, brentq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import laws_v99 as W
V, L, B = W.V, W.L, W.B

SIGNED_ONEP = (1, lambda w, q: np.sign(1 + w) * np.abs(1 + w) ** q[0])

# ------------------------------------------------------------------ helpers
def y_at(R, x):
    xx = {k: np.array([val]) for k, val in x.items()}
    with np.errstate(all="ignore"): yy = float(R.law["f"](xx)[0] / R.scale(xx)[0])
    R.queries += 1
    return yy if np.isfinite(yy) else None

def in_range(R, x): return all(R.ranges[k][0] <= x[k] <= R.ranges[k][1] for k in R.vary)

# ------------------------------------------------------------------ 1. lost information
def lost_information(R, rng):
    if not R.oracle or not R.vary: return None
    N = R.N if len(R.groups) else np.zeros((0, len(R.vary)))
    _, s, Vt = np.linalg.svd(np.vstack([N, np.zeros((1, len(R.vary)))]))
    rank = int(np.sum(s > 1e-9)); null = Vt[rank:]
    if len(null) == 0: return None
    moved = changed = 0
    for b in rng.choice(len(R.yr), min(8, len(R.yr)), replace=False):
        d = null.T @ rng.normal(size=len(null)); d /= np.linalg.norm(d)
        for t in (0.05, -0.05, 0.12):
            x = {k: R.v[k][b] for k in R.names}
            for k, dk in zip(R.vary, d): x[k] = x[k] * np.exp(t * dk)
            if not in_range(R, x): continue
            yy = y_at(R, x)
            if yy is None: continue
            moved += 1; changed += abs(yy / R.yr[b] - 1) > 1e-8
    if moved >= 4 and changed >= 2:
        return dict(kind="lost information", tests=moved, changed=changed,
                    meaning="y' varies on a fibre of the reduced description; no operation on it can recover the law")
    return None

# ------------------------------------------------------------------ 2. Thomsen (quasi-sum) certificate
def thomsen(R, g1, g2, rng, tests=6):
    def f(b, x, y): return R.at(b, {g1: x, g2: y})
    def solve_y(b, x_fixed, target, y0):
        grid = y0 * np.geomspace(0.4, 2.5, 25); vals = []
        for y in grid:
            v = f(b, x_fixed, y); vals.append(None if v is None else v - target)
        roots = []
        for k in range(len(grid) - 1):
            if vals[k] is not None and vals[k + 1] is not None and vals[k] * vals[k + 1] < 0:
                try: roots.append(brentq(lambda y: f(b, x_fixed, y) - target, grid[k], grid[k + 1], xtol=1e-15, rtol=1e-15, maxiter=200))
                except Exception: pass
        return roots[0] if len(roots) == 1 else None          # ambiguous or none: skip
    done = viol = 0; worst = 0.0
    for b in rng.choice(len(R.yr), min(20, len(R.yr)), replace=False):
        if done >= tests: break
        x1, y1 = R.U[g1][b], R.U[g2][b]
        for fx2, fx3 in ((1.08, 1.17), (0.93, 0.86), (1.12, 0.9)):
            x2, x3 = x1 * fx2, x1 * fx3
            v21, v31 = f(b, x2, y1), f(b, x3, y1)
            if v21 is None or v31 is None: continue
            try:
                y2 = solve_y(b, x1, v21, y1); y3 = solve_y(b, x1, v31, y1)
            except Exception: continue
            if y2 is None or y3 is None: continue
            a, c = f(b, x2, y3), f(b, x3, y2)
            if a is None or c is None: continue
            done += 1; rel = abs(a - c) / max(abs(a), abs(c), 1e-300); worst = max(worst, rel)
            if rel > 1e-6: viol += 1
            break
    if done < 3: return dict(kind="thomsen inconclusive", groups=[g1, g2], tests=done)
    if viol: return dict(kind="no bridge (Thomsen violated)", groups=[g1, g2], tests=done, violations=viol, worst=worst,
                         meaning="no monotone output map makes these two groups additive: the bridge level cannot help")
    return dict(kind="quasi-sum consistent (Thomsen holds)", groups=[g1, g2], tests=done, worst=worst)

# ------------------------------------------------------------------ 3. bridges
def phi_candidates(library):
    out = []
    for i, obj in enumerate(library):
        if obj["role"] in ("phi", "psi"): out.append(("lib", i))
    for t in L.templates(1):
        if t[0] == "const": continue
        for o in ("id", "log"): out.append(("fam", o, t))
    return out

def n_phi(c, library):
    if c[0] == "lib": return 1                                          # one exponent: phi_lib(y^p)
    t = c[2]; return L.nparams(t) - (1 if t[0] == "mul" else 1)          # lead coefficient fixed to 1

def eval_map(obj, x):
    """Evaluate a stored map object at x (array)."""
    with np.errstate(all="ignore"):
        if obj["form"] == "fam":
            o, t, p = obj["out"], obj["t"], obj["p"]; w = L.model(t, [x], np.r_[1.0, p])
            return w if o == "id" else np.log(np.abs(w))
        if obj["form"] == "tmpl": return L.model(obj["t"], [x], obj["q"])
        if obj["form"] == "comp": return W.model_comp(obj["t"], [x], obj["q"])
        if obj["form"] == "libpow": return eval_map(obj["base"], np.abs(x) ** obj["p"]) * obj["c"]

def phi_eval(c, p, y, library):
    with np.errstate(all="ignore"):
        if c[0] == "lib": return eval_map(library[c[1]], np.abs(y) ** p[0])
        o, t = c[1], c[2]; w = L.model(t, [y], np.r_[1.0, p])
        return w if o == "id" else np.log(np.abs(w))

def as_object(c, p, library):
    if c[0] == "lib": return dict(form="libpow", base=library[c[1]], p=float(p[0]), c=1.0)
    return dict(form="fam", out=c[1], t=c[2], p=[float(x) for x in p])

def rectangles(R, g1, g2, rng, n):
    Q = []
    for _ in range(n * 4):
        if len(Q) >= n: break
        b = rng.integers(len(R.yr)); c = rng.integers(len(R.yr))
        a1, c1 = R.U[g1][b], R.U[g1][c]; b2, d2 = R.U[g2][b], R.U[g2][c]
        if abs(a1 / c1 - 1) < 1e-3 or abs(b2 / d2 - 1) < 1e-3: continue
        vals = [R.at(b, {g1: a1, g2: b2}), R.at(b, {g1: c1, g2: d2}), R.at(b, {g1: a1, g2: d2}), R.at(b, {g1: c1, g2: b2})]
        if any(v is None for v in vals): continue
        Q.append(vals)
    return np.array(Q)

def rect_resid(A):
    """Rectangle defect normalised by the rectangle's own variation (scale- and steepness-free; pre-freeze dev fix)."""
    den = np.abs(A[:, 0] - A[:, 2]) + np.abs(A[:, 1] - A[:, 3]) + np.abs(A[:, 0] - A[:, 3]) + np.abs(A[:, 1] - A[:, 2])
    with np.errstate(all="ignore"):
        r = (A[:, 0] + A[:, 1] - A[:, 2] - A[:, 3]) / np.where(den > 0, den, 1e-300)
        flat = den <= 1e-10 * (np.max(np.abs(A), axis=1) + 1e-300)          # degenerate (constant) map: not a bridge
    return np.where(flat, 1e3, r)

def fit_phi(c, Qf, Yall, rng, library, starts=4):
    n = n_phi(c, library)
    def res(p):
        ph = phi_eval(c, p, Yall, library); sd = np.std(ph)
        A = phi_eval(c, p, Qf.ravel(), library).reshape(Qf.shape); r = rect_resid(A)
        if not sd > 0: r = np.full(len(Qf), 1e3)
        return np.where(np.isfinite(r), r, 1e3)
    best = None
    for s in range(starts):
        p0 = rng.normal(0, 1, n) if s else np.ones(n)
        try: r = least_squares(res, p0, max_nfev=120 * max(n, 1))
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
    if best is None: return None, np.inf
    p = best.x.copy(); ps = np.array([L.snap(x) for x in p])
    if np.max(np.abs(res(ps))) <= max(np.max(np.abs(res(p))), 1e-12) * 10: p = ps
    return p, float(np.max(np.abs(res(p))))

def monotone(c, p, Yall, library):
    g = np.linspace(np.min(Yall), np.max(Yall), 400); v = phi_eval(c, p, g, library)
    if not np.all(np.isfinite(v)): return False
    d = np.diff(v); sd = np.std(v)
    return sd > 1e-12 * (np.max(np.abs(v)) + 1e-300) and (np.all(d > 0) or np.all(d < 0))

def psi_candidates(library):
    out = [("cur",)]                                   # the bridge just built, reified as a map on the inputs (pre-freeze dev fix)
    out += [("lib", i) for i, o in enumerate(library) if o["role"] in ("phi", "psi")]
    out += [("tmpl", t) for t in L.templates(1) if t[0] != "const"]
    singles = sorted({t for t in L.templates(1) if t[0] != "const"}, key=lambda t: (L.nparams(t), str(t)))
    out += [("comp", ("comp", o, inner, ())) for inner in singles for o in W.OUTER]
    head = [c for c in out if c[0] in ("cur", "lib")]; rest = [c for c in out if c[0] not in ("cur", "lib")]
    return head + sorted(rest, key=lambda c: psi_n(c))                 # cheapest first across kinds (pre-freeze dev fix)

CUR = {}
def psi_model(c, u, q, library):
    with np.errstate(all="ignore"):
        if c[0] == "cur": return q[0] * phi_eval(CUR["c"], CUR["p"], np.abs(u) ** q[1], library)
        if c[0] == "fix": return q[0] * phi_eval(c[1], c[2], np.abs(u) ** q[1], library)
        if c[0] == "lib": return q[0] * eval_map(library[c[1]], np.abs(u) ** q[1])
        if c[0] == "tmpl": return L.model(c[1], [u], q)
        return W.model_comp(c[1], [u], q)

def psi_n(c):
    if c[0] in ("lib", "cur"): return 2
    if c[0] == "tmpl": return L.nparams(c[1])
    return W.ncomp(c[1])

def fit_slice(c, u, s, rng, library, starts=4):
    n = psi_n(c); mid = len(u) // 2; ds = s - s[mid]; scale = np.max(np.abs(ds)) or 1.0
    def res(q):
        m = psi_model(c, u, q, library); r = ((m - m[mid]) - ds) / scale
        return np.where(np.isfinite(r), r, 1e3)
    best = None
    for k in range(starts):
        q0 = rng.normal(0, 1, n)
        if k == 0: q0[:] = 1.0
        try: r = least_squares(res, q0, max_nfev=120 * n)
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
        if best.cost < 1e-24: break
    if best is None: return None, np.inf
    q = best.x.copy(); fixed = np.zeros(n, bool)
    for k in range(1, n):
        sn = L.snap(q[k])
        if sn != q[k]: q[k] = sn; fixed[k] = True
    if fixed.any() and (~fixed).any():
        def res2(z):
            qq = q.copy(); qq[~fixed] = z; return res(qq)
        try: q[~fixed] = least_squares(res2, q[~fixed]).x
        except Exception: pass
    return q, float(np.max(np.abs(res(q))))

def invert(c, p, svals, ylo, yhi, library):
    f = lambda y: float(phi_eval(c, p, np.array([y]), library)[0])
    out = np.full(len(svals), np.nan); span = yhi - ylo
    flo, fhi = f(ylo), f(yhi); inc = fhi > flo
    for i, s in enumerate(svals):
        a, b = ylo, yhi
        for k in range(60):
            fa, fb = f(a), f(b)
            if not (np.isfinite(fa) and np.isfinite(fb)): break
            if (fa - s) * (fb - s) <= 0:
                try: out[i] = brentq(lambda y: f(y) - s, a, b, xtol=1e-15, rtol=1e-15, maxiter=300)
                except Exception: pass
                break
            step = span * 1e-3 * 2 ** k                      # small geometric steps: never jump across a pole (pre-freeze dev fix)
            if (s > max(fa, fb)) == inc: a, b = b, b + step
            else: a, b = a - step, a
    return out

def bridge_stage(R, pair, relevant, rng, library, t_end, stats):
    """Level 2: construct phi from the witness rectangles, solve psi slices, check jointly. Returns (model or None)."""
    g1, g2 = pair
    Qf = rectangles(R, g1, g2, rng, 24); Qv = rectangles(R, g1, g2, rng, 8)
    if len(Qf) < 12 or len(Qv) < 4: stats["bridge_note"] = "too few rectangles in range"; return None
    Yall = np.r_[Qf.ravel(), Qv.ravel(), R.yr]
    for c in phi_candidates(library):
        if time.perf_counter() > t_end: stats["bridge_note"] = "out of time"; return None
        p, err = fit_phi(c, Qf, Yall, rng, library); stats["phi_fits"] += 1
        if p is None or err > 1e-7: continue
        A = phi_eval(c, p, Qv.ravel(), library).reshape(Qv.shape)
        if not np.all(np.isfinite(A)) or np.max(np.abs(rect_resid(A))) > 1e-7: stats["lift_rejected"] += 1; continue
        if not monotone(c, p, Yall, library): stats["return_rejected"] += 1; continue
        model = solve_psis(R, c, p, relevant, rng, library, t_end, stats)
        if model is not None: return model
    stats["bridge_note"] = stats.get("bridge_note", "phi family exhausted")
    return None

def solve_psis(R, c, p, relevant, rng, library, t_end, stats):
    b0 = int(np.argsort(R.yr)[len(R.yr) // 2]); psis = {}; CUR["c"], CUR["p"] = c, p
    stats.setdefault("phi_passed", []).append(f"{c[1] if c[0]=='fam' else 'lib'}({c[2] if c[0]=='fam' else c[1]}) p={[round(float(x),4) for x in p]}")
    for g in relevant:
        lo, hi = np.min(R.U[g]), np.max(R.U[g]); us, ss = [], []
        for u in np.geomspace(lo, hi, 25) if lo > 0 else np.linspace(lo, hi, 25):
            yy = R.at(b0, {g: u})
            if yy is not None: us.append(u); ss.append(float(phi_eval(c, p, np.array([yy]), library)[0]))
        us, ss = np.array(us), np.array(ss)
        if len(us) < 10 or not np.all(np.isfinite(ss)): return None
        if np.ptp(ss) < 1e-12 * (np.max(np.abs(ss)) + 1e-300): psis[g] = (("const",), [0.0]); continue
        got = None
        for pc in psi_candidates(library):
            if time.perf_counter() > t_end: return None
            q, err = fit_slice(pc, us, ss, rng, library); stats["psi_fits"] += 1
            if q is not None and err < 1e-9: got = ((("fix", c, p) if pc[0] == "cur" else pc), q); break
        if got is None: return None
        psis[g] = got
    def s_hat(U_, C):
        tot = np.full(len(U_[0]), C, float)
        for g, (pc, q) in psis.items():
            if pc[0] != "const": tot = tot + psi_model(pc, np.asarray(U_[g], float), q, library)
        return tot
    s_tr = phi_eval(c, p, R.yr, library); C = float(np.median(s_tr - s_hat(R.U, 0.0)))
    ylo, yhi = float(np.min(R.yr)), float(np.max(R.yr))
    pred = invert(c, p, s_hat(R.U, C), ylo, yhi, library)
    err = np.max(np.abs(pred / R.yr - 1)) if np.all(np.isfinite(pred)) else np.inf
    stats.setdefault("joint_train_err", []).append(float(err))
    if not err < 1e-9: stats["joint_rejected"] += 1; return None
    # joint compatibility on fresh oracle points (V23: separate lifts do not make a joint lift)
    fresh = 0; bad = 0
    for _ in range(30):
        if fresh >= 8: break
        b = rng.integers(len(R.yr)); tg = {g: rng.uniform(np.min(R.U[g]), np.max(R.U[g])) for g in relevant}
        yy = R.at(b, tg)
        if yy is None: continue
        Ux = [np.array([R.U[g][b]]) for g in range(len(R.U))]
        for g, val in tg.items(): Ux[g] = np.array([val])
        py = invert(c, p, s_hat(Ux, C), ylo, yhi, library)[0]; fresh += 1
        bad += not (np.isfinite(py) and abs(py / yy - 1) < 1e-8)
    if fresh < 4 or bad: stats["joint_rejected"] += 1; return None
    return dict(kind="bridge", phi=(c, p), psis=psis, C=C, ylo=ylo, yhi=yhi, train_err=float(err),
                predict=lambda Ux, _c=c, _p=p, _C=C: invert(_c, _p, s_hat(Ux, _C), ylo, yhi, library))

# ------------------------------------------------------------------ 4. rivals
def predictions_disagree(preds, tol=1e-6):
    base = preds[0]
    for p in preds[1:]:
        if np.any(~np.isfinite(p) != ~np.isfinite(base)): return True
        ok = np.isfinite(p) & np.isfinite(base)
        if np.any(np.abs(p[ok] / base[ok] - 1) > tol): return True
    return False

# ------------------------------------------------------------------ the engine
def discover_v100(law, v, y, rng, redundant, library, vq, t_budget=30.0):
    t_budget = float(os.environ.get("V100_BUDGET", t_budget))
    t0 = time.perf_counter(); W.OUTER["onep"] = SIGNED_ONEP
    stats = dict(fits=0, generated=0, comp_fits=0, phi_fits=0, psi_fits=0, lift_rejected=0, return_rejected=0, joint_rejected=0,
                 rivals_checked=0, library_size=len(library))
    R = V.Reduced(law, v, y, True); profile = {}
    li = lost_information(R, rng)
    if li:
        res = L.discover(law, v, y, np.random.default_rng(7), use_quotient=False, t_budget=max(1.0, t_budget - (time.perf_counter() - t0)))
        out = dict(level="raw variables (after lost-information certificate)", certs=[li], stats=stats, queries=R.queries, profile=profile)
        if res["template"] is not None:
            out.update(status="recovered-candidate", predict=lambda vt, res=res: res["scale"](vt) * L.model(res["template"], res["pis"](vt), res["q"]),
                       template=str(res["template"]), params=list(map(float, res["q"])))
        else: out["status"] = "certified: lost information; raw-variable search failed"
        return out
    # level 1 (V98 + V99 pairwise certificates)
    orig = V.certificates; V.certificates = W.certificates_v99
    try: r1 = V.discover_v98(law, v, y, rng, oracle=True, redundant=redundant, t_budget=t_budget)
    finally: V.certificates = orig
    q_first = R.queries; R = r1["R"]; R.queries += q_first; stats["fits"] = r1["stats"]["fits"]; certs = r1["certs"]; relevant = r1["relevant"]
    nonsep = [tuple(c["groups"]) for c in certs if c["kind"] == "non-separable"]
    for c in certs:
        if c["kind"] == "non-separable": profile[str(c["groups"])] = "neither additive nor multiplicative"
    found = []
    def rival_scan_level1(t_found):
        temps = [t for t in L.templates(len(R.groups)) if str(t) not in redundant or len(R.groups) != 1]
        temps = [t for t in temps if not V.eliminated(t, certs, relevant)]
        k = [str(t) for t in temps].index(str(t_found)); tend = time.perf_counter() + 3.0
        for t in temps[k + 1:]:
            if time.perf_counter() > tend: break
            if t[0] != "const" and not R.U: continue
            q, err = L.fit(t, R.U, R.yr, rng); stats["rivals_checked"] += 1
            if err < 1e-9: found.append(("level 1", t, q, lambda Ux, t=t, q=q: L.model(t, Ux, q)))
    if r1["found"]:
        t, q, _ = r1["found"]; found.append(("level 1", t, q, lambda Ux, t=t, q=q: L.model(t, Ux, q))); rival_scan_level1(t)
        return finish(found, R, certs, stats, profile, vq, "level 1")
    if r1["status"] != "certified: missing operation":
        return dict(status=r1["status"], certs=certs, stats=stats, queries=R.queries, profile=profile, level="level 1", R=R)
    # level 2: is a bridge possible at all? (Thomsen) then construct it from the witness
    t_end_bridge = t0 + min(t_budget, (time.perf_counter() - t0) + 14.0 * t_budget / 30.0)   # raised below when Thomsen passes
    bridge_ok = []
    for pr in nonsep:
        th = thomsen(R, pr[0], pr[1], rng); certs.append(th); profile[str(list(pr))] = th["kind"]
        if not th["kind"].startswith("no bridge"): bridge_ok.append(pr)
    level = "level 2 (bridge)"
    if bridge_ok and len(bridge_ok) == len(nonsep):
        if any(c["kind"].startswith("quasi-sum") for c in certs): t_end_bridge = t0 + min(t_budget, (time.perf_counter() - t0) + 22.0 * t_budget / 30.0)
        m = bridge_stage(R, bridge_ok[0], relevant, rng, library, t_end_bridge, stats)
        if m is not None:
            found.append(("level 2 (bridge)", m, None, m["predict"]))
            # rivals: one more bridge attempt with a different random rectangle set, and a short composition scan
            tend = time.perf_counter() + 3.0; m2 = bridge_stage(R, bridge_ok[0], relevant, np.random.default_rng(1234), [], tend, stats)
            stats["rivals_checked"] += 1
            if m2 is not None: found.append(("level 2 (bridge, rival)", m2, None, m2["predict"]))
            return finish(found, R, certs, stats, profile, vq, level, library_add=[m])
    # composition (V99), library compositions first
    temps = []
    for pr in nonsep:
        kept, dropped = W.generate(pr, relevant, len(R.groups), np.random.default_rng(99))
        lib_first = [t for t in kept if any(o["role"] == "comp" and o["sig"] == sig(t) for o in library)]
        temps += lib_first + [t for t in kept if t not in lib_first]; stats["generated"] += len(kept)
    done = 0; t_comp = None
    for t in temps:
        if time.perf_counter() - t0 > t_budget: break
        q, err = W.fit_comp(t, R.U, R.yr, rng); stats["comp_fits"] += 1; done += 1
        if err < 1e-9: t_comp = (t, q); stats["library_comp_used"] = t in lib_first; break
    if t_comp:
        t, q = t_comp; found.append(("level 1.5 (composition)", t, q, lambda Ux, t=t, q=q: W.model_comp(t, Ux, q)))
        k = temps.index(t); tend = time.perf_counter() + 3.0
        for t2 in temps[k + 1:]:
            if time.perf_counter() > tend: break
            q2, e2 = W.fit_comp(t2, R.U, R.yr, rng); stats["rivals_checked"] += 1
            if e2 < 1e-9: found.append(("level 1.5 (composition, rival)", t2, q2, lambda Ux, t=t2, q=q2: W.model_comp(t, Ux, q)))
        return finish(found, R, certs, stats, profile, vq, "level 1.5 (composition)", library_add=[("comp", t)])
    nobr = any(c["kind"].startswith("no bridge") for c in certs)
    if done == len(temps): st = "certified: missing operation; composition exhausted" + ("; no bridge exists (Thomsen)" if nobr else "")
    else: st = "uncertified: out of time (composition)" + ("; no bridge exists (Thomsen)" if nobr else "; bridge not found")
    return dict(status=st, certs=certs, stats=stats, queries=R.queries, profile=profile, level="unresolved", R=R)

def sig(t): return (t[1], tuple(f for f, _ in t[2][1:]), t[2][0])

def finish(found, R, certs, stats, profile, vq, level, library_add=()):
    preds = []
    for name, a, b, pf in found:
        with np.errstate(all="ignore"): Ux = R.pis(vq); preds.append(R.scale(vq) * np.asarray(pf(Ux), float))
    out = dict(certs=certs, stats=stats, queries=R.queries, profile=profile, level=level, R=R, n_explanations=len(found))
    if len(found) > 1 and predictions_disagree(preds):
        out["status"] = "abstain: rival explanations disagree on the query inputs"; return out
    name, a, b, pf = found[0]
    out.update(status="recovered-candidate", predict=lambda vt, pf=pf: R.scale(vt) * np.asarray(pf(R.pis(vt)), float),
               template=str(a) if name != "level 2 (bridge)" else describe_bridge(a), params=list(map(float, b)) if b is not None else [],
               library_add=list(library_add), level=name)
    return out

def describe_bridge(m):
    (c, p) = m["phi"]
    ph = ("lib%d" % c[1]) if c[0] == "lib" else f"{c[1]}({c[2]})"
    ps = {g: (str(pc[1]) if pc[0] in ("tmpl", "comp") else ("lib%d" % pc[1] if pc[0] == "lib" else ("phi itself" if pc[0] == "fix" else "const"))) for g, (pc, q) in m["psis"].items()}
    return f"phi={ph} p={[round(float(x), 6) for x in p]} ; phi(y') = C + " + " + ".join(f"psi_{g}[{s}]" for g, s in ps.items())

def library_store(library, out, law_name):
    for item in out.get("library_add", []):
        if isinstance(item, tuple) and item[0] == "comp":
            library.append(dict(role="comp", sig=sig(item[1]), found_in=law_name, uses=[]))
        elif isinstance(item, dict) and item.get("kind") == "bridge":
            c, p = item["phi"]; R_lib = None
            obj = as_object(c, p, library); obj.update(role="phi", found_in=law_name, uses=[]); library.append(obj)
            for g, (pc, q) in item["psis"].items():
                if pc[0] == "tmpl": library.append(dict(form="tmpl", t=pc[1], q=[float(x) for x in q], role="psi", found_in=law_name, uses=[]))
                elif pc[0] == "comp": library.append(dict(form="comp", t=pc[1], q=[float(x) for x in q], role="psi", found_in=law_name, uses=[]))

def library_uses(out, library):
    """Which library objects did the accepted model use? (object reuse)"""
    used = set(); tmpl = out.get("template", "")
    for i in range(len(library)):
        if f"lib{i}" in tmpl: used.add(i)
    return sorted(used)

# ------------------------------------------------------------------ sets
def fresh_set():
    paths = sorted(glob.glob(DATA + "/pmlb_feynman/feynman_*/metadata.yaml")); names = [p.split("/")[-2] for p in paths]
    _, dev_b, hold98 = V.law_sets(); _, fresh99 = W.fresh_set(); used = set(dev_b) | set(hold98) | set(fresh99)
    rest = [i for i in range(len(names)) if i not in used]
    return paths, sorted(np.random.default_rng(100).choice(rest, 20, replace=False))

EXPOSED = ["V96:relativistic velocity addition (stress case)", "feynman_I_16_6", "feynman_test_10", "feynman_test_8", "feynman_test_15",
           "feynman_I_15_3t", "feynman_I_8_14", "feynman_test_19", "feynman_III_9_52", "feynman_II_11_27"]

def controls():
    """Lost-information controls: two laws with one unit deliberately mislabelled, and the same two laws correct."""
    out = []
    for name, var, units in (("pendulum period", "g", L.U(L=2, T=-2)), ("spring-mass period", "k", L.U(M=1, T=-1))):
        law = [l for l in L.LAWS if l["name"] == name][0]
        out.append(("CONTROL-correct:" + name, law, 300 + len(out)))
        bad = dict(law); bad["vars"] = dict(law["vars"]); spec = list(bad["vars"][var]); spec[0] = units; bad["vars"][var] = tuple(spec)
        bad["name"] = name + " (units of " + var + " mislabelled)"; out.append(("CONTROL-lossy:" + bad["name"], bad, 300 + len(out)))
    return out

def items_for(which):
    paths, fresh = fresh_set(); names = [p.split("/")[-2] for p in paths]; items = []
    if which == "fresh":
        for i in fresh: items.append(("PMLB:" + names[i], B.make_law(B.load_law(paths[i]), True), 1000 + i))
    else:
        for i, law in enumerate(L.LAWS):
            if "V96:" + law["name"] in EXPOSED: items.append(("V96:" + law["name"], law, 100 + i))
        for n in EXPOSED[1:]:
            i = names.index(n); items.append(("PMLB:" + n, B.make_law(B.load_law(paths[i]), True), 1000 + i))
        items += controls()
    return items

def run(arm, which, out, redundant):
    items = items_for(which); lib_path = os.path.join(out, f"library_{which}_{arm}.json"); library = []
    for name, law, s in items:
        rng = np.random.default_rng(s)
        with np.errstate(all="ignore"):
            v, y = L.sample(law, rng, 50, "train"); vt, yt = L.sample(law, rng, 200, "test")
        with np.errstate(all="ignore"): ok = np.isfinite(yt) & (np.abs(yt) > 0)
        scored = "extrapolation"
        if ok.sum() < 100:
            with np.errstate(all="ignore"): vt, yt = L.sample(law, rng, 200, "train")
            ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "in-range"
        vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
        t0 = time.perf_counter(); row = dict(law=name, arm=arm, scored=scored)
        try:
            if arm == "v99":
                res = W.discover_v99(law, v, y, np.random.default_rng(7), redundant)
                row.update(status=res["status"], certificates=res["certs"], stats=res["stats"], queries=res["queries"])
                if res["found"]:
                    t, q, err = res["found"]; R = res["R"]
                    with np.errstate(all="ignore"):
                        pred = R.scale(vt) * (W.model_comp(t, R.pis(vt), q) if res.get("model") == "comp" else L.model(t, R.pis(vt), q))
                    row.update(template=str(t), params=list(map(float, q)))
                    row["extrap_err"] = float(np.max(np.abs(pred / yt - 1))) if np.all(np.isfinite(pred)) else float("inf")
            else:
                lib = library if arm == "v100" else []
                res = discover_v100(law, v, y, np.random.default_rng(7), redundant, lib, vt)
                row.update(status=res["status"], certificates=res["certs"], stats=res["stats"], queries=res["queries"],
                           profile=res["profile"], level=res.get("level"), n_explanations=res.get("n_explanations", 0))
                if "predict" in res:
                    with np.errstate(all="ignore"): pred = np.asarray(res["predict"](vt), float)
                    row.update(template=res.get("template"), params=res.get("params", []))
                    row["extrap_err"] = float(np.max(np.abs(pred / yt - 1))) if np.all(np.isfinite(pred)) else float("inf")
                    if arm == "v100":
                        used = library_uses(res, library); row["library_used"] = used
                        if res["stats"].get("library_comp_used"):
                            row["library_comp_used"] = True
                            for o in library:
                                if o["role"] == "comp" and str(o["sig"][0]) in str(res.get("template")): o["uses"].append(name)
                        for i in used: library[i]["uses"].append(name)
                        if row["extrap_err"] < 1e-6: library_store(library, res, name)
        except Exception as e:
            import traceback; row["status"] = "error: " + str(e)[:150]; row["trace"] = traceback.format_exc()[-600:]
        row["recovered"] = bool(row.get("extrap_err", 1) < 1e-6)
        if row["status"] == "recovered-candidate" and not row["recovered"]: row["status"] = "wrong law (fits training, fails extrapolation)"
        row["seconds"] = round(time.perf_counter() - t0, 1)
        open(os.path.join(out, f"v100_{which}_{arm}{os.environ.get('V100_TAG', '')}.jsonl"), "a").write(json.dumps(row, default=str) + "\n")
        print(which, arm, f"{name:62s}", "OK" if row["recovered"] else "--", row["status"], row.get("level", ""),
              {k: row["stats"].get(k) for k in ("phi_fits", "psi_fits", "comp_fits", "rivals_checked")} if "stats" in row else "", flush=True)
    if arm == "v100":
        json.dump([{k: v for k, v in o.items() if k != "base"} for o in library], open(lib_path, "w"), indent=1, default=str)

if __name__ == "__main__":
    arm, which, out = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
    redundant = set(json.load(open(DATA + "/operation_laws.json"))["redundant"])
    run(arm, which, out, redundant)
