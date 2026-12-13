"""
V91 · Universal operation menu + failure-directed choice on continuous problems (frozen 13 December 2026 before any run).

Problem format: n points in R^3, an energy with gradient, and a domain map ("project"). The engine is not told the problem.
Problems: Thomson (points on the unit sphere, sum 1/r) for N = 10, 12, ..., 40 and Lennard-Jones clusters for N = 8..26.
References (best known): Thomson from the Wikipedia table (Wales et al.), LJ from the Cambridge Cluster Database.

Universal menu (ALL operations always available; elementary family in brackets):
  repeat.relax            [repeat]           random start in the domain, local relaxation (L-BFGS)
  group.symmetric         [group+restrict]   choose an untried k-fold rotation family the engine DETECTED (k = 2..6, with p points
                                             on the axis), optimise only symmetric configurations, then release and relax fully
  transform.break_unstable[transform/reverse] step along the most negative Hessian direction of a saddle, relax
  separate.local_repair   [separate+repeat]  re-place the m most strained points (highest per-point energy), relax
  combine.grow            [combine]          add points one by one to the engine's OWN best answer for a smaller N, relax
Failure witnesses (computed after EVERY attempt): saddle (negative Hessian eigenvalue) / same basin as the incumbent /
stuck in a worse local minimum. Arm B maps them to the next operation: saddle -> break_unstable, same basin -> local_repair
with doubled m, stuck -> local_repair; otherwise an untried operation first, then the best gain per second (UCB).
Arms, T = 5 s per instance, run concurrently: A random restarts + relax; B failure-directed engine; C same engine, operation
chosen uniformly at random among applicable ones (ablation of failure direction). Success: E <= ref + 1e-6 * max(1, |ref|).
Calibration before the benchmark (smoke test on Thomson 12 / LJ 13): saddle threshold 1e-3 relative, L-BFGS ftol 1e-15.
Usage: python -B continuous_v91.py ARM OUT     (ARM in A, B, C)
"""
import sys, os, json, time, math, random
import numpy as np
from scipy.optimize import minimize

THOMSON = {10: 32.716949460, 12: 49.165253058, 14: 69.306363297, 16: 92.911655302, 18: 120.084467447, 20: 150.881568334,
           22: 185.287536149, 24: 223.347074052, 26: 265.133326317, 28: 310.491542358, 30: 359.603945904, 32: 412.261274651,
           34: 468.904853281, 36: 529.122408375, 38: 593.038503566, 40: 660.675278835}
LJ = {8: -19.821489, 9: -24.113360, 10: -28.422532, 11: -32.765970, 12: -37.967600, 13: -44.326801, 14: -47.845157,
      15: -52.322627, 16: -56.815742, 17: -61.317995, 18: -66.530949, 19: -72.659782, 20: -77.177043, 21: -81.684571,
      22: -86.809782, 23: -92.844472, 24: -97.348815, 25: -102.372663, 26: -108.315616}

# ---------------------------------------------------------------- problems (the engine sees only these callables)
def pair_terms(X, kind):
    D = X[:, None, :] - X[None, :, :]; r2 = (D ** 2).sum(-1); n = len(X)
    np.fill_diagonal(r2, 1.0); r = np.sqrt(r2)
    if kind == "thomson":
        e = 1.0 / r; dEdr = -1.0 / r2
    else:
        ir6 = 1.0 / r2 ** 3; e = 4 * (ir6 * ir6 - ir6); dEdr = 4 * (-12 * ir6 * ir6 + 6 * ir6) / r
    np.fill_diagonal(e, 0.0); np.fill_diagonal(dEdr, 0.0)
    G = ((dEdr / r)[:, :, None] * D).sum(1)
    return e, G

class Problem:
    def __init__(self, kind, n):
        self.kind, self.n, self.ref = kind, n, (THOMSON if kind == "thomson" else LJ)[n]
        self.name = f"{'Thomson' if kind == 'thomson' else 'Lennard-Jones'} N={n}"
    def project(self, X):
        if self.kind == "thomson": return X / np.linalg.norm(X, axis=1, keepdims=True)
        return X
    def energy_grad(self, X):
        """Energy of project(X) and gradient with respect to the raw coordinates X."""
        P = self.project(X); e, G = pair_terms(P, self.kind); E = e.sum() / 2
        if self.kind == "thomson":
            nr = np.linalg.norm(X, axis=1, keepdims=True); G = (G - (G * P).sum(1, keepdims=True) * P) / nr
        return E, G
    def point_energies(self, X): return pair_terms(self.project(X), self.kind)[0].sum(1)
    def random_start(self, rng, m=None):
        m = self.n if m is None else m
        if self.kind == "thomson": return rng.normal(size=(m, 3))
        return rng.uniform(-1, 1, size=(m, 3)) * (0.75 * self.n ** (1 / 3))

