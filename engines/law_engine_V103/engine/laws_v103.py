"""
V103 · NAME: discovered objects are named by a relation they satisfy, built from exact data
(frozen before the new-law run; hash in FROZEN_SHA256.txt; the 12-law test set was fixed earlier, hash in NEWLAWS_SHA256.txt)

From NAMING_INVESTIGATION.md (the collaborator's proposal: name new objects as defined functions or operations). Over V102:

 BRIDGES: before the spline-and-pool route, build an exact LADDER (web net): y_{k+1} = f(a1, b_k) with b_k solving
   f(a0, b_k) = y_k, so the bridge phi advances by one constant per step. In a coordinate c (identity or one
   parameter-free map of the vocabulary: log, exp, cos, sin, x^2, x^-1, x^1/2, x^-2) look for an exact step law:
   shift c+t, scaling lambda*c or Moebius (a c + b)/(c c + d) (a bilinear null vector with a gap). The bridge is then
   DEFINED as the canonical coordinate of that one-parameter group: c, log|c - p|, log|(c - p)/(c - q)| (real fixed points
   p, q), 1/(c - p) (one fixed point) or atan((c - Re)/Im) (complex fixed points). It is verified like any bridge (lift on
   separate rectangles, return = monotone) and stored as a named object (spec kind "canon").
 PIECES (one-input nodes and Separate slices), when the cheap start of the pool fails:
   (i) a polynomial ODE relation P(t, g, g') = 0 (monomials t^i g^j g'^k, i,j <= 2, k <= 1) found as a null vector from exact
       oracle values and derivatives, on the sparsest support (2-4 monomials, lowest degree first), accepted only with a gap (smallest relative
       singular value < 1e-10, next > 1e-6) and exact on held-out oracle points; the piece is DEFINED as the solution through a measured
       point, evaluated by ODE integration (model type "ode"; it stops, and the engine abstains, at a singularity);
   (ii) the rest of the pool; (iii) the INVERSE named from the pool (model type "invname"), evaluated by branch-safe inversion.
When the certified profile is fully separable, Separate with naming runs before level-1 template fitting (level 1 spent
the whole budget on test_10's child). Objects named during a law are offered first when naming that law's own pieces (reification within the problem).
Everything else is V102. Budgets: wall cap 75 s per law for BOTH arms (shorter tests, as asked).
Usage: python -B laws_v103.py ARM SET OUT SEED      ARM v103 | v102ref ; SET new | dev
"""
import sys, os, json, time, glob, itertools
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/v102/code")
import laws_v102 as Z
Y, L, B, X, V = Z.Y, Z.L, Z.B, Z.X, Z.V
import newlaws as NL
Y.WALL = 75.0

COORD = {"id": lambda x: x, "log": lambda x: np.log(np.abs(x)), "exp": np.exp, "cos": np.cos, "sin": np.sin,
         "sq": lambda x: x ** 2, "inv": lambda x: 1.0 / x, "sqrt": lambda x: np.sqrt(np.abs(x)), "invsq": lambda x: x ** -2.0}

# ------------------------------------------------------------------ canonical coordinates (named bridges)
def canon_eval(spec, u):
    c = COORD[spec["coord"]](np.asarray(u, float)); p, q = spec.get("p", 0.0), spec.get("q", 0.0)
    with np.errstate(all="ignore"):
        f = spec["form"]
        if f == "shift": return c
        if f == "log": return np.log(np.abs(c - p))
        if f == "mob": return np.log(np.abs((c - p) / (c - q)))
        if f == "par": return 1.0 / (c - p)
        if f == "rot": return np.arctan((c - p) / q)
    raise ValueError(f)

