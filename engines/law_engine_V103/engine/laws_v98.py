"""
V98 · Certified elimination, and the framework applied to its own operations (frozen 13 December 2026 before any run).

Two ideas from the uploaded save point (V65 direction, V76 interval theorem, V57/V58):
  (1) a CERTIFIED failure rules out whole families of operations; an UNCERTIFIED failure (a search that did not converge)
      must never eliminate - it escalates effort instead;
  (2) apply the framework to its own operation space: discover containments between formula shapes ("laws of the
      operations") once, drop redundant shapes, and let certificates propagate along containment.

Engine = V96 grammar and fitting, plus:
  certificates (each with its reason):
    irrelevant group : varying one dimensionless group alone leaves y' unchanged at 5 base points  -> group dropped
    non-separable    : with two relevant groups, y'(a,b)y'(c,d) != y'(a,d)y'(c,b) and the additive analogue fails
                       -> every product/sum shape is eliminated; missing operation named: a non-separable combination
    sign change      : y' changes sign -> shapes built only from positive factors (power, exp, (1+k u^a)^b) eliminated
    non-monotone     : (one relevant group) -> constant, c*u^a and c*exp(k u^a) eliminated
  escalation of uncertified failures: after one pass, re-fit the 5 best-scoring surviving shapes with 64 starts, then
    the 2 best with 256 starts.
  self-application: shape T is redundant if three random instances of T are fitted exactly by a simpler shape S
    (computed once, before any law; cost reported; a numerical containment, not a proof).
Access model: the engine may request y at chosen inputs inside the TRAINING ranges (counted; 'oracle' arm). The
'data-only' arm uses only the 50 training rows (no irrelevance/separability tests).
Arms (30 s per law): V96 engine unchanged; V98 with oracle; V98 data-only.
Laws: development = V96's 12 + V96b's 20 (exposed); holdout = 20 drawn at random (seed 98) from the remaining PMLB
Feynman laws. Distractor variable and extrapolation scoring exactly as V96b. Usage: python -B laws_v98.py ARM SET OUT
"""
import os as _os
DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data").replace("\\", "/")
import sys, os, json, time, glob, itertools
import numpy as np
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import laws_v96b as B
L = B.L

# ------------------------------------------------------------------ framework applied to its own operations
def discover_redundant(rng, time_cap=240.0):
    t0 = time.perf_counter(); T1 = L.templates(1); u = np.linspace(0.5, 2.0, 40); redundant, laws = set(), []
    def cost(t): return L.nparams(t)
    for t in T1:
        if time.perf_counter() - t0 > time_cap: break
        if t[0] == "const": continue
        simpler = [s for s in T1 if cost(s) < cost(t)]
        for s in simpler:
            ok = True
            for k in range(3):
                q = rng.uniform(-1.5, 1.5, L.nparams(t)); q[0] = rng.uniform(0.5, 2)
                y = L.model(t, [u], q)
                if not np.all(np.isfinite(y)) or np.any(np.abs(y) < 1e-6) or np.ptp(y) < 1e-6 * np.max(np.abs(y)): ok = False; break
                _, err = L.fit(s, [u], y, rng, starts=16)
                if not err < 1e-9: ok = False; break
            if ok: redundant.add(str(t)); laws.append((str(t), str(s))); break
    return redundant, laws, round(time.perf_counter() - t0, 1)

# ------------------------------------------------------------------ oracle on the reduced problem
class Reduced:
    def __init__(self, law, v, y, oracle):
        self.law, self.oracle, self.queries = law, oracle, 0
        self.p, self.groups, self.scale, self.pis = L.dimensional(law, v)
        self.names = list(law["vars"]); self.vary = [k for k in self.names if len(law["vars"][k]) == 3]
        self.v, self.yr, self.U = v, y / self.scale(v), self.pis(v)
        self.N = np.array([[g[self.names.index(k)] for k in self.vary] for g in self.groups], float) if self.groups else np.zeros((0, len(self.vary)))
        self.ranges = {k: self.law["vars"][k][1] for k in self.vary}
    def at(self, base_idx, targets):
        """y' at a point whose dimensionless groups equal targets (dict group -> value), others as at base row; None if outside."""
        x = {k: self.v[k][base_idx] for k in self.names}; lp = np.array([np.log(u[base_idx]) for u in self.U])
        tl = lp.copy()
        for g, val in targets.items(): tl[g] = np.log(val)
        d = np.linalg.lstsq(self.N, tl - lp, rcond=None)[0]
        for k, dk in zip(self.vary, d): x[k] = x[k] * np.exp(dk)
        if any(not (self.ranges[k][0] <= x[k] <= self.ranges[k][1]) for k in self.vary): return None
        xx = {k: np.array([val]) for k, val in x.items()}
        with np.errstate(all="ignore"): yy = float(self.law["f"](xx)[0] / self.scale(xx)[0])
        self.queries += 1
        return yy if np.isfinite(yy) else None

