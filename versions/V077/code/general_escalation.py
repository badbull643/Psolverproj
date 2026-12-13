"""
Shape of a Problem - general witness-driven escalation with proved bounds (13 December 2026)

Works for any Cayley graph on Z_q^d whose connection set is invariant under signed coordinate permutations.
Two such problems are included, and the same code runs on both:
  oddcycle  independent sets in the d-th strong power of the complement of C_q
            (a pair is compatible iff it differs by +-(q-1)/2 in some coordinate)
  code:k    binary codes of length d and minimum distance k (q = 2; compatible iff Hamming distance >= k)

Languages are "unions of orbits of a group H" of automorphisms x -> s * x[perm] + t.
For every language the engine computes, in order of cost:
  1. a size witness: can the orbit sizes sum to anything above the incumbent? (subset-sum bitset)
  2. a proved ceiling: the weighted Schrijver theta' of the orbit compatibility graph (an SDP with one
     variable per orbit). Every union of H-orbits is H-invariant, so the bound also closes every group that
     contains H. If floor(bound) <= incumbent, the language is closed with a certificate, no search needed.
  3. only then a branch-and-bound clique search, seeded with the incumbent (it can only report larger sets).
The whole-graph ceiling is theta' of the Cayley graph, computed as a small LP over the classes of the
signed-permutation group (the Delsarte linear programming bound, for codes).

Stabilizer descent: compute the automorphisms (in the family above) that fix the incumbent set S, then search
the languages of subgroups H of that stabilizer. Every such language contains S, so it can only improve, and
"break only what the witness names" becomes "drop one symmetry of the best answer".

Usage: python general_escalation.py [output_folder] [seconds_per_stage]   (needs numpy, scipy, cvxpy)
"""
import sys, os, csv, itertools, math, random, time, json
import numpy as np
from scipy.optimize import linprog

# ---------------------------------------------------------------- problems
class Problem:
    def __init__(self, kind, q, d):
        self.kind, self.q, self.d = kind, q, d
        self.N = q ** d
        self.digits = np.array(list(itertools.product(range(q), repeat=d)), dtype=np.int64)
        self.pw = q ** np.arange(d - 1, -1, -1)
        if kind == "oddcycle":
            n = (q - 1) // 2; sep = np.isin(self.digits, (n, q - n)).any(1)
        elif kind.startswith("code:"):
            assert q == 2; k = int(kind.split(":")[1]); sep = self.digits.sum(1) >= k
        else: raise ValueError(kind)
        sep[0] = False; self.S = sep                    # S[index of difference] = compatible
        self.name = f"{kind} q={q} d={d}"
        self.signs_matter = q > 2
    def idx(self, X): return (X % self.q) @ self.pw
    def act(self, g):
        perm, signs, trans = g
        return self.idx(self.digits[:, perm] * np.array(signs) + np.array(trans))
    def independent(self, pts):
        P = self.digits[list(pts)]
        return all(self.S[self.idx(P[i + 1:] - P[i])].all() for i in range(len(P)))

# ---------------------------------------------------------------- whole-graph ceiling (class LP)
def full_theta_prime(P):
    q, d = P.q, P.d
    key = np.sort(np.minimum(P.digits, q - P.digits), 1)
    classes, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); C = len(classes)
    size = np.bincount(inv, minlength=C)
    reps = [np.flatnonzero(inv == c)[0] for c in range(C)]
    K = np.zeros((C, C))
    for a, r in enumerate(reps):
        cosv = np.cos(2 * np.pi * (P.digits @ P.digits[r]) / q)
        K[a] = np.bincount(inv, weights=cosv, minlength=C)
    zero = inv[0]
    sep_c = np.array([P.S[reps[c]] for c in range(C)])
    bounds = [(1, 1) if c == zero else ((0, None) if sep_c[c] else (0, 0)) for c in range(C)]
    res = linprog(-size.astype(float), A_ub=-K, b_ub=np.zeros(C), bounds=bounds, method="highs")
    return -res.fun

# ---------------------------------------------------------------- orbits and languages
def orbit_labels(maps):
    lab = np.arange(len(maps[0]))
    while True:
        new = lab.copy()
        for p in maps:
            np.minimum.at(new, p, lab); new = np.minimum(new, new[p])
        if (new == lab).all(): return lab
        lab = new

def orbits_from_labels(lab):
    order = np.argsort(lab, kind="stable"); cut = np.flatnonzero(np.diff(lab[order])) + 1
    return np.split(order, cut)

def compat_matrix(P, good):
    K = len(good); masks = np.ones((K, P.N), bool)
    for a, o in enumerate(good):
        for x in P.digits[o]: masks[a] &= P.S[P.idx(P.digits - x)]
    C = np.stack([masks[:, o].all(1) for o in good], 1); C &= C.T; np.fill_diagonal(C, False)
    return C