def relax(P, X, tol=1e-10, maxiter=3000):
    f = lambda v: tuple(map(lambda a: a.ravel() if isinstance(a, np.ndarray) else a, P.energy_grad(v.reshape(-1, 3))))
    r = minimize(f, X.ravel(), jac=True, method="L-BFGS-B", options=dict(gtol=tol, ftol=1e-15, maxiter=maxiter, maxcor=30))
    X = P.project(r.x.reshape(-1, 3)); return X, P.energy_grad(X)[0]

def hessian_min(P, X, h=1e-5):
    """Most negative eigenpair of the Hessian of E(project(.)) at X (finite differences of the analytic gradient)."""
    x0 = X.ravel(); m = len(x0); H = np.empty((m, m))
    for i in range(m):
        xp = x0.copy(); xp[i] += h; xm = x0.copy(); xm[i] -= h
        H[:, i] = (P.energy_grad(xp.reshape(-1, 3))[1].ravel() - P.energy_grad(xm.reshape(-1, 3))[1].ravel()) / (2 * h)
    H = (H + H.T) / 2; w, V = np.linalg.eigh(H)
    return w[0], V[:, 0], np.abs(w).max()

# ---------------------------------------------------------------- symmetry detection (by testing the energy only)
def rot(k):
    c, s = math.cos(2 * math.pi / k), math.sin(2 * math.pi / k); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

def detect_families(P, rng):
    fams = []; X = P.project(P.random_start(rng)); E = P.energy_grad(X)[0]
    for k in range(2, 7):
        if abs(P.energy_grad(X @ rot(k).T)[0] - E) <= 1e-9 * max(1, abs(E)):
            for p in range(0, 4):
                if (P.n - p) % k == 0 and P.n - p >= k: fams.append((k, p))
    return fams

def symmetric_attempt(P, fam, rng):
    k, p = fam; a = (P.n - p) // k; R = [np.linalg.matrix_power(rot(k), j) for j in range(k)]
    def build(v):
        Y = v[:3 * a].reshape(a, 3); z = v[3 * a:]
        pts = [Y @ Rj.T for Rj in R] + ([np.column_stack([np.zeros(p), np.zeros(p), z])] if p else [])
        return np.vstack(pts)
    def f(v):
        X = build(v); E, G = P.energy_grad(X); Gy = sum(G[j * a:(j + 1) * a] @ R[j] for j in range(k)).ravel()
        Gz = G[k * a:, 2] if p else np.zeros(0)
        return E, np.concatenate([Gy, Gz])
    Y0 = P.random_start(rng, a).ravel()
    z0 = (np.linspace(-1, 1, p) if P.kind == "thomson" else np.linspace(-1, 1, p) * 0.5 * P.n ** (1 / 3)) if p else np.zeros(0)
    if P.kind == "thomson" and p == 3: return None              # three points on one axis cannot all lie on the sphere apart
    r = minimize(f, np.concatenate([Y0, z0]), jac=True, method="L-BFGS-B", options=dict(gtol=1e-10, ftol=1e-15, maxiter=3000))
    X = P.project(build(r.x))
    if not np.isfinite(P.energy_grad(X)[0]): return None
    return relax(P, X)                                            # release: full space (stays symmetric unless pushed)

# ---------------------------------------------------------------- the engine
OPS = ["repeat.relax", "group.symmetric", "transform.break_unstable", "separate.local_repair", "combine.grow"]

