"""Development checks on exposed/development laws only (never the seed-101 fresh set)."""
import sys, os, json, time, glob, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import laws_v101 as Y
L, B, X = Y.L, Y.B, Y.X
paths = {p.split('/')[-2]: p for p in glob.glob('/home/claude/pmlb/datasets/feynman_*/metadata.yaml')}
want = sys.argv[1].split(",")
items = []
for w in want:
    if w.startswith("V96:"):
        law = [l for l in L.LAWS if l["name"].startswith(w[4:])][0]; items.append(("V96:" + law["name"], law, 100 + L.LAWS.index(law)))
    elif w.startswith("CONTROL"):
        items += [it for it in X.controls() if it[0].startswith(w)]
    else:
        allp = sorted(paths.values()); i = allp.index(paths[w]); items.append(("PMLB:" + w, B.make_law(B.load_law(paths[w]), True), 1000 + i))
library = []
for li, (name, law, s) in enumerate(items):
    rng = np.random.default_rng(s)
    with np.errstate(all="ignore"):
        v, y = L.sample(law, rng, 50, "train"); vt, yt = L.sample(law, rng, 200, "test"); ok = np.isfinite(yt) & (np.abs(yt) > 0)
    if ok.sum() < 100:
        with np.errstate(all="ignore"): vt, yt = L.sample(law, rng, 200, "train")
        ok = np.isfinite(yt) & (np.abs(yt) > 0)
    vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
    t0 = time.perf_counter(); res = Y.discover_v101(law, v, y, library, 1, li, vt)
    err = float(np.max(np.abs(res["predict"] / yt - 1))) if "predict" in res and np.all(np.isfinite(res["predict"])) else None
    if err is not None and err < 1e-6: Y.lib_add(library, res["model"], name)
    print(f"{name:50s} | {res['status'][:80]} | {Y.model_str(res['model'])[:150] if 'model' in res else ''} | err {err} | units {res['b1']},{res['b2']} q {res['queries']} | {time.perf_counter()-t0:.1f}s", flush=True)
    if len(sys.argv) > 2: [print("    ", e) for e in res["log"][:40]]
