"""Ablation after the frozen run: re-run the fresh laws whose seed-1 model used a library object, with an empty library."""
import sys, os, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import laws_v101 as Y
out = sys.argv[1]; rows = [json.loads(l) for l in open(os.path.join(out, "v101_fresh_v101_s1.jsonl"))]
target = {r["law"] for r in rows if r.get("library_used")}
for li, (name, law, s) in enumerate(Y.items_for("fresh")):
    if name not in target: continue
    rng = np.random.default_rng(s)
    with np.errstate(all="ignore"):
        v, y = Y.L.sample(law, rng, 50, "train"); vt, yt = Y.L.sample(law, rng, 200, "test"); ok = np.isfinite(yt) & (np.abs(yt) > 0)
    if ok.sum() < 100:
        with np.errstate(all="ignore"): vt, yt = Y.L.sample(law, rng, 200, "train")
        ok = np.isfinite(yt) & (np.abs(yt) > 0)
    vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
    res = Y.discover_v101(law, v, y, [], 1, li, vt)
    err = float(np.max(np.abs(res["predict"] / yt - 1))) if "predict" in res and np.all(np.isfinite(res["predict"])) else None
    row = dict(law=name, status=res["status"], recovered=bool(err is not None and err < 1e-6), model_str=Y.model_str(res["model"]) if "model" in res else None)
    open(os.path.join(out, "ablation_nolib_s1.json"), "a").write(json.dumps(row) + "\n"); print(row, flush=True)
