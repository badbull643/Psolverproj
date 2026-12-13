"""
V102 · Three fixes to V101, each a listed defect (frozen before the fresh run; hash in FROZEN_SHA256.txt)

 1. SIGN-PRESERVING FACTOR. The grammar's factor (1 + k|u|^p)^a used |1 + k|u|^p|; past a pole it flipped sign and produced
    both V101 wrong laws (II_11_28, II_11_27). It becomes sign(1 + k|u|^p) * |1 + k|u|^p|^a everywhere: level 1, the naming
    pool, bridges and the library. (One grammar, so no rival can disagree with the flaw; it must be removed at the source.)
 2. NAMING GROWS BY THE SAME VERBS. V101's naming pool was fixed (templates, reverse maps, library, library o template). When it
    fails, V102 generates names by applying Combine to pairs of one-factor maps (product, ratio, sum with a free coefficient),
    optionally under log: e.g. log|cos/sin| (test_10) or log|(1+u)/(1-u)| (I_16_6). Generated names are appended after the
    fixed pool, so they are used only where the pool fails, and verified exactly like any other name.
 3. QUERY BUDGET. V101 spent up to 741k oracle queries on one law. V102 stops a law at 60,000 queries
    (status "unknown: query budget").
Development fixes before the freeze (logged in FROZEN_SHA256.txt): (a) inversion only along the monotone branch connected to
the data, abstaining on query inputs beyond it; (b) [withdrawn, see FROZEN_SHA256.txt]; (c) generated names
also start from the grammar's simple values (+-1); (e) so do names containing the sign-preserving factor.
Everything else is V101 unchanged (worklist solver, generated transformations, numeric bridges, rivals, library, determinism).
Test: the 19 Feynman laws never used in V96-V101 (all that remain), V102 with two engine seeds and V101 unchanged (seed 1) on
the same laws; development checks on exposed laws only.     Usage: python -B laws_v102.py ARM SET OUT SEED  (ARM v102 | v101ref)
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, json, time, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import laws_v101 as Y
L, B, X, V, W = Y.L, Y.B, Y.X, Y.V, Y.W
QUERY_CAP = 60000
_orig = dict(onep=L.FACTORS["onep"], eval_spec=Y.eval_spec, theta_n=Y.theta_n, pool=Y.pool, spec_str=Y.spec_str)
SF = [("mul", (f, 0)) for f in ("pow", "onep", "exp", "sin", "cos")]

def comb_specs():
    out = []
    for i, a in enumerate(SF):
        for j, b in enumerate(SF):
            for op in ("mul", "div", "add"):
                if op in ("mul", "add") and j < i: continue
                for o in ("id", "log"): out.append(dict(k="comb", op=op, out=o, a=a, b=b))
    return out

def apply_v102():
    def onep_signed(u, q):
        w = 1 + q[0] * np.abs(u) ** q[1]; return np.sign(w) * np.abs(w) ** q[2]
    L.FACTORS["onep"] = (3, onep_signed)
    def theta_n(spec):
        if spec["k"] == "comb":
            return (L.nparams(Y.tup(spec["a"])) - 1) + (L.nparams(Y.tup(spec["b"])) - 1) + (1 if spec["op"] == "add" else 0)
        return _orig["theta_n"](spec)
    def eval_spec(spec, th, u):
        if spec["k"] != "comb": return _orig["eval_spec"](spec, th, u)
        a, b = Y.tup(spec["a"]), Y.tup(spec["b"]); na = L.nparams(a) - 1; nb = L.nparams(b) - 1; th = np.asarray(th, float)
        u = np.asarray(u, float)
        with np.errstate(all="ignore"):
            A = L.model(a, [u], np.r_[1.0, th[:na]]); Bv = L.model(b, [u], np.r_[1.0, th[na:na + nb]])
            w = A * Bv if spec["op"] == "mul" else (A / Bv if spec["op"] == "div" else A + th[na + nb] * Bv)
            return w if spec["out"] == "id" else np.log(np.abs(w))
    def pool(library):
        return _orig["pool"](library) + sorted(comb_specs(), key=lambda s: theta_n(s))
    def spec_str(s):
        if s["k"] == "comb": return f"{s['out']}({Y.tup(s['a'])} {s['op']} {Y.tup(s['b'])})"
        return _orig["spec_str"](s)
    Y.theta_n, Y.eval_spec, Y.pool, Y.spec_str = theta_n, eval_spec, pool, spec_str

    # (dev fix a) return obligation: invert only along the branch connected to the data; stop at a turn or a pole
    def invert(spec, th, s, ylo, yhi):
        f = lambda z: float(Y.eval_spec(spec, th, np.array([z]))[0])
        out = np.full(len(s), np.nan); span = (yhi - ylo) or 1.0
        try: inc = f(yhi) > f(ylo)
        except Exception: return out
        for i, si in enumerate(s):
            if not np.isfinite(si): continue
            a, b = ylo, yhi
            for k in range(80):
                fa, fb = f(a), f(b)
                if not (np.isfinite(fa) and np.isfinite(fb)) or (fb > fa) != inc: break      # left the monotone branch
                if (fa - si) * (fb - si) <= 0:
                    try: out[i] = Y.brentq(lambda z: f(z) - si, a, b, xtol=1e-15, rtol=1e-15, maxiter=300)
                    except Exception: pass
                    break
                step = span * 1e-3 * 2 ** k
                if (si > max(fa, fb)) == inc: a, b = b, b + step
                else: a, b = a - step, a
        return out
    Y.invert = invert
    # (dev fix c) generated names start from the grammar's simple values as well as random points
    _vp = Y.vp_fit
    def vp_fit(spec, u, y, rng, budget, starts=2):
        if spec["k"] != "comb" and "onep" not in json.dumps(spec, default=str): return _vp(spec, u, y, rng, budget, starts)
        if spec["k"] != "comb":                               # (dev fix e) sign-preserving factor: also start from +-1 values
            r0 = _vp(spec, u, y, rng, budget, starts); n = theta_n(spec)
            if r0 is not None and r0[3] < 1e-12: return r0
            best = r0
            for th0 in (np.r_[np.ones(n // 2), -np.ones(n - n // 2)], -np.ones(n)):
                r = _vp_one(spec, u, y, th0, budget)
                if r is not None and (best is None or r[3] < best[3]): best = r
            return best
        n = theta_n(spec); best = None
        for th0 in (np.ones(n), np.r_[np.ones(n // 2), -np.ones(n - n // 2)], -np.ones(n), rng.normal(0, 1, n)):
            r = _vp_one(spec, u, y, th0, budget)
            if r is not None and (best is None or r[3] < best[3]): best = r
            if best is not None and best[3] < 1e-12: break
        return best
    def _vp_one(spec, u, y, th0, budget):
        scale = max(np.ptp(y), 1e-12 * np.max(np.abs(y)) + 1e-300)
        def lin(th):
            m = eval_spec(spec, th, u)
            if not np.all(np.isfinite(m)) or np.ptp(m) == 0: return None
            A = np.column_stack([m, np.ones_like(m)]); sol, *_ = np.linalg.lstsq(A, y, rcond=None); return sol, A @ sol
        def res(th):
            r = lin(th); return np.full(len(y), 1e3) if r is None else (r[1] - y) / scale
        budget.spend()
        try: th = Y.least_squares(res, th0, max_nfev=80 * len(th0)).x
        except Exception: return None
        ths = np.array([L.snap(x) for x in th])
        if np.max(np.abs(res(ths))) <= max(np.max(np.abs(res(th))), 1e-13) * 10: th = ths
        r = lin(th)
        return None if r is None else (th, float(r[0][0]), float(r[0][1]), float(np.max(np.abs(res(th)))))
    Y.vp_fit = vp_fit
    Y.Solver._bridge_gen = _bridge_gen_v102

def _bridge_gen_v102(self, node, g, h):
    """V101's bridge generator, using the patched pool and fits (dev fix b was withdrawn: limiting the scan stopped it before the
    right name when the first name failed downstream; the rival re-solve already has its own small budget)."""
    rng = self.rng["bridge"]; Q = Y.rect_values(node, g, h, rng, 30); Qv = Y.rect_values(node, g, h, rng, 8)
    if len(Q) < 15 or len(Qv) < 4: return
    Yv = np.r_[Q.ravel(), Qv.ravel(), node.y]; lo, hi = float(np.min(Yv)), float(np.max(Yv))
    if not hi > lo: return
    best = None
    for nk in (11, 21):
        kn = np.quantile(Yv, np.linspace(0, 1, nk)); t = np.r_[[lo] * 3, kn, [hi] * 3]
        Bm_ = lambda z, t=t: Y.BSpline.design_matrix(np.clip(z, lo, hi), t, 3).toarray()
        M = Bm_(Q[:, 0]) + Bm_(Q[:, 1]) - Bm_(Q[:, 2]) - Bm_(Q[:, 3])
        nb = M.shape[1]; Qo, _ = np.linalg.qr(np.c_[np.ones(nb), np.eye(nb)[:, :nb - 1]]); P = Qo[:, 1:]
        _, sv, Vt = np.linalg.svd(M @ P); q_ = sv[-1] / sv[0]
        if best is None or q_ < best[0]: best = (q_, Bm_, P @ Vt[-1])
    quality, Bm, cvec = best
    self.note(op="numeric bridge", pair=f"{g}-{h}", quality=float(quality))
    if quality > 2e-2: return
    grid = np.linspace(lo, hi, 80); phi_num = Bm(grid) @ cvec; since = None
    for i, spec in enumerate(Y.pool(self.library)):
        if not self.b2.ok(): return
        r = Y.vp_fit(spec, grid, phi_num, rng, self.b2, starts=2)
        if r is None or r[3] > 1e-2: continue
        th = self.refine_on_rects(spec, r[0], Q)
        if th is None: continue
        A = Y.eval_spec(spec, th, Qv.ravel()).reshape(Qv.shape)
        if not np.all(np.isfinite(A)) or np.max(np.abs(Y.rect_def(A))) > 1e-7: continue
        gy = np.linspace(lo, hi, 400); vv = Y.eval_spec(spec, th, gy); d = np.diff(vv)
        if not (np.all(np.isfinite(vv)) and (np.all(d > 0) or np.all(d < 0))): continue
        self.note(op="bridge named", spec=Y.spec_str(spec), theta=[float(x) for x in th]); since = i if since is None else since
        def oracle(v, node=node, spec=spec, th=th):
            yy = Y.call(node, v)
            return None if yy is None else float(Y.eval_spec(spec, th, np.array([yy]))[0])
        child = Y.Node(oracle, node.U, Y.eval_spec(spec, th, node.y), node.box, node.desc + "|tout", node.inputs)
        if not np.all(np.isfinite(child.y)): continue
        wrap = lambda mc, spec=spec, th=th: dict(type="tout", spec=spec, theta=[float(x) for x in th], ylo=lo, yhi=hi, child=mc)
        yield child, wrap

class QBudget(Y.Budget):
    def __init__(self, units, wall, qfun):
        super().__init__(units, wall); self.qfun, self.hit_q = qfun, False
    def ok(self):
        if self.qfun() > QUERY_CAP: self.hit_q = True; return False
        return super().ok()

def discover_v102(law, v, y, library, seed, law_index, vq):
    ss = np.random.SeedSequence([seed, law_index]); kids = ss.spawn(7)
    rngs = dict(zip(("cert", "fit", "name", "bridge", "check", "lost", "rival"), [np.random.default_rng(k) for k in kids]))
    R = V.Reduced(law, v, y, True); box = {}
    b1 = Y.Budget(Y.LEVEL1_UNITS, Y.WALL); b2 = QBudget(Y.HIGHER_UNITS, Y.WALL, lambda: box["b"].queries + R.queries); box["b"] = b2; log = []
    li = X.lost_information(R, rngs["lost"])
    if li:
        node, names = Y.make_raw_top(law, v, y, b2); scale_fn = lambda vt: np.ones(len(next(iter(vt.values()))))
        inputs_fn = lambda vt: [vt[k] for k in names]; log.append(dict(op="lost information certificate", info=li))
    else:
        node = Y.make_top(R, b2, rngs["cert"]); scale_fn = R.scale; inputs_fn = R.pis
    S = Y.Solver(rngs, library, b1, b2, log)
    m, why = S.solve(node)
    out = dict(log=log, b1=b1.used, b2=b2.used, queries=b2.queries + R.queries, hit_wall=b1.hit_wall or b2.hit_wall,
               hit_query_cap=b2.hit_q, lost_information=bool(li))
    if m is None:
        if b2.hit_q and why.startswith("unknown: budget"): why = "unknown: query budget"
        out["status"] = ("certified: lost information; " if li else "") + why; return out
    preds = []
    with np.errstate(all="ignore"): preds.append(scale_fn(vq) * Y.evaluate(m, inputs_fn(vq)))
    if not np.all(np.isfinite(preds[0])):
        out["status"] = "abstain: some query inputs lie beyond the invertible branch of a bridge (return obligation)"; out["model"] = m; return out
    rivals = Y.variants(m)
    if S.first_decision is not None:
        box2 = {}
        S2 = Y.Solver(rngs, library, Y.Budget(Y.LEVEL1_UNITS, 30.0), QBudget(200, 30.0, lambda: box2["b"].queries + R.queries), [])
        box2["b"] = S2.b2; S2.exclude = {S.first_decision}
        m2, _ = S2.solve(node)
        if m2 is not None: rivals.append(m2)
    with np.errstate(all="ignore"):
        for r in rivals:
            if Y.joint_ok(node, r, rngs["rival"]): preds.append(scale_fn(vq) * Y.evaluate(r, inputs_fn(vq)))
    out["n_explanations"] = len(preds)
    if len(preds) > 1 and X.predictions_disagree(preds):
        out["status"] = "abstain: rival explanations disagree on the query inputs"; out["model"] = m; return out
    out.update(status=("certified: lost information; recovered on raw variables" if li else "recovered-candidate"), model=m,
               predict=preds[0], inputs="raw" if li else "groups", raw_names=(names if li else None))
    return out

def fresh_set():
    paths, fresh101, rest = Y.fresh_set()
    return paths, [i for i in rest if i not in set(fresh101)]

DEV = ["PMLB:feynman_II_11_27", "PMLB:feynman_II_11_28", "PMLB:feynman_test_10", "PMLB:feynman_I_16_6",
       "V96:relativistic velocity addition (stress case)", "PMLB:feynman_I_32_17", "PMLB:feynman_II_24_17"]
def items_for(which):
    paths, fresh = fresh_set(); names = [p.split("/")[-2] for p in paths]
    if which == "fresh": return [("PMLB:" + names[i], B.make_law(B.load_law(paths[i]), True), 1000 + i) for i in fresh]
    if which == "dev":
        out = []
        for d in DEV:
            if d.startswith("V96:"): law = [l for l in L.LAWS if l["name"] == d[4:]][0]; out.append((d, law, 100 + L.LAWS.index(law)))
            else: i = names.index(d[5:]); out.append((d, B.make_law(B.load_law(paths[i]), True), 1000 + i))
        return out
    raise ValueError(which)

def run(arm, which, out, seed):
    if arm == "v102": apply_v102()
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
            res = (discover_v102 if arm == "v102" else Y.discover_v101)(law, v, y, library, seed, li, vt)
            row.update({k: res.get(k) for k in ("status", "log", "b1", "b2", "queries", "hit_wall", "hit_query_cap", "lost_information")})
            row["n_explanations"] = res.get("n_explanations", 0)
            if "model" in res:
                row["model"] = json.loads(json.dumps(res["model"], default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
                row["model_str"] = Y.model_str(res["model"]); row["level"] = Y.level_of(res["model"]); row["library_used"] = Y.lib_used(res["model"])
                row["inputs"] = res.get("inputs"); row["raw_names"] = res.get("raw_names")
                row["uses_generated_name"] = any(x.get("spec", {}).get("k") == "comb" for x in Y.walk(res["model"]))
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
        open(os.path.join(out, f"v102_{tag}.jsonl"), "a").write(json.dumps(row, default=str) + "\n")
        print(tag, f"{name:52s}", "OK" if row["recovered"] else "--", row["status"][:80], row.get("level", ""), (row.get("model_str") or "")[:110],
              "| q", row.get("queries"), f"{row['seconds']}s", flush=True)
    json.dump(library, open(os.path.join(out, f"library_{tag}.json"), "w"), indent=1, default=str)

if __name__ == "__main__":
    arm, which, out, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    run(arm, which, out, seed)