def weighted_theta_prime(C, w, solver_cap=200):
    """Schrijver theta' of the compatibility graph C (independent = pairwise compatible), weights w."""
    K = len(w)
    if K > solver_cap: return None
    import cvxpy as cp
    sw = np.sqrt(np.asarray(w, float)); M = np.outer(sw, sw)
    Z = cp.Variable((K, K), symmetric=True)
    zero_mask = (~C) & ~np.eye(K, dtype=bool)
    cons = [Z >> 0, Z >= 0, cp.trace(Z) == 1]
    if zero_mask.any(): cons.append(cp.multiply(Z, zero_mask.astype(float)) == 0)
    prob = cp.Problem(cp.Maximize(cp.sum(cp.multiply(M, Z))), cons)
    for s in ("SCS",):            # first-order solver: low memory; accuracy 1e-6, closing uses a 1e-3 margin
        try:
            prob.solve(solver=s, eps_abs=1e-6, eps_rel=1e-6, max_iters=50000)
            if prob.value is not None and np.isfinite(prob.value): return float(prob.value)
        except Exception: pass
    return None

def max_weight_clique(adj, w, budget, lower, t_end):
    best = [lower, None]; nodes = 0
    def bound(c):
        s = 0
        while c:
            v = c.bit_length() - 1; c &= ~(1 << v); s += w[v]
        return s
    def rec(cl, wt, cand):
        nonlocal nodes; nodes += 1
        if wt > best[0]: best[0], best[1] = wt, list(cl)
        if nodes > budget or wt + bound(cand) <= best[0]: return
        if (nodes & 1023) == 0 and time.perf_counter() > t_end: nodes = budget + 1; return
        while cand:
            v = cand.bit_length() - 1; cand &= ~(1 << v)
            rec(cl + [v], wt + w[v], cand & adj[v])
            if nodes > budget: return
    rec([], 0, (1 << len(adj)) - 1)
    return best[0], best[1], nodes

def language(P, maps, incumbent, ceiling, budget=300000, t_end=None, margin=1e-3):
    """Evaluate the language 'unions of orbits of <maps>'. Returns (status, info, new_set_or_None)."""
    t_end = t_end or time.perf_counter() + 60
    orbits = [o for o in orbits_from_labels(orbit_labels(maps)) if len(o) <= ceiling]
    good = [o for o in orbits if P.independent(o)]
    info = dict(orbits_kept=len(good), group_orbit_sizes=sorted({len(o) for o in good}))
    if not good: return "empty", info, None
    w = [len(o) for o in good]; r = 1
    for s in w: r |= (r << s) & ((1 << (ceiling + 1)) - 1)
    if (r >> (incumbent + 1)) == 0: return "closed: size witness", info, None
    if len(good) > 3000: return "skipped: too many orbits", info, None
    C = compat_matrix(P, good)
    th = weighted_theta_prime(C, w); info["theta_prime"] = None if th is None else round(th, 4)
    if th is not None and th + margin < incumbent + 1: return "closed: theta bound", info, None   # margin covers solver error
    idx = sorted(range(len(w)), key=lambda i: w[i]); rank = np.empty(len(w), int); rank[idx] = np.arange(len(w))
    adj = [0] * len(w)
    for a in range(len(w)):
        m = 0
        for b in np.flatnonzero(C[a]): m |= 1 << int(rank[b])
        adj[int(rank[a])] = m
    wt, cl, nodes = max_weight_clique(adj, [w[i] for i in idx], budget, incumbent, t_end)
    info["clique_nodes"] = nodes
    if cl is None:
        return ("closed: exhaustive search" if nodes <= budget else "open: search budget"), info, None
    pts = sorted(int(x) for i in cl for x in good[idx[i]])
    info["orbit_sizes_used"] = sorted(len(good[idx[i]]) for i in cl)
    return "improved", info, pts

# ---------------------------------------------------------------- stabilizer of a set
def stabilizer(P, Sset, limit=200000):
    """All maps x -> s*x[perm] + t (s = +-1 per coordinate) that fix the set Sset."""
    q, d = P.q, P.d; X = P.digits[list(Sset)]; base = X[0]; out = []
    X0 = (X - base) % q
    sign_opts = (1, -1) if P.signs_matter else (1,)
    for r in X:
        Y = (X - r) % q
        def key(A): return np.array(sorted(map(tuple, A)))
        def rec(i, perm, signs, used):
            if len(out) >= limit: return
            if i == d:
                trans = (r - base[perm] * np.array(signs)) % q
                out.append((list(perm), list(signs), trans.tolist())); return
            for j in range(d):
                if used & (1 << j): continue
                for s in sign_opts:
                    p2, s2 = perm + [j], signs + [s]
                    A = (X0[:, p2] * np.array(s2)) % q
                    if np.array_equal(key(A), key(Y[:, :i + 1])): rec(i + 1, p2, s2, used | (1 << j))
        rec(0, [], [], 0)
    return out

# ---------------------------------------------------------------- drivers
def random_element(P, rng, p_trans):
    perm = list(range(P.d)); rng.shuffle(perm)
    signs = [rng.choice((1, -1)) if P.signs_matter else 1 for _ in range(P.d)]
    trans = [rng.randrange(P.q) for _ in range(P.d)] if rng.random() < p_trans else [0] * P.d
    return (perm, signs, trans)

