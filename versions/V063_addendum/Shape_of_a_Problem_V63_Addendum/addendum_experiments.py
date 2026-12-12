"""
The Shape of a Problem - V63 addendum experiments (12 December 2026)
Reproduces experiments E1-E6 of ADDENDUM_REPORT.md from scratch.
Usage:  python addendum_experiments.py [output_folder]      (needs numpy and networkx)
Everything is deterministic: fixed seeds, no timing-dependent choices.
"""
import sys, os, itertools, random, csv, time
from collections import Counter
from math import comb
import numpy as np
import networkx as nx

OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "run_log.txt"), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n")
def save(name, rows):
    with open(os.path.join(OUT, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def unresolved(part): return sum(c*(c-1)//2 for c in Counter(part).values())

# =====================================================================
# E1  Compose-and-return on anonymised DNA strings
# =====================================================================
def e1():
    say("\n===== E1: DNA strings, two anonymous actions =====")
    B = "ACGT"; COMP = {'A':'T','T':'A','C':'G','G':'C'}
    strings = [''.join(p) for p in itertools.product(B, repeat=6)]
    rng = random.Random(2026); ids = list(range(len(strings))); rng.shuffle(ids)
    sid = {s: ids[i] for i, s in enumerate(strings)}; name = {v: k for k, v in sid.items()}
    n = len(strings); R = [0]*n; C = [0]*n
    for s in strings:
        R[sid[s]] = sid[s[::-1]]; C[sid[s]] = sid[''.join(COMP[c] for c in s)]
    acts = {'R': R, 'C': C}
    def ret(word):
        out = []
        for x in range(n):
            y = x
            for a in word: y = acts[a][y]
            out.append(y == x)
        return tuple(out)
    part = [()]*n; rows = []; t = 0
    say(f"points {n}; unresolved pairs {unresolved(part):,}")
    for L in range(1, 5):
        for w in (''.join(p) for p in itertools.product('RC', repeat=L)):
            tv = ret(w); t += 1; new = [p + (b,) for p, b in zip(part, tv)]
            gain = unresolved(part) - unresolved(new)
            if gain > 0: part = new
            rows.append(dict(step=t, word=w, points_passing=sum(tv), pairs_resolved=gain, kept=gain > 0, unresolved_after=unresolved(part)))
            if gain > 0: say(f"  try {t}: {w} passes {sum(tv)}, resolves {gain:,} -> KEEP")
    save("e1_dna_trace.csv", rows)
    rc = {name[x] for x, b in enumerate(ret('RC')) if b}
    say(f"tried {t}, kept {sum(r['kept'] for r in rows)}, classes {len(set(part))}")
    say("EcoRI GAATTC, BamHI GGATCC, HindIII AAGCTT pass RC:", all(s in rc for s in ("GAATTC", "GGATCC", "AAGCTT")))
    # colour refinement baseline
    def cref(col):
        while True:
            sig = [(col[x], col[R[x]], col[C[x]]) for x in range(n)]
            m = {s: i for i, s in enumerate(sorted(set(sig)))}; nc = [m[s] for s in sig]
            if len(set(nc)) == len(set(col)): return nc
            col = nc
    seed = [(a, b) for a, b in zip(ret('R'), ret('C'))]; m = {s: i for i, s in enumerate(sorted(set(seed)))}
    say(f"colour refinement: from nothing {len(set(cref([0]*n)))} class; seeded with raw tests {len(set(cref([m[s] for s in seed])))} classes")

# =====================================================================
# E2  Second-level reification: invariants of an anonymous group
# =====================================================================
def e2():
    say("\n===== E2: groups from two anonymous actions (S5, A5) =====")
    rows = []
    def run_case(label, ah, bh, seed):
        m = 5; rng = random.Random(seed); sh = list(range(m)); rng.shuffle(sh)
        def anon(p):
            q = [0]*m
            for i in range(m): q[sh[i]] = sh[p[i]]
            return tuple(q)
        a, b = anon(ah), anon(bh)
        comp = lambda p, q: tuple(q[p[i]] for i in range(m)); E = tuple(range(m))
        elems = [E]; seen = {E}; fr = [E]
        while fr:
            nf = []
            for p in fr:
                for g in (a, b):
                    q = comp(p, g)
                    if q not in seen: seen.add(q); elems.append(q); nf.append(q)
            fr = nf
        rng.shuffle(elems); idx = {p: i for i, p in enumerate(elems)}; N = len(elems)
        mul = [[idx[comp(p, q)] for q in elems] for p in elems]; e = idx[E]
        inv = [next(j for j in range(N) if mul[i][j] == e) for i in range(N)]
        def feature(word, extra=None):
            vals = []
            for x in range(N):
                cnt = 0
                for y in range(N):
                    cur = e
                    for ch in word:
                        v = {'x': x, 'X': inv[x], 'y': y, 'Y': inv[y]}.get(ch)
                        if v is None: v = extra[ch]
                        cur = mul[cur][v]
                    cnt += cur == e
                vals.append(cnt)
            return vals
        def reduced(w): return all({w[i], w[i+1]} not in ({'x','X'}, {'y','Y'}, {'a','A'}) for i in range(len(w)-1))
        part = [()]*N; tried = 0; kept = []
        for L in range(1, 5):
            for w in (''.join(p) for p in itertools.product('xXyY', repeat=L)):
                if ('x' not in w and 'X' not in w) or not reduced(w): continue
                f = feature(w); tried += 1; new = [p + (v,) for p, v in zip(part, f)]
                gain = unresolved(part) - unresolved(new)
                if gain > 0: part = new; kept.append(w)
                rows.append(dict(case=label, stage="invariant tests", try_no=tried, word=w, pairs_resolved=gain, kept=gain > 0, unresolved_after=unresolved(part)))
        true = {i: frozenset(mul[mul[inv[h]][i]][h] for h in range(N)) for i in range(N)}
        same = all((part[i] == part[j]) == (true[i] == true[j]) for i in range(N) for j in range(N))
        say(f"{label}: {N} objects; tried {tried}; kept {kept}; classes {len(set(part))}; true classes {len(set(true.values()))}; equal {same}")
        return dict(N=N, mul=mul, inv=inv, e=e, part=part, true=true, idx=idx, a=a, b=b, feature=feature, reduced=reduced)
    run_case("S5", (1,2,3,4,0), (1,0,2,3,4), 11)
    G = run_case("A5", (1,2,3,4,0), (1,2,0,3,4), 12)
    N, mul, inv, e, part, true = G['N'], G['mul'], G['inv'], G['e'], G['part'], G['true']
    merged = [i for i in range(N) if part[i] == (0, 0, 0)]
    cA = true[merged[0]]; cB = next(c for c in {true[i] for i in merged} if c != cA)
    a_id, b_id = G['idx'][G['a']], G['idx'][G['b']]
    def extend(ia, ib):
        f = {e: e, a_id: ia, b_id: ib}; fr = [a_id, b_id]
        while fr:
            nf = []
            for g in fr:
                for s, t in ((a_id, ia), (b_id, ib)):
                    h = mul[g][s]; fh = mul[f[g]][t]
                    if h in f:
                        if f[h] != fh: return None
                    else: f[h] = fh; nf.append(h)
            fr = nf
        if len(f) != N or len(set(f.values())) != N: return None
        if any(f[mul[x][y]] != mul[f[x]][f[y]] for x in range(N) for y in range(N)): return None
        return f
    auts = [f for ia in range(N) for ib in range(N) if (f := extend(ia, ib))]
    say(f"A5 merged class of {len(merged)} = true classes {len(cA)} + {len(cB)}; table symmetries {len(auts)}, swapping them {sum(1 for f in auts if f[next(iter(cA))] in cB)}")
    extra = {'a': a_id, 'A': inv[a_id]}; part2 = list(part); tried = 0; first = None
    for L in range(2, 5):
        for w in (''.join(p) for p in itertools.product('xXyYaA', repeat=L)):
            if not ('x' in w or 'X' in w) or not ('a' in w or 'A' in w) or not G['reduced'](w): continue
            f = G['feature'](w, extra); tried += 1; new = [p + (v,) for p, v in zip(part2, f)]
            gain = unresolved(part2) - unresolved(new)
            rows.append(dict(case="A5 escape", stage="tests using named a", try_no=tried, word=w, pairs_resolved=gain, kept=gain > 0, unresolved_after=unresolved(new if gain > 0 else part2)))
            if gain > 0: first = (w, sorted(Counter(new).values())); break
        if first: break
    say(f"escape: greedy's first named test {first[0]} -> class sizes {first[1]}")
    f = G['feature']('YayX', extra); p3 = [p + (v,) for p, v in zip(part, f)]
    ok = all((p3[i] == p3[j]) == (true[i] == true[j]) for i in range(N) for j in range(N))
    order = [''.join(w) for L in range(2, 5) for w in itertools.product('xXyYaA', repeat=L) if (('x' in w or 'X' in w) and ('a' in w or 'A' in w) and G['reduced'](''.join(w)))]
    say(f"meaningful test YayX gives the true classes: {ok}; its position {order.index('YayX')+1} of {len(order)}")
    save("e2_group_trace.csv", rows)

# =====================================================================
# Shared graph machinery
# =====================================================================
def adj_from_nx(G): return nx.to_numpy_array(nx.convert_node_labels_to_integers(G), dtype=np.int64)
def rook(): return adj_from_nx(nx.cartesian_product(nx.complete_graph(4), nx.complete_graph(4)))
def shrikhande():
    V = [(i, j) for i in range(4) for j in range(4)]; D = {(0,1),(0,3),(1,0),(3,0),(1,1),(3,3)}
    return np.array([[1 if ((v[0]-u[0]) % 4, (v[1]-u[1]) % 4) in D else 0 for v in V] for u in V], dtype=np.int64)
def latin_graph(L):
    n = len(L); V = [(r, c) for r in range(n) for c in range(n)]
    return np.array([[1 if (i != j and (u[0] == v[0] or u[1] == v[1] or L[u[0]][u[1]] == L[v[0]][v[1]])) else 0
                      for j, v in enumerate(V)] for i, u in enumerate(V)], dtype=np.int64)
def cyclic(n): return [[(i + j) % n for j in range(n)] for i in range(n)]
def s3_table():
    els = list(itertools.permutations(range(3))); idx = {p: i for i, p in enumerate(els)}
    return [[idx[tuple(q[p[k]] for k in range(3))] for q in els] for p in els]
def random_latin(n, seed):
    rng = random.Random(seed); L = [[None]*n for _ in range(n)]
    def fill(pos):
        if pos == n*n: return True
        r, c = divmod(pos, n)
        opts = [s for s in range(n) if all(L[r][k] != s for k in range(c)) and all(L[k][c] != s for k in range(r))]
        rng.shuffle(opts)
        for s in opts:
            L[r][c] = s
            if fill(pos + 1): return True
        L[r][c] = None
        return False
    fill(0); return L
def intercalates(L):
    n = len(L); return sum(1 for r1, r2 in itertools.combinations(range(n), 2) for c1, c2 in itertools.combinations(range(n), 2)
                           if L[r1][c1] == L[r2][c2] and L[r1][c2] == L[r2][c1])
def isotope(L, seed):
    rng = random.Random(seed); n = len(L); pr, pc, ps = [rng.sample(range(n), n) for _ in range(3)]
    M = [[ps[L[pr[r]][pc[c]]] for c in range(n)] for r in range(n)]; return [list(x) for x in zip(*M)]
def union(G1, G2, m1=None, m2=None, seed_name=""):
    n1 = len(G1); n = n1 + len(G2)
    U = np.zeros((n, n), dtype=np.int64); U[:n1, :n1] = G1; U[n1:, n1:] = G2
    MK = np.concatenate([m1 if m1 is not None else np.zeros(n1, np.int64), m2 if m2 is not None else np.zeros(len(G2), np.int64)])
    side = np.concatenate([np.zeros(n1, int), np.ones(len(G2), int)])
    perm = np.random.RandomState(sum(map(ord, seed_name))).permutation(n)
    return U[np.ix_(perm, perm)], MK[perm], side[perm]
def cr_rounds(A, init, r):
    col = list(init)
    for _ in range(r):
        sig = [(col[i], tuple(sorted(col[j] for j in np.nonzero(A[i])[0]))) for i in range(len(A))]
        m = {s: k for k, s in enumerate(sorted(set(sig)))}; col = [m[s] for s in sig]
    return col
def wl2(A, mk):
    n = len(A); C = np.where(np.eye(n, dtype=bool), 2 + 2*mk[:, None] * np.eye(n, dtype=np.int64), A).astype(np.int64)
    rounds = 0; ncol = len(np.unique(C))
    while True:
        rounds += 1; K = C.max() + 1; sigs = {}; newC = np.zeros_like(C)
        for x in range(n):
            Pm = C[x][:, None] * K + C
            for y in range(n):
                newC[x, y] = sigs.setdefault((int(C[x, y]), tuple(np.sort(Pm[:, y]).tolist())), len(sigs))
        if len(sigs) == ncol: return C, rounds
        C, ncol = newC, len(sigs)
def arity_sig(C, verts, k, detail=False):
    """Reify every k-point group; sort groups by their pair colours (both directions); count per point by its links."""
    B = int(C.max()) + 1; B2 = B * B
    Cg = C[np.ix_(verts, verts)]; m = len(verts)
    S = np.array(list(itertools.combinations(range(m), k)), dtype=np.int64)
    pr = list(itertools.combinations(range(k), 2))
    pairs = [np.minimum(Cg[S[:, i], S[:, j]], Cg[S[:, j], S[:, i]]) * B + np.maximum(Cg[S[:, i], S[:, j]], Cg[S[:, j], S[:, i]]) for i, j in pr]
    tcode = (np.sort(np.stack(pairs, 1), 1) * (B2 ** np.arange(len(pr), dtype=object))).sum(1)   # Python ints: no overflow
    out, per = [], []
    for x in range(m):
        prof = (np.sort(Cg[x][S] * B + Cg[S, x], 1).astype(object) * (B2 ** np.arange(k, dtype=object))).sum(1)
        keys = tcode * (B2 ** k) + prof
        cnt = Counter(keys.tolist()); per.append(cnt); out.append(frozenset(cnt.items()))
    return (Counter(out), len(S) * m, per, B) if detail else (Counter(out), len(S) * m)

# =====================================================================
# E3  Rook vs Shrikhande: relation moves fail, triangles as objects succeed
# =====================================================================
def e3():
    say("\n===== E3: rook 4x4 vs Shrikhande =====")
    A, _, truth = union(rook(), shrikhande(), seed_name="E3")
    n = len(A); rows = []
    cross = lambda part: sum(1 for i in range(n) for j in range(i+1, n) if truth[i] != truth[j] and part[i] == part[j])
    I = np.eye(n, dtype=np.int64); J = np.ones((n, n), dtype=np.int64)
    base = {'A': A, 'N': J - I - A, 'I': I}; exprs = dict(base); seen = {M.tobytes() for M in exprs.values()}; frontier = dict(base)
    for _ in range(2):
        new = {}
        for (p, P), (q, Q) in itertools.product(list(exprs.items()), list(frontier.items())):
            for nm, M in ((f"({p}.{q})", P @ Q), (f"({p}&{q})", P * Q), (f"exists({p}.{q})", (P @ Q > 0).astype(np.int64))):
                if M.tobytes() not in seen and len(new) < 4000: seen.add(M.tobytes()); new[nm] = M
        exprs.update(new); frontier = new
    part = [()]*n; tried = 0
    for nm, M in exprs.items():
        for kind, vals in (("diagonal", [int(M[i, i]) for i in range(n)]), ("row total", [int(M[i].sum()) for i in range(n)]),
                           ("row profile", [tuple(sorted(M[i].tolist())) for i in range(n)])):
            tried += 1; new = [p + (v,) for p, v in zip(part, vals)]; gain = unresolved(part) - unresolved(new)
            rows.append(dict(stage="level 1", test=f"{kind} of {nm}", pairs_resolved=gain, kept=gain > 0))
            if gain > 0: part = new
    say(f"level 1: {len(exprs)} relations, {tried} tests, cross pairs unresolved {cross(part)} of 256")
    C, _ = wl2(A, np.zeros(n, np.int64)); w2 = [(int(C[v, v]), tuple(sorted(Counter(C[v].tolist()).items()))) for v in range(n)]
    say(f"2-WL cross pairs unresolved: {cross(w2)}")
    tris = [T for T in itertools.combinations(range(n), 3) if A[T[0], T[1]] and A[T[0], T[2]] and A[T[1], T[2]]]
    say(f"level 2: {len(tris)} triangles reified")
    for nm, rel in [("is a corner", lambda x, T: x in T)] + [(f"touches exactly {k} corners", (lambda k: lambda x, T: x not in T and int(A[x, list(T)].sum()) == k)(k)) for k in range(4)]:
        vals = [sum(1 for T in tris if rel(x, T)) for x in range(n)]
        g = {s: sorted(set(v for v, t in zip(vals, truth) if t == s)) for s in (0, 1)}
        new = [p + (v,) for p, v in zip(part, vals)]; gain = unresolved(part) - unresolved(new)
        rows.append(dict(stage="level 2 triangles", test=f"count triangles x {nm}", pairs_resolved=gain, kept=gain > 0))
        say(f"  triangles x {nm}: rook {g[0]}, Shrikhande {g[1]}")
        if gain > 0: part = new
    say(f"cross pairs unresolved after level 2: {cross(part)}")
    save("e3_graph_trace.csv", rows)

# =====================================================================
# E4  Battery: escalate group size when the width witness says 'too narrow'
# =====================================================================
L5a = cyclic(5); L5b = next(random_latin(5, s) for s in range(1000) if intercalates(random_latin(5, s)) > 0)
Z6, S3, R1, R2 = cyclic(6), s3_table(), random_latin(6, 101), random_latin(6, 202)
def e4():
    say("\n===== E4: battery of 2-WL-equivalent pairs, automatic group reification =====")
    say("hidden intercalate counts:", {k: intercalates(v) for k, v in dict(L5a=L5a, L5b=L5b, Z6=Z6, S3=S3, R1=R1, R2=R2).items()})
    battery = [("rook 4x4 vs Shrikhande", rook(), shrikhande()), ("Latin 5: cyclic vs other", latin_graph(L5a), latin_graph(L5b)),
               ("Latin 6: Z6 vs S3", latin_graph(Z6), latin_graph(S3)), ("Latin 6: Z6 vs R1", latin_graph(Z6), latin_graph(R1)),
               ("Latin 6: S3 vs R1", latin_graph(S3), latin_graph(R1)), ("Latin 6: R1 vs R2", latin_graph(R1), latin_graph(R2)),
               ("CONTROL: R1 vs relabelled copy", latin_graph(R1), latin_graph(isotope(R1, 5))),
               ("CONTROL: S3 vs relabelled copy", latin_graph(S3), latin_graph(isotope(S3, 9)))]
    res, seprows = [], []
    for name, G1, G2 in battery:
        A, _, side = union(G1, G2, seed_name=name); n = len(A)
        pieces = [list(np.nonzero(side == s)[0]) for s in (0, 1)]
        C, _ = wl2(A, np.zeros(n, np.int64))
        cname = lambda c: (lambda p: "same point" if p[0] == p[1] else ("joined" if A[p[0], p[1]] else "not joined"))(np.argwhere(C == c)[0])
        lvl1 = [Counter(tuple(sorted(Counter(C[x][p]).items())) for x in p) for p in pieces]
        outcome, level, seps, work = None, None, [], 0
        if lvl1[0] != lvl1[1]: outcome, level = "separated", "level 1"
        else:
            for k in (3, 4):
                s0, w0, per0, B = arity_sig(C, pieces[0], k, True); s1, w1, per1, _ = arity_sig(C, pieces[1], k, True); work += w0 + w1
                if s0 != s1:
                    outcome, level = "separated", f"groups of {k}"
                    for key in set().union(*per0, *per1):
                        v0 = sorted(d.get(key, 0) for d in per0); v1 = sorted(d.get(key, 0) for d in per1)
                        if v0 != v1:
                            B2 = B * B; t = key // B2**k
                            prof = [((key // B2**i) % B2) // B for i in range(k)]; tc = [((t // B2**i) % B2) // B for i in range(k*(k-1)//2)]
                            desc = f"groups of {k} with pairs [{', '.join(cname(c) for c in tc)}], point's links [{', '.join(cname(c) for c in prof)}]"
                            seps.append(dict(pair=name, presence=(max(v0) == 0 or max(v1) == 0), test=desc, piece1_values=str(sorted(set(v0))), piece2_values=str(sorted(set(v1)))))
                    break
            if outcome is None: outcome, level = "not separated up to 4", "-"
        seps.sort(key=lambda d: (not d['presence'], d['test'])); seprows += seps
        res.append(dict(pair=name, outcome=outcome, level=level, separating_tests=len(seps), presence_tests=sum(d['presence'] for d in seps), point_group_checks=work))
        say(f"{name}: {outcome} ({level}); separating tests {len(seps)}, presence {sum(d['presence'] for d in seps)}; checks {work:,}")
    for name, G1, G2 in battery:
        if name.startswith("CONTROL"):
            say(f"  networkx isomorphic, {name}: {nx.vf2pp_is_isomorphic(nx.from_numpy_array(G1), nx.from_numpy_array(G2))}")
    save("e4_battery_results.csv", res); save("e4_separating_tests.csv", seprows)

# =====================================================================
# E5 / E6  Move choice: table policy vs naive ladder; then derived elimination
# =====================================================================
P = adj_from_nx(nx.petersen_graph())
def marks(n, pts): m = np.zeros(n, dtype=np.int64); m[list(pts)] = 1; return m
def tree(at): G = nx.path_graph(9); G.add_edge(at, 9); return adj_from_nx(G)
CASES = [("Trees: same degrees, pendant moved", tree(2), tree(3), None, None, "ITERATE"),
         ("Rook 4x4 vs Shrikhande", rook(), shrikhande(), None, None, "WIDEN"),
         ("Latin 6: Z6 vs S3", latin_graph(Z6), latin_graph(S3), None, None, "WIDEN"),
         ("Petersen: marked joined pair vs marked unjoined pair", P, P, marks(10, [0, 1]), marks(10, [0, 2]), "NAME"),
         ("CONTROL: Latin R1 vs relabelled copy", latin_graph(R1), latin_graph(isotope(R1, 5)), None, None, "SAME"),
         ("CONTROL: Petersen joined pair vs another joined pair", P, P, marks(10, [0, 1]), marks(10, [1, 2]), "SAME")]
class Instance:
    def __init__(s, name, G1, G2, m1, m2):
        s.A, s.MK, side = union(G1, G2, m1, m2, seed_name=name); s.n = len(s.A); s.E2 = int(s.A.sum())
        s.pieces = [list(np.nonzero(side == t)[0]) for t in (0, 1)]; s.has_marks = bool(s.MK.any()); s.cache = {}; s.searches = 0
    def evaluate(s, k, r, use_marks):
        mk = s.MK if use_marks else np.zeros(s.n, np.int64); p0, p1 = s.pieces
        if k == 1:
            col = cr_rounds(s.A, mk.tolist(), r); nxt = cr_rounds(s.A, mk.tolist(), r + 1)
            return Counter(col[i] for i in p0) != Counter(col[i] for i in p1), (r + 1) * (s.E2 + s.n), len(set(nxt)) == len(set(col))
        C, rr = wl2(s.A, mk)
        if k == 2:
            sm = lambda v: (int(C[v, v]), tuple(sorted(Counter(C[v].tolist()).items())))
            return Counter(sm(i) for i in p0) != Counter(sm(i) for i in p1), rr * s.n**3, True
        a0, w0 = arity_sig(C, p0, k); a1, w1 = arity_sig(C, p1, k)
        return a0 != a1, rr * s.n**3 + w0 + w1, True
    def symmetric(s, reads):
        key = frozenset(reads)
        if key not in s.cache:
            s.searches += 1; gs = []
            for p in s.pieces:
                G = nx.from_numpy_array(s.A[np.ix_(p, p)])
                nx.set_node_attributes(G, {j: int(s.MK[v]) if "marks" in reads else 0 for j, v in enumerate(p)}, "mark"); gs.append(G)
            s.cache[key] = nx.vf2pp_is_isomorphic(gs[0], gs[1], node_label="mark")
        return s.cache[key]
def run_policy(name, G1, G2, m1, m2, policy):
    X = Instance(name, G1, G2, m1, m2); k, r, use, hist, work = 1, 1, False, [], 0
    while True:
        sep, w, stable = X.evaluate(k, r, use); work += w
        if sep: return dict(outcome="SEPARATED", moves=" > ".join(hist) or "none", work=work, symmetry_searches=X.searches)
        if policy == "table":
            if not stable: hist.append("ITERATE"); r += 1; continue
            if X.symmetric({"joins"} | ({"marks"} if use else set())):
                if X.has_marks and not use: hist.append("NAME"); use, k, r = True, 1, 1; continue
                return dict(outcome="SAME (symmetry proof)", moves=" > ".join(hist) or "none", work=work, symmetry_searches=X.searches)
            if k < 4: hist.append("WIDEN"); k += 1; continue
            if X.has_marks and not use: hist.append("NAME"); use, k, r = True, 1, 1; continue
            return dict(outcome="UNDECIDED", moves=" > ".join(hist), work=work, symmetry_searches=X.searches)
        if k == 1 and not stable: hist.append("ITERATE"); r += 1; continue
        if k < 4: hist.append("WIDEN"); k += 1; continue
        if X.has_marks and not use: hist.append("NAME"); use, k, r = True, 1, 1; continue
        return dict(outcome="NOT SEPARATED (no proof)", moves=" > ".join(hist), work=work, symmetry_searches=0)
def e5():
    say("\n===== E5: table policy vs naive ladder =====")
    rows = []
    for name, G1, G2, m1, m2, pred in CASES:
        for pol in ("table", "naive"):
            r = run_policy(name, G1, G2, m1, m2, pol); r = dict(case=name, policy=pol, predicted=pred, **r); rows.append(r)
            say(f"[{pol}] {name}: {r['moves']} | {r['outcome']} | work {r['work']:,}")
    save("e5_move_choice.csv", rows)
def derived(name, G1, G2, m1, m2):
    X = Instance(name, G1, G2, m1, m2); active = {"joins"}; k, r, spec_done = 1, 1, False; log, work = [], 0
    sep, w, stable = X.evaluate(k, r, False); work += w
    while not sep:
        reads = set(active); cands = []
        if k == 1:
            if stable: log.append("ITERATE out (fixpoint)")
            elif X.symmetric(reads): log.append("ITERATE out (symmetry)")
            else: cands.append((X.E2 + X.n, "ITERATE"))
        if k < 4:
            if X.symmetric(reads): log.append("WIDEN out (symmetry preserves its reads)")
            else: m = len(X.pieces[0]); cands.append((X.n**3 if k == 1 else 2 * comb(m, k + 1) * m, "WIDEN"))
        if not spec_done:
            if X.symmetric({"joins"}): log.append("SPECTRUM out (symmetry)")
            else: cands.append((X.n**3, "SPECTRUM"))
        if X.has_marks and "marks" not in active:
            if X.symmetric(active | {"marks"}): log.append("NAME out (symmetry)")
            else: cands.append((X.E2 + X.n, "NAME"))
        if not cands:
            v = "SAME (symmetry proof)" if X.symmetric(active | ({"marks"} if X.has_marks else set())) else "UNDECIDED"
            return dict(outcome=v, steps=" > ".join(log), work=work, symmetry_searches=X.searches)
        cost, mv = min(cands); log.append(f"{mv} chosen from {sorted(c[1] for c in cands)}")
        if mv == "ITERATE": r += 1
        elif mv == "WIDEN": k += 1
        elif mv == "NAME": active.add("marks"); k, r = 1, 1
        else:
            spec_done = True; work += X.n**3
            ev = [np.round(np.sort(np.linalg.eigvalsh(X.A[np.ix_(p, p)].astype(float))), 6) for p in X.pieces]
            if not np.array_equal(ev[0], ev[1]):
                log.append("SPECTRUM separated"); return dict(outcome="SEPARATED (eigenvalues)", steps=" > ".join(log), work=work, symmetry_searches=X.searches)
            log.append("SPECTRUM failed"); continue
        sep, w, stable = X.evaluate(k, r, "marks" in active); work += w
    return dict(outcome="SEPARATED", steps=" > ".join(log), work=work, symmetry_searches=X.searches)
def e6():
    say("\n===== E6: engine derives which moves a witness rules out =====")
    rows = []
    cases = CASES + [("NEW: 6-cycle vs two triangles", adj_from_nx(nx.cycle_graph(6)), adj_from_nx(nx.disjoint_union(nx.cycle_graph(3), nx.cycle_graph(3))), None, None, "SPECTRUM")]
    for name, G1, G2, m1, m2, pred in cases:
        r = dict(case=name, predicted=pred, **derived(name, G1, G2, m1, m2)); rows.append(r)
        say(f"{name}: {r['outcome']} | {r['steps'] or 'immediate'} | work {r['work']:,}")
    save("e6_derived_moves.csv", rows)

if __name__ == "__main__":
    t0 = time.time()
    for f in (e1, e2, e3, e4, e5, e6):
        t = time.time(); f(); say(f"[{f.__name__} took {time.time() - t:.1f} s]")
    say(f"\nAll experiments finished in {time.time() - t0:.1f} s")
    LOG.close()