def ladder(node, g, h, ratio, steps=60):
    b = int(np.argsort(node.y)[len(node.y) // 2]); base = node.row(b)
    def f(a, bb):
        p = base.copy(); p[g] = a; p[h] = bb; return Y.call(node, p)
    a0 = base[g]; a1 = a0 * ratio; bk = base[h]; y0 = f(a0, bk)
    if y0 is None: return np.array([])
    ys = [y0]
    for _ in range(steps):
        yn = f(a1, bk)
        if yn is None: break
        ys.append(yn)
        grid = bk * np.geomspace(0.6, 1.7, 31); vals = [f(a0, z) for z in grid]; roots = []
        for i in range(30):
            if vals[i] is not None and vals[i + 1] is not None and (vals[i] - yn) * (vals[i + 1] - yn) < 0:
                try: roots.append(brentq(lambda z: f(a0, z) - yn, grid[i], grid[i + 1], xtol=1e-15, rtol=1e-15))
                except Exception: pass
        if len(roots) != 1: break
        bk = roots[0]
    return np.array(ys)

def step_laws(cs):
    """Exact step laws on a ladder in coordinate values cs (fit on all but the last 2, check on the last 2)."""
    out = []
    if len(cs) < 8 or not np.all(np.isfinite(cs)): return out
    x, z = cs[:-1], cs[1:]; fx, fz, hx, hz = x[:-2], z[:-2], x[-2:], z[-2:]
    d = fz - fx; sc = np.max(np.abs(cs))
    if np.ptp(d) <= 1e-11 * sc and np.max(np.abs(hz - hx - d.mean())) <= 1e-10 * sc: out.append(dict(form="shift"))
    if np.all(fx != 0):
        r = fz / fx
        if np.ptp(r) <= 1e-11 * np.abs(r.mean()) and np.max(np.abs(hz / hx - r.mean())) <= 1e-10 * np.abs(r.mean()):
            out.append(dict(form="log", p=0.0))
    A = np.column_stack([np.ones_like(fx), fx, fz, fz * fx]); nrm = np.linalg.norm(A, axis=0); _, sv, Vt = np.linalg.svd(A / nrm)
    if sv[-1] / sv[0] < 1e-12 and sv[-2] / sv[0] > 1e-6:
        v = Vt[-1] / nrm; a, bb, cc, dd = -v[1], -v[0], v[3], v[2]
        chk = (a * hx + bb) / (cc * hx + dd)
        if np.max(np.abs(chk - hz)) <= 1e-9 * sc:
            if abs(cc) < 1e-12 * (abs(a) + abs(dd)):
                if abs(dd - a) > 1e-12 * abs(a): out.append(dict(form="log", p=float(bb / (dd - a))))
            else:
                disc = (dd - a) ** 2 + 4 * bb * cc; r0 = -(dd - a) / (2 * cc)
                if disc > 1e-14 * (dd - a) ** 2: s = np.sqrt(disc) / (2 * abs(cc)); out.append(dict(form="mob", p=float(r0 + s), q=float(r0 - s)))
                elif disc < -1e-14 * (dd - a) ** 2: out.append(dict(form="rot", p=float(r0), q=float(np.sqrt(-disc) / (2 * abs(cc)))))
                else: out.append(dict(form="par", p=float(r0)))
    return out

def named_bridges(self, node, g, h):
    """Yield (child, wrap) for bridges named as canonical coordinates of an exact ladder's step law."""
    rng = self.rng["bridge"]; Qv = Y.rect_values(node, g, h, rng, 10)
    if len(Qv) < 4: return
    for ratio in (1.06, 1.03):
        ys = ladder(node, g, h, ratio); self.b2.spend()
        self.note(op="ladder", pair=f"{g}-{h}", ratio=ratio, points=int(len(ys)))
        if len(ys) < 8: continue
        for cname, cf in COORD.items():
            with np.errstate(all="ignore"): cs = cf(ys)
            for law in step_laws(cs):
                spec = dict(k="canon", coord=cname, **law)
                A = canon_eval(spec, Qv.ravel()).reshape(Qv.shape)
                if not np.all(np.isfinite(A)) or np.max(np.abs(Y.rect_def(A))) > 1e-7: continue
                Yall = np.r_[Qv.ravel(), node.y, ys]; lo, hi = float(np.min(Yall)), float(np.max(Yall))
                vv = canon_eval(spec, np.linspace(lo, hi, 400)); dv = np.diff(vv)
                if not (np.all(np.isfinite(vv)) and (np.all(dv > 0) or np.all(dv < 0))): continue
                self.note(op="bridge NAMED from ladder", spec=Y.spec_str(spec), points=int(len(ys)))
                if not hasattr(self, "local_objs"): self.local_objs = []
                self.local_objs.append(dict(spec=spec, theta=[], found_in="named in this law"))   # usable at once by this law's pieces
                def oracle(v, node=node, spec=spec):
                    yy = Y.call(node, v)
                    return None if yy is None else float(canon_eval(spec, np.array([yy]))[0])
                child = Y.Node(oracle, node.U, canon_eval(spec, node.y), node.box, node.desc + "|named", node.inputs)
                if not np.all(np.isfinite(child.y)): continue
                yield child, (lambda mc, spec=spec, lo=lo, hi=hi: dict(type="tout", spec=spec, theta=[], ylo=lo, yhi=hi, child=mc))
        return

# ------------------------------------------------------------------ ODE-named pieces
MONS = [(i, j, k) for i in range(3) for j in range(3) for k in range(2)]
def ode_relation(t, g, d):
    ok = np.isfinite(t) & np.isfinite(g) & np.isfinite(d); t, g, d = t[ok], g[ok], d[ok]
    if len(t) < 14: return None
    cols = lambda S: np.column_stack([t ** i * g ** j * d ** k for i, j, k in S])
    def rel(S):
        A = cols(S); nrm = np.linalg.norm(A, axis=0)
        if np.any(nrm == 0): return 1.0, 1.0, None
        _, sv, Vt = np.linalg.svd(A / nrm); return sv[-1] / sv[0], (sv[-2] / sv[0] if len(sv) > 1 else 1.0), Vt[-1] / nrm
    best = None                                                    # sparsest relation: supports of 2-4 monomials, simplest first
    for size in (2, 3, 4):
        for S in itertools.combinations(MONS, size):
            if not any(k == 1 for _, _, k in S): continue
            r, r2, v = rel(list(S))
            if r < 1e-10 and r2 > 1e-6:
                deg = sum(i + j + k for i, j, k in S)
                if best is None or deg < best[0]: best = (deg, list(S), v)
        if best: break
    if best is None: return None
    _, S, v = best
    return dict(mons=[list(m) for m in S], coef=[float(c) for c in v])

def ode_rhs(rel):
    mons, coef = rel["mons"], rel["coef"]
    def f(t, g):
        A = sum(c * t ** i * g ** j for (i, j, k), c in zip(mons, coef) if k == 1)
        Bv = sum(c * t ** i * g ** j for (i, j, k), c in zip(mons, coef) if k == 0)
        return -Bv / A
    return f

def ode_eval(m, u):
    u = np.asarray(u, float); out = np.full(len(u), np.nan); f = ode_rhs(m)
    t0, g0 = m["t0"], m["g0"]
    for side in (u >= t0, u < t0):
        idx = np.where(side)[0]
        if not len(idx): continue
        order = idx[np.argsort(np.abs(u[idx] - t0))]; targets = u[order]
        if np.all(targets == t0): out[order] = g0; continue
        try:
            sol = solve_ivp(lambda t, y: [f(t, y[0])], (t0, targets[-1]), [g0], method="DOP853", rtol=1e-13, atol=1e-15,
                            t_eval=targets, dense_output=False)
            n = len(sol.t); out[order[:n]] = sol.y[0][:n]
        except Exception: pass
    return out

def name_piece(self, F, us, ys, library):
    """Pool prefix, then an ODE relation from exact oracle derivatives, then the rest of the pool, then the inverse."""
    pool = Y.pool(list(library) + getattr(self, "local_objs", [])); rng = self.rng["name"]   # objects named in this law come first
    def scan(specs, u, y, tol=1e-9):
        for spec in specs:
            if not self.b2.ok(): return None
            r = Y.vp_fit(spec, u, y, rng, self.b2)
            if r is not None and r[3] < tol and abs(r[1]) > 0:
                return dict(type="name", spec=spec, theta=[float(x) for x in r[0]], a=r[1], c=r[2], err=r[3], alts=[])
        return None
    m = scan(pool[:40], us, ys)
    if m: return m
    d = []
    for u in us:
        h = abs(u) * 1e-5; a, c = F(u + h), F(u - h); d.append((a - c) / (2 * h) if a is not None and c is not None else np.nan)
    rel = ode_relation(us, ys, np.array(d)); self.b2.spend()
    if rel:
        k0 = len(us) // 2; m = dict(type="ode", **rel, t0=float(us[k0]), g0=float(ys[k0]))
        hold = [(us[i] + us[i + 1]) / 2 for i in range(0, len(us) - 1, max(1, len(us) // 6))]
        hv = [(u, F(u)) for u in hold]; hv = [(u, v) for u, v in hv if v is not None]
        pr = ode_eval(m, np.array([u for u, _ in hv]))
        if len(hv) >= 3 and np.all(np.isfinite(pr)) and np.max(np.abs(pr / np.array([v for _, v in hv]) - 1)) < 1e-9:
            self.note(op="piece NAMED by ODE relation", relation=" + ".join(f"{c:.4g}*t^{i}g^{j}g'^{k}" for (i, j, k), c in zip(rel["mons"], rel["coef"])))
            return m
    m = scan(pool[40:], us, ys)
    if m: return m
    if np.all(np.diff(ys) > 0) or np.all(np.diff(ys) < 0):
        inv = scan(pool[:80], ys, us)
        if inv:
            self.note(op="piece NAMED by its inverse", spec=Y.spec_str(inv["spec"]))
            return dict(type="invname", spec=inv["spec"], theta=inv["theta"], a=inv["a"], c=inv["c"], ylo=float(np.min(ys)), yhi=float(np.max(ys)))
    return None

def slice_points(node, base, g):
    us, ys = [], []
    for r in np.geomspace(0.25, 4.0, 41):
        v = base.copy(); v[g] = base[g] * r
        if not (node.box[g][0] * 0.999 <= v[g] <= node.box[g][1] * 1.001): continue
        yy = Y.call(node, v)
        if yy is not None: us.append(v[g]); ys.append(yy)
    return np.array(us), np.array(ys)

def separate_v103(self, node, op, path):
    if op == "mul" and np.any(node.y == 0): return None
    bidx = int(np.argsort(node.y)[len(node.y) // 2]); base = node.row(bidx); s0 = Y.call(node, base)
    if s0 is None or s0 == 0: return None
    pieces = []
    for g in range(node.n):
        us, ys = slice_points(node, base, g)
        if len(us) < 10: self.note(at=path, op="separate: slice not measurable", g=g); return None
        def F(u, g=g):
            v = base.copy(); v[g] = u
            return Y.call(node, v) if node.box[g][0] * 0.98 <= u <= node.box[g][1] * 1.02 else None
        prim = name_piece(self, F, us, ys, self.library)
        if prim is None: self.note(at=path, op="separate: slice not named", g=g); return None
        pieces.append(prim)
    m = dict(type="sep", op=op, groups=list(range(node.n)), pieces=pieces, base=float(s0))
    return m if Y.joint_ok(node, m, self.rng["check"]) else None

def apply_v103():
    Z.apply_v102()
    _te, _ts, _tn = Y.eval_spec, Y.spec_str, Y.theta_n
    Y.eval_spec = lambda spec, th, u: canon_eval(spec, u) if spec["k"] == "canon" else _te(spec, th, u)
    Y.spec_str = lambda s: (f"NAMED[{s['form']} of {s['coord']}" + (f", p={s['p']:.6g}" if 'p' in s else "") + (f", q={s['q']:.6g}" if 'q' in s else "") + "]") if s["k"] == "canon" else _ts(s)
    Y.theta_n = lambda s: 0 if s["k"] == "canon" else _tn(s)
    _ev = Y.evaluate
    def evaluate(m, U):
        if m["type"] == "ode": return ode_eval(m, U[0])
        if m["type"] == "invname":
            s = (np.asarray(U[0], float) - m["c"]) / m["a"]
            return Y.invert(m["spec"], np.asarray(m["theta"]), s, m["ylo"], m["yhi"])
        return _ev(m, U)
    Y.evaluate = evaluate
    _ms = Y.model_str
    def model_str(m):
        if m["type"] == "ode": return "ODE[" + " + ".join(f"{c:.4g}t^{i}g^{j}g'^{k}" for (i, j, k), c in zip(m["mons"], m["coef"])) + f"; through ({m['t0']:.4g},{m['g0']:.4g})]"
        if m["type"] == "invname": return f"INVNAME[{Y.spec_str(m['spec'])}]"
        return _ms(m)
    Y.model_str = model_str
    _old_solve = Y.Solver.solve
    def solve(self, node, depth=0, path="top"):
        if node.n == 1 and len(node.y) >= 8 and self.b2.ok():
            keep = Y.relevant(node, self.rng["cert"])
            if keep:
                us = node.U[0]; order = np.argsort(us); us, ys = us[order], node.y[order]
                def F(u):
                    return Y.call(node, np.array([u])) if node.box[0][0] * 0.98 <= u <= node.box[0][1] * 1.02 else None
                m = name_piece(self, F, us, ys, self.library)
                return (m, "ok") if m else (None, "unknown: no name (pool, ODE relation, inverse)")
        return _old_solve(self, node, depth, path)
    Y.Solver.solve = solve
    Y.Solver.separate = separate_v103
    # when the certified profile is fully separable, Separate (with naming) runs BEFORE level-1 template fitting
    _prof = Y.profile
    def profile(node, rng):
        pr = _prof(node, rng); node._prof = pr; return pr
    Y.profile = profile
    _sep = separate_v103
    def separate_once(self, node, op, path):
        key = ("_sep_done", op)
        if getattr(node, "_sepcache", {}).get(op, "x") != "x": return node._sepcache[op]
        r = _sep(self, node, op, path); node._sepcache = getattr(node, "_sepcache", {}); node._sepcache[op] = r; return r
    Y.Solver.separate = separate_once
    _l1 = Y.Solver.level1
    def level1(self, node):
        pr = getattr(node, "_prof", None)
        if pr:
            for op in ("add", "mul"):
                if all(v == op for v in pr.values()):
                    m = self.separate(node, op, "separate-first")
                    if m: return m
        return _l1(self, node)
    Y.Solver.level1 = level1
    _old_gen = Y.Solver._bridge_gen
    def bridge_gen(self, node, g, h):
        yield from named_bridges(self, node, g, h)
        yield from _old_gen(self, node, g, h)
    Y.Solver._bridge_gen = bridge_gen
    _walk = Y.walk
    Y.level_of = (lambda f: (lambda m: f(m) + (" +NAME" if any(x["type"] in ("ode", "invname") or (x.get("spec", {}).get("k") == "canon") for x in _walk(m)) else "")))(Y.level_of)

# ------------------------------------------------------------------ sets and runs
def items_for(which):
    if which == "new": return [("NEW:" + l["name"], l, 5000 + i) for i, l in enumerate(NL.NEWLAWS)]
    if which == "dev":
        paths = {p.split("/")[-2]: p for p in glob.glob("/home/claude/pmlb/datasets/feynman_*/metadata.yaml")}; allp = sorted(paths.values())
        return [("PMLB:" + n, B.make_law(B.load_law(paths[n]), True), 1000 + allp.index(paths[n])) for n in
                ("feynman_I_16_6", "feynman_test_10", "feynman_II_35_21", "feynman_test_1")]
    raise ValueError(which)

def _run(arm, which, out, seed):
    items = items_for(which); library = []; tag = f"{which}_{arm}_s{seed}"
    for li, (name, law, s) in enumerate(items):
        rng = np.random.default_rng(s)
        with np.errstate(all="ignore"):
            v, y = L.sample(law, rng, 50, "train"); vt, yt = L.sample(law, rng, 200, "test"); ok = np.isfinite(yt) & (np.abs(yt) > 0)
        scored = "extrapolation"
        if ok.sum() < 100:
            with np.errstate(all="ignore"): vt, yt = L.sample(law, rng, 200, "train")
            ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "in-range"
        vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
        t0 = time.perf_counter(); row = dict(law=name, arm=arm, seed=seed, scored=scored)
        try:
            res = Z.discover_v102(law, v, y, library, seed, li, vt)
            row.update({k: res.get(k) for k in ("status", "log", "b1", "b2", "queries", "hit_wall", "hit_query_cap", "lost_information")})
            row["n_explanations"] = res.get("n_explanations", 0)
            if "model" in res:
                row["model"] = json.loads(json.dumps(res["model"], default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
                row["model_str"] = Y.model_str(res["model"]); row["level"] = Y.level_of(res["model"]); row["library_used"] = Y.lib_used(res["model"])
                row["inputs"] = res.get("inputs"); row["raw_names"] = res.get("raw_names")
            if "predict" in res:
                pred = res["predict"]
                row["extrap_err"] = float(np.max(np.abs(pred / yt - 1))) if np.all(np.isfinite(pred)) else float("inf")
                Y.lib_add(library, res["model"], name)
        except Exception as e:
            import traceback; row["status"] = "error: " + str(e)[:200]; row["trace"] = traceback.format_exc()[-800:]
        row["recovered"] = bool(row.get("extrap_err", 1) < 1e-6)
        if row["status"].endswith("recovered-candidate") or row["status"].endswith("raw variables"):
            if not row["recovered"]: row["status"] += " -> WRONG LAW (fits training, fails extrapolation)"
        row["seconds"] = round(time.perf_counter() - t0, 1)
        open(os.path.join(out, f"v103_{tag}.jsonl"), "a").write(json.dumps(row, default=str) + "\n")
        print(tag, f"{name:40s}", "OK" if row["recovered"] else "--", row["status"][:70], row.get("level", ""), (row.get("model_str") or "")[:110],
              f"| {row['seconds']}s", flush=True)

if __name__ == "__main__":
    arm, which, out, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    if arm == "v103": apply_v103()
    else: Z.apply_v102()
    _run(arm, which, out, seed)