def run_languages(P, groups, inc_pts, ceiling, t_cap, log, stage):
    """groups: iterable of generator lists. Keeps the incumbent; returns the best set."""
    t0 = time.perf_counter(); best = list(inc_pts); seen = set(); counts = {}
    for gens in groups:
        if time.perf_counter() - t0 > t_cap: break
        maps = [P.act(g) for g in gens]; lab = orbit_labels(maps); h = hash(lab.tobytes())
        if h in seen: continue
        seen.add(h)
        status, info, pts = language(P, maps, len(best), ceiling, t_end=t0 + t_cap)
        counts[status.split(":")[0] + ":" + status.split(":")[-1].strip()] = counts.get(status.split(":")[0] + ":" + status.split(":")[-1].strip(), 0) + 1
        if pts is not None and len(pts) > len(best) and P.independent(pts):
            best = pts
            log.append(dict(problem=P.name, stage=stage, seconds=round(time.perf_counter() - t0, 1), size=len(best),
                            generators=json.dumps(gens), orbit_sizes=str(info.get("orbit_sizes_used"))))
            print(f"   {stage}: improved to {len(best)}  orbit sizes {info.get('orbit_sizes_used')}", flush=True)
    return best, dict(languages=len(seen), **counts, seconds=round(time.perf_counter() - t0, 1))

def random_groups(P, rng, p_trans, n_gens):
    while True: yield [random_element(P, rng, p_trans) for _ in range(rng.choice(n_gens))]

def descent_groups(stab, rng):
    """Subgroups of the stabilizer: each cyclic subgroup, then random pairs (each drops symmetries of S)."""
    order = list(range(len(stab))); rng.shuffle(order)
    for i in order: yield [stab[i]]
    while True: yield [stab[rng.randrange(len(stab))], stab[rng.randrange(len(stab))]]

def solve(P, inc_pts, t_stage, seed=1, known=None):
    rng = random.Random(seed); log = []; rows = []
    th = full_theta_prime(P); ceiling = math.floor(th + 1e-6)
    print(f"{P.name}: theta' ceiling {th:.4f} -> {ceiling}; known {known}; start {len(inc_pts)}", flush=True)
    best = list(inc_pts)
    if len(best) == 0:  # no earlier language: start from one-generator orbit languages
        best, info = run_languages(P, random_groups(P, rng, 0.5, (1,)), best, ceiling, t_stage, log, "orbits, 1 generator")
        rows.append(dict(problem=P.name, stage="orbits, 1 generator", size=len(best), **info))
    for rnd in range(3):
        stab = stabilizer(P, best)
        before = len(best)
        best, info = run_languages(P, descent_groups(stab, rng), best, ceiling, t_stage, log, f"stabilizer descent {rnd + 1}")
        rows.append(dict(problem=P.name, stage=f"stabilizer descent {rnd + 1}", stabilizer_order=len(stab), size=len(best), **info))
        print("  ", rows[-1], flush=True)
        if len(best) == before: break
    assert P.independent(best)
    summary = dict(problem=P.name, theta_prime=round(th, 4), ceiling=ceiling, known=known, start=len(inc_pts),
                   final=len(best), verified=P.independent(best), final_stabilizer_order=len(stabilizer(P, best)))
    return best, summary, rows, log

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 120
    def load(p, q): return [int("".join(l.split()), q) for l in open(p) if l.strip()] if os.path.exists(p) else []
    cases = [("code:3", 2, 8, 20, None), ("code:3", 2, 9, 40, None), ("code:3", 2, 10, 72, None),
             ("code:4", 2, 10, 40, None), ("code:4", 2, 11, 72, None),
             ("oddcycle", 7, 4, 17, None), ("oddcycle", 9, 4, 16, None),
             ("oddcycle", 7, 5, None, os.path.join(OUT, "G_incumbent_q7_d5.txt")),
             ("oddcycle", 9, 5, None, os.path.join(OUT, "E_set_q9_d5.txt"))]
    summaries, allrows, alllog = [], [], []
    for kind, q, d, known, seedfile in cases:
        P = Problem(kind, q, d); inc = load(seedfile, q) if seedfile else []
        best, summ, rows, log = solve(P, inc, T, known=known)
        summaries.append(summ); allrows += rows; alllog += log; print(summ, flush=True)
        with open(os.path.join(OUT, f"H_set_{kind.replace(':', '')}_q{q}_d{d}.txt"), "w") as fh:
            for x in best: fh.write("".join(map(str, P.digits[x])) + "\n")
    for name, data in (("H_summary.csv", summaries), ("H_stages.csv", allrows), ("H_improvements.csv", alllog)):
        if not data: continue
        keys = sorted({k for r in data for k in r}, key=lambda k: (k not in data[0], k))
        with open(os.path.join(OUT, name), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(data)