def engine(P, T, arm, library, seed=0):
    rng = np.random.default_rng(seed); prng = random.Random(seed); t_end = time.perf_counter() + T
    fams = detect_families(P, rng); untried_fams = list(fams); prng.shuffle(untried_fams)
    best_E, best_X = math.inf, None; saddle = None; m_rep = 2; pending = None; stuck_run = 0
    stats = {o: [0, 0.0, 0.0] for o in OPS}; log = []
    def applicable(o):
        if o == "group.symmetric": return bool(fams)
        if o == "transform.break_unstable": return saddle is not None
        if o == "separate.local_repair": return best_X is not None
        if o == "combine.grow": return any(m < P.n for m in library)
        return True
    while time.perf_counter() < t_end:
        if arm == "A": op = "repeat.relax"
        elif arm == "C": op = prng.choice([o for o in OPS if applicable(o)])
        else:
            if pending and applicable(pending): op = pending
            else:
                cand = [o for o in OPS if applicable(o)]; fresh = [o for o in cand if stats[o][0] == 0]
                if fresh: op = fresh[0]
                else:
                    tot = sum(stats[o][0] for o in cand)
                    op = max(cand, key=lambda o: stats[o][1] / max(stats[o][2], 1e-3) + 0.5 * math.sqrt(math.log(tot + 1) / stats[o][0]))
        pending = None; t0 = time.perf_counter(); fam = None
        if op == "repeat.relax": res = relax(P, P.project(P.random_start(rng)))
        elif op == "group.symmetric":
            if not untried_fams: untried_fams = list(fams); prng.shuffle(untried_fams)
            fam = untried_fams.pop() if arm == "B" else fams[prng.randrange(len(fams))]
            res = symmetric_attempt(P, fam, rng)
        elif op == "transform.break_unstable":
            X, v = saddle; s = 0.2 * (1 if rng.random() < 0.5 else -1); saddle = None
            res = relax(P, P.project(X + s * v.reshape(-1, 3)))
        elif op == "separate.local_repair":
            X = best_X.copy(); idx = np.argsort(-P.point_energies(X))[:min(m_rep, P.n)]
            X[idx] = P.random_start(rng, len(idx)) if P.kind == "thomson" else X.mean(0) + P.random_start(rng, len(idx))
            res = relax(P, P.project(X))
        else:
            m = max(k for k in library if k < P.n); X = library[m].copy()
            for _ in range(P.n - m):
                C = P.random_start(rng, 64) if P.kind == "thomson" else X.mean(0) + 0.6 * P.random_start(rng, 64)
                C = P.project(C); Es = [P.energy_grad(np.vstack([X, c[None]]))[0] for c in C]; X = np.vstack([X, C[int(np.argmin(Es))][None]])
            res = relax(P, X)
        dt = time.perf_counter() - t0
        if res is None: log.append(dict(op=op, family=fam, E=None, witness="invalid", dt=round(dt, 3))); stats[op][0] += 1; stats[op][2] += dt; continue
        X, E = res; gain = max(0.0, best_E - E) if best_E < math.inf else 0.0
        tol = 1e-7 * max(1, abs(E))
        lam, vec, scale = hessian_min(P, X) if arm != "A" else (0.0, None, 1.0)   # arm A never uses witnesses
        if lam < -1e-3 * scale: witness = "saddle"; saddle = (X, vec)
        elif best_E < math.inf and abs(E - best_E) <= tol: witness = "same_basin"
        elif E < best_E - tol: witness = "improved"
        else: witness = "stuck_minimum"
        if E < best_E: best_E, best_X = E, X
        if arm == "B2":                          # V91 exploratory variant, written after seeing the frozen results
            if witness == "saddle": pending = "transform.break_unstable"; stuck_run = 0
            elif witness == "stuck_minimum":
                stuck_run += 1
                pending = "separate.local_repair" if stuck_run <= 3 else None
            elif witness == "improved": stuck_run = 0; m_rep = 2
            else: pending = None                   # same basin: the mapped repair already failed, let gain-per-second choose
        if arm == "B":
            if witness == "saddle": pending = "transform.break_unstable"
            elif witness == "same_basin": pending = "separate.local_repair"; m_rep = min(2 * m_rep, P.n)
            elif witness == "stuck_minimum": pending = "separate.local_repair"
            else: m_rep = 2
        stats[op][0] += 1; stats[op][1] += gain; stats[op][2] += dt
        log.append(dict(op=op, family=fam, E=round(float(E), 9), witness=witness, dt=round(dt, 3)))
    return best_E, best_X, dict(families_detected=fams, stats=stats, log=log)

if __name__ == "__main__":
    arm, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); T = 5.0
    off = int(sys.argv[3]) if len(sys.argv) > 3 else 0; tag = arm + (f"_seed{off}" if off else "")   # confirmation runs use fresh seeds
    for kind, Ns in ((("thomson", sorted(THOMSON)), ("lj", sorted(LJ))) if (arm != "B2" and not off) else (("lj", sorted(LJ)),)):
        library = {}
        for n in Ns:
            P = Problem(kind, n); t0 = time.perf_counter()
            E, X, info = engine(P, T, arm, library if arm != "A" else {}, seed=n + off)
            library[n] = X; ok = E <= P.ref + 1e-6 * max(1, abs(P.ref))
            first = next((round(sum(l["dt"] for l in info["log"][:i + 1]), 2) for i, l in enumerate(info["log"])
                          if l["E"] is not None and l["E"] <= P.ref + 1e-6 * max(1, abs(P.ref))), None)
            row = dict(arm=arm, problem=P.name, kind=kind, n=n, ref=P.ref, best=float(E), success=bool(ok), time_to_success=first,
                       attempts=len(info["log"]), families=len(info["families_detected"]), **{k: v for k, v in info.items() if k != "families_detected"})
            open(os.path.join(out, f"v91_{tag}.jsonl"), "a").write(json.dumps(row) + "\n")
            json.dump(np.round(X, 12).tolist(), open(os.path.join(out, f"X_{tag}_{kind}_{n}.json"), "w"))
            print(arm, P.name, "best", round(E, 6), "ref", P.ref, "OK" if ok else "--", "attempts", len(info["log"]), flush=True)
