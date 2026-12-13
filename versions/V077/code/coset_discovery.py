"""
Shape of a Problem - coset-construction discovery task (13 December 2026)

Usage:  python coset_discovery.py [output_folder]        (needs numpy)

Task: independent sets in strong powers of the complement of the 7-cycle. In the labelling used by
Tomar (hexagon:2612.00226v4, Section 9) two vertices of Z_7 are non-adjacent exactly when they differ
by +-3, so a set in Z_7^d is independent iff every pair differs by +-3 in some coordinate.

Engine moves only: (1) collect and repeat a generator into a cyclic subgroup C, keep C if each coset is
independent; (2) translate C to cosets compatible with C; (3) take unions = cliques in the coset
compatibility graph. Subgroups are tried in a generic order (most compatible cosets first), with a fixed
node budget per subgroup. The search stops at the proven language ceiling: a union of k cosets has 7k
points and the Lovasz bound theta(C7-bar)^d caps any independent set.

Baseline: randomized greedy maximal independent sets. Every reported set is re-verified pairwise.
"""
import sys, os, csv, itertools, math, time
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
q = 7; THETA = 1 + 1 / math.cos(math.pi / 7)

def clique_budget(adj, k, budget):
    nodes = 0
    def rec(clique, cand):
        nonlocal nodes; nodes += 1
        if len(clique) == k: return clique
        if nodes > budget or bin(cand).count("1") < k - len(clique): return None
        while cand:
            v = cand.bit_length() - 1; cand &= ~(1 << v)
            r = rec(clique + [v], cand & adj[v])
            if r: return r
        return None
    return rec([], (1 << len(adj)) - 1), nodes

def run(d, budget=20000, greedy_restarts=200, seed=1):
    N = q ** d; ar = np.arange(N)
    digits = np.array(list(itertools.product(range(q), repeat=d)), dtype=np.int64); pw = q ** np.arange(d - 1, -1, -1)
    S = np.isin(digits, (3, 4)).any(1); S[0] = False
    lovasz = math.floor(THETA ** d + 1e-9); ceil_c = lovasz // q
    t0 = time.perf_counter(); seen = set(); subs = []
    for gi in range(1, N):
        orbit = (np.arange(q)[:, None] * digits[gi]) % q
        key = tuple(sorted((orbit @ pw).tolist()))
        if key in seen: continue
        seen.add(key)
        if all(S[i] for i in key if i != 0): subs.append((gi, orbit))
    scored = []
    for gi, orbit in subs:
        allsep = np.ones(N, bool)
        for c in orbit: allsep &= S[((digits + c) % q) @ pw]
        cosmin = np.min(np.stack([((digits + c) % q) @ pw for c in orbit]), 0)
        rmask = allsep & (cosmin == ar)
        scored.append((int(rmask.sum()), gi, allsep, rmask))
    scored.sort(key=lambda t: (-t[0], t[1]))
    tried = 0; nodes_total = 0; best = (q, scored[0][1], np.zeros((0, d), np.int64))
    for score, gi, allsep, rmask in scored:
        tried += 1; reps = digits[rmask]
        if ceil_c - 1 <= 0 or len(reps) == 0: continue
        M = allsep[((reps[:, None, :] - reps[None, :, :]) % q) @ pw]; np.fill_diagonal(M, False)
        adj = [sum(1 << int(j) for j in np.nonzero(M[i])[0]) for i in range(len(reps))]
        cl, nodes = clique_budget(adj, ceil_c - 1, budget); nodes_total += nodes
        if cl: best = (q * ceil_c, gi, reps[cl]); break
    t_engine = time.perf_counter() - t0
    g = digits[best[1]]; R = [np.zeros(d, np.int64)] + list(best[2])
    pts = sorted({int((((r + k * g) % q) @ pw)) for r in R for k in range(q)})
    ok = len(pts) == best[0] and all(S[int((((digits[a] - digits[b]) % q) @ pw))] for a, b in itertools.combinations(pts, 2))
    rng = np.random.default_rng(seed); t1 = time.perf_counter(); gbest = 0
    for _ in range(greedy_restarts):
        alive = np.ones(N, bool); n = 0
        for v in rng.permutation(N):
            if alive[v]: n += 1; alive &= S[((digits - digits[v]) % q) @ pw]
        gbest = max(gbest, n)
    row = dict(d=d, vertices=N, lovasz_ceiling=lovasz, coset_language_ceiling=q * ceil_c, separating_subgroups=len(subs),
               subgroups_tried=tried, best_coset_union=best[0], generator=str(tuple(int(x) for x in g)), verified_independent=ok,
               clique_nodes=nodes_total, greedy_best=int(gbest), greedy_restarts=greedy_restarts)
    print(row | dict(engine_seconds=round(t_engine, 1), greedy_seconds=round(time.perf_counter() - t1, 1)), flush=True)
    return row

rows = [run(4, greedy_restarts=500), run(5, greedy_restarts=200)]
with open(os.path.join(OUT, "D_coset_discovery.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