def certificates(R, rng):
    certs, relevant = [], list(range(len(R.groups)))
    if R.oracle:
        for g in list(relevant):
            moved = 0; same = 0
            for b in rng.choice(len(R.yr), 8, replace=False):
                for fac in (0.8, 1.25):
                    yy = R.at(b, {g: R.U[g][b] * fac})
                    if yy is None: continue
                    moved += 1; same += abs(yy / R.yr[b] - 1) < 1e-10
            if moved >= 5 and same == moved: relevant.remove(g); certs.append(dict(kind="irrelevant group", group=g, tests=moved))
        if len(relevant) == 2:
            g1, g2 = relevant; mul_ok = add_ok = True; tested = 0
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
                                  missing="an operation combining two groups non-separably (e.g. merge groups, or transform then add)"))
    if len(relevant) == 1 or not R.oracle:
        g = relevant[0] if relevant else None
        if g is not None or len(R.U) == 1:
            g = g if g is not None else 0; order = np.argsort(R.U[g]); ys = R.yr[order]
            if np.min(ys) < 0 < np.max(ys): certs.append(dict(kind="sign change"))
            dif = np.diff(ys); dif = dif[np.abs(dif) > 1e-12 * np.max(np.abs(ys))]
            if len(dif) and np.min(dif) < 0 < np.max(dif) and (not R.oracle or len(relevant) == 1): certs.append(dict(kind="non-monotone", group=g))
    return certs, relevant

POS = {"pow", "exp", "onep"}
def eliminated(t, certs, relevant):
    for c in certs:
        if c["kind"] == "non-separable": return "non-separable"
        if c["kind"] == "sign change" and (t[0] == "const" or (t[0] == "mul" and all(f in POS for f, _ in t[1:]))): return "sign change"
        if c["kind"] == "non-monotone" and (t[0] == "const" or (t[0] == "mul" and len(t) == 2 and t[1][0] in ("pow", "exp"))): return "non-monotone"
    if t[0] != "const" and any(g not in relevant for _, g in t[1:]): return "irrelevant group"
    return None

def discover_v98(law, v, y, rng, oracle, redundant, t_budget=30.0, first_pass=1.0):
    # first_pass < 1: exploratory variant after V98 - stop the first pass at that fraction of the budget so escalation runs
    t0 = time.perf_counter(); R = Reduced(law, v, y, oracle); certs, relevant = certificates(R, rng)
    temps = [t for t in L.templates(len(R.groups)) if str(t) not in redundant or len(R.groups) != 1]
    stats = dict(templates=len(temps), eliminated={}, fits=0, escalations=0)
    survivors = []
    for t in temps:
        why = eliminated(t, certs, relevant)
        if why: stats["eliminated"][why] = stats["eliminated"].get(why, 0) + 1; continue
        survivors.append(t)
    found = None; scores = []
    for t in survivors:
        if time.perf_counter() - t0 > first_pass * t_budget: break
        if t[0] != "const" and not R.U: continue
        q, err = L.fit(t, R.U, R.yr, rng); stats["fits"] += 1; scores.append((err, t))
        if err < 1e-9: found = (t, q, err); break
    for k, starts in ((5, 64), (2, 256)):
        if found or time.perf_counter() - t0 > t_budget: break
        for err0, t in sorted(scores, key=lambda s: s[0])[:k]:
            if time.perf_counter() - t0 > t_budget: break
            q, err = L.fit(t, R.U, R.yr, rng, starts=starts); stats["fits"] += 1; stats["escalations"] += 1
            if err < 1e-9: found = (t, q, err); break
    if found:
        status = "recovered-candidate"
    elif any(c["kind"] == "non-separable" for c in certs): status = "certified: missing operation"
    elif not survivors: status = "certified: every shape eliminated"
    else: status = "uncertified: search exhausted" if time.perf_counter() - t0 <= t_budget else "uncertified: out of time"
    return dict(found=found, R=R, certs=certs, relevant=relevant, stats=stats, status=status, queries=R.queries)

