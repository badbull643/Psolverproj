"""
V96b · Law discovery, made honest (frozen 13 December 2026 before any run).
Laws: 20 drawn at random (numpy seed 96) from the 119 Feynman datasets in PMLB (metadata: formula, ranges, units).
Engine: the V96 engine UNCHANGED (same grammar, 8 starts, snapping), imported from V96.
Every law gets one irrelevant extra input 'z' (a length, m^1, range [1, 5]).
Conditions: A clean + units; B 1% Gaussian relative noise on y + units; C clean, no units (V96 'no quotient' path).
Data: 50 training rows in the published ranges; 200 test rows with every varying input in [hi, 2*hi - lo] (extrapolation);
non-finite test rows dropped; if fewer than 100 remain the law is scored on 200 held-out rows inside the range instead (marked).
Recovered: clean -> max relative error < 1e-6; noisy -> max relative error to the TRUE law < 1e-2.
Noisy stopping rule (the only new setting): accept the first composition whose training max relative error < 0.05.
Comparison: polynomial regression (degree <= 3) in each condition. Usage: python -B laws_v96b.py A|B|C OUT
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, re, json, time, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import laws_v96 as L

BASE = ["kg", "m", "s", "T", "V"]
NS = dict(exp=np.exp, sqrt=np.sqrt, pi=np.pi, sin=np.sin, cos=np.cos, tan=np.tan, tanh=np.tanh, sinh=np.sinh, cosh=np.cosh,
          arcsin=np.arcsin, arccos=np.arccos, arctan=np.arctan, log=np.log, ln=np.log, asin=np.arcsin, acos=np.arccos, atan=np.arctan)

def units(desc):
    u = np.zeros(len(BASE))
    for b, e in re.findall(r"\b(kg|m|s|T|V)\^\(?(-?\d+)\)?", desc): u[BASE.index(b)] += int(e)
    return u

def load_law(path):
    txt = open(path).read(); name = os.path.basename(os.path.dirname(path))
    block = txt.split("description: |", 1)[1].split("source:", 1)[0]
    formula = next(l.strip() for l in block.splitlines() if "=" in l and " in [" not in l)
    ranges = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r"^\s*(\w+) in \[([-\d.eE]+),\s*([-\d.eE]+)\]", block, re.M)}
    tdesc = re.search(r"target:\s*\n\s*type: \w+\s*\n\s*description: (.*)", txt).group(1)
    feats = re.findall(r"- name: (\w+)\s*\n\s*type: \w+\s*\n\s*description: (.*)", txt)
    lhs, rhs = [s.strip() for s in formula.split("=", 1)]
    return dict(name=name, formula=formula, rhs=rhs, y_units=units(tdesc), feats=[(n, units(d)) for n, d in feats], ranges=ranges)

def make_law(spec, with_units):
    vars_ = {}
    for n, u in spec["feats"]:
        lo, hi = spec["ranges"][n]; vars_[n] = (u if with_units else np.zeros(len(BASE)), (lo, hi), (hi, 2 * hi - lo))
    vars_["z"] = (units("m^1") if with_units else np.zeros(len(BASE)), (1.0, 5.0), (5.0, 9.0))
    f = lambda v: eval(spec["rhs"], {"__builtins__": {}}, dict(NS, **{k: v[k] for k, _ in spec["feats"]}))
    return dict(name=spec["name"], y=spec["y_units"] if with_units else np.zeros(len(BASE)), vars=vars_, f=f)

if __name__ == "__main__":
    cond, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    paths = sorted(glob.glob(DATA + "/pmlb_feynman/feynman_*/metadata.yaml"))
    pick = sorted(np.random.default_rng(96).choice(len(paths), 20, replace=False))
    json.dump([paths[i].split("/")[-2] for i in pick], open(os.path.join(out, "selection.json"), "w"))
    for i in pick:
        spec = load_law(paths[i]); law = make_law(spec, with_units=(cond != "C"))
        rng = np.random.default_rng(1000 + i); v, y = L.sample(law, rng, 50, "train")
        if cond == "B": y = y * (1 + 0.01 * rng.normal(size=len(y)))
        vt, yt = L.sample(law, rng, 200, "test"); ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "extrapolation"
        if ok.sum() < 100:
            vt, yt = L.sample(law, rng, 200, "train"); ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "in-range"
        vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
        row = dict(law=spec["name"], formula=spec["formula"], condition=cond, scored=scored, n_test=int(ok.sum()))
        tol_ok = 1e-6 if cond != "B" else 1e-2
        if cond == "B":                                            # noisy stopping rule
            orig = L.fit
            def L_fit(t, U_, yy, r, starts=8, _o=orig):
                q, err = _o(t, U_, yy, r, starts); return q, (0.0 if err < 0.05 else err)
            L.fit = L_fit
        t0 = time.perf_counter()
        try:
            res = L.discover(law, v, y, np.random.default_rng(7), use_quotient=(cond != "C"), t_budget=20.0)
        except Exception as e:
            res = dict(template=None, trace=[dict(op="error", msg=str(e)[:200])])
        if cond == "B": L.fit = orig
        if res["template"] is not None:
            pred = res["scale"](vt) * L.model(res["template"], res["pis"](vt), res["q"]); ext = float(np.max(np.abs(pred / yt - 1)))
            row["engine"] = dict(template=str(res["template"]), params=[float(x) for x in res["q"]], extrap_err=ext, recovered=bool(ext < tol_ok))
        else: row["engine"] = dict(template=None, recovered=False, note=res["trace"][-1])
        row["engine"]["seconds"] = round(time.perf_counter() - t0, 1)
        try:
            pred, tr = L.poly_baseline(law, v, y, vt); ext = float(np.max(np.abs(pred / yt - 1))); row["polynomial"] = dict(extrap_err=ext, recovered=bool(ext < tol_ok))
        except Exception as e: row["polynomial"] = dict(recovered=False, note=str(e)[:100])
        open(os.path.join(out, f"v96b_{cond}.jsonl"), "a").write(json.dumps(row, default=float) + "\n")
        print(cond, f"{spec['name']:22s}", f"{spec['formula'][:55]:55s}", "engine", "OK" if row["engine"]["recovered"] else "--",
              "poly", "OK" if row["polynomial"]["recovered"] else "--", scored, flush=True)