# ------------------------------------------------------------------ law sets
def law_sets():
    paths = sorted(glob.glob(DATA + "/pmlb_feynman/feynman_*/metadata.yaml")); names = [p.split("/")[-2] for p in paths]
    used = json.load(open(DATA + "/selection.json"))
    rest = [i for i, n in enumerate(names) if n not in used]
    hold = sorted(np.random.default_rng(98).choice(rest, 20, replace=False))
    dev_b = [names.index(n) for n in used]
    return paths, dev_b, hold

def run(arm, which, out, redundant):
    paths, dev_b, hold = law_sets(); rows = []
    items = []
    if which == "dev":
        for i, law in enumerate(L.LAWS): items.append(("V96:" + law["name"], law, 100 + i))
        for i in dev_b: items.append(("PMLB:" + paths[i].split("/")[-2], B.make_law(B.load_law(paths[i]), True), 1000 + i))
    else:
        for i in hold: items.append(("PMLB:" + paths[i].split("/")[-2], B.make_law(B.load_law(paths[i]), True), 1000 + i))
    if arm == "v98esc":
        prev = {json.loads(l)['law'] for l in open(os.path.join(out, f'v98_{which}_v98.jsonl')) if json.loads(l)['status'].startswith('uncertified')}
        items = [it for it in items if it[0] in prev]
    for name, law, s in items:
        rng = np.random.default_rng(s); v, y = L.sample(law, rng, 50, "train")
        vt, yt = L.sample(law, rng, 200, "test")
        with np.errstate(all="ignore"): ok = np.isfinite(yt) & (np.abs(yt) > 0)
        scored = "extrapolation"
        if ok.sum() < 100:
            vt, yt = L.sample(law, rng, 200, "train"); ok = np.isfinite(yt) & (np.abs(yt) > 0); scored = "in-range"
        vt = {k: a[ok] for k, a in vt.items()}; yt = yt[ok]
        t0 = time.perf_counter(); row = dict(law=name, arm=arm, scored=scored)
        try:
            if arm == "v96":
                res = L.discover(law, v, y, np.random.default_rng(7), use_quotient=True, t_budget=30.0)
                if res["template"] is not None:
                    pred = res["scale"](vt) * L.model(res["template"], res["pis"](vt), res["q"]); row.update(template=str(res["template"]), params=list(map(float, res["q"])))
                    row["extrap_err"] = float(np.max(np.abs(pred / yt - 1))); row["status"] = "recovered-candidate"
                else: row["status"] = "uncertified: search exhausted"
            else:
                res = discover_v98(law, v, y, np.random.default_rng(7), oracle=(arm in ("v98", "v98esc")), redundant=redundant, first_pass=(0.5 if arm == "v98esc" else 1.0))
                row.update(status=res["status"], certificates=res["certs"], stats=res["stats"], queries=res["queries"])
                if res["found"]:
                    t, q, err = res["found"]; R = res["R"]
                    pred = R.scale(vt) * L.model(t, R.pis(vt), q); row.update(template=str(t), params=list(map(float, q)))
                    row["extrap_err"] = float(np.max(np.abs(pred / yt - 1)))
        except Exception as e:
            row["status"] = "error: " + str(e)[:150]
        row["recovered"] = bool(row.get("extrap_err", 1) < 1e-6)
        if row["status"] == "recovered-candidate" and not row["recovered"]: row["status"] = "wrong law (fits training, fails extrapolation)"
        row["seconds"] = round(time.perf_counter() - t0, 1)
        open(os.path.join(out, f"v98_{which}_{arm}.jsonl"), "a").write(json.dumps(row, default=float) + "\n")
        print(which, arm, f"{name:45s}", "OK" if row["recovered"] else "--", row["status"],
              {k: row["stats"][k] for k in ("fits", "escalations")} if "stats" in row else "", row.get("queries", ""), flush=True)

if __name__ == "__main__":
    arm, which, out = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
    red_path = os.path.join(out, "operation_laws.json")
    if arm == "selfapply":
        red, laws, secs = discover_redundant(np.random.default_rng(1))
        json.dump(dict(redundant=sorted(red), containments=laws, seconds=secs), open(red_path, "w"), indent=1)
        print("redundant shapes:", len(red), "of", len(L.templates(1)), "| seconds", secs); [print("  ", a, "  is fitted exactly by  ", b) for a, b in laws]
    else:
        redundant = set(json.load(open(red_path))["redundant"]) if arm != "v96" else set()
        run(arm, which, out, redundant)
