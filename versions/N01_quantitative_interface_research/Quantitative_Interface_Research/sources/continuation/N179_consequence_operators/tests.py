"""N179 executable checks of the general theorems on random finite consequence systems (seeded).
Finite checks illustrate and test the proofs in N179_RESEARCH_NOTE.md; they are not the proofs."""
import random, json, time, itertools
import sympy as sp
from consequence import *

rng = random.Random(179); out = {}; t0 = time.time()
rs = lambda M, p=0.6: frozenset(m for m in M if rng.random() < p)

# ---- T1: hidden overlap is empty iff the alphabet hull commutes with intersection
c = dict(cases=0, overlap_nonempty=0, iff_holds=0, inside_alphabet_cases=0, inside_alphabet_overlap=0)
for _ in range(600):
    n = rng.randint(4, 9); M = frozenset(range(n))
    T = [rs(M) for _ in range(rng.randint(1, 3))]; U = [rs(M) for _ in range(rng.randint(1, 3))]
    A = [rs(M, 0.7) for _ in range(rng.randint(1, 6))]
    O = overlap(T, U, M, A); KT, KU = Mod(T, M), Mod(U, M)
    commute = hull(KT & KU, M, A) == hull(KT, M, A) & hull(KU, M, A)
    c['cases'] += 1; c['overlap_nonempty'] += bool(O); c['iff_holds'] += ((not O) == commute)
    A2 = A + T + U  # hypotheses expressible in the alphabet: corollary says no overlap
    c['inside_alphabet_cases'] += 1; c['inside_alphabet_overlap'] += bool(overlap(T, U, M, A2))
out['T1_hull_commutation'] = c

# ---- T1': linear alphabet filtration  W(T)+W(U) <= Cl_A <= W(TU): rule gap and alphabet gap
grid = [p for p in itertools.product(range(3), repeat=2)]
mons = [lambda m: 1, lambda m: m[0], lambda m: m[1], lambda m: m[0] * m[1], lambda m: m[0] ** 2, lambda m: m[1] ** 2]
fil = dict(cases=0, ordered=0, rule_gap_only=0, alphabet_gap_only=0, both=0, none=0)
for _ in range(150):
    M = frozenset(grid); phi = rng.sample(mons, rng.randint(2, 4))
    T = [rs(M, 0.6)]; U = [rs(M, 0.6)]
    d = linear_overlap_filtration(T, U, M, phi)
    fil['cases'] += 1; fil['ordered'] += d['sum'] <= d['closure'] <= d['joint']
    rg, ag = d['closure'] - d['sum'], d['joint'] - d['closure']
    fil['rule_gap_only' if rg and not ag else 'alphabet_gap_only' if ag and not rg else 'both' if rg and ag else 'none'] += 1
# the N172 example x<=0, x>=0 with alphabet {x}
M1 = frozenset([(-1,), (0,), (1,)]); phi1 = [lambda m: m[0]]
fil['x_le0_x_ge0'] = linear_overlap_filtration([frozenset([(-1,), (0,)])], [frozenset([(0,), (1,)])], M1, phi1)
# constructed rule gap: sparse model set (no model realises the vector (1,1,0) in U_T n U_U)
M2 = frozenset(['a', 'b', 'c', 'd']); vec = dict(a=(1, 0, 0), b=(0, 1, 0), c=(1, 1, 1), d=(0, 0, 1))
phi2 = [lambda m, i=i: vec[m][i] for i in range(3)]
fil['constructed_rule_gap'] = linear_overlap_filtration([frozenset('ab')], [frozenset('cd')], M2, phi2)
out['T1prime_linear_filtration'] = fil

# ---- T3: delta = synergy - redundancy (modular law), and the complete-alphabet corollary (synergy = 0)
dec = dict(cases=0, identity=0, synergy_pos=0, redundancy_pos=0, zero_delta_hidden_interaction=0, example=None)
full = dict(cases=0, synergy_zero=0, delta_nonpositive=0)
for _ in range(150):
    M = frozenset(grid); phi = rng.sample(mons, rng.randint(2, 5))
    T, U, V = [rs(M, 0.85)], [rs(M, 0.7)], [rs(M, 0.7)]
    r = mixed_decomposition(T, U, V, M, phi)
    dec['cases'] += 1; dec['identity'] += r['delta'] == r['synergy'] - r['redundancy']
    dec['synergy_pos'] += r['synergy'] > 0; dec['redundancy_pos'] += r['redundancy'] > 0
    if r['delta'] == 0 and r['synergy'] > 0:
        dec['zero_delta_hidden_interaction'] += 1; dec['example'] = dec['example'] or r
    ind = [(lambda q: (lambda m: 1 if m == q else 0))(q) for q in sorted(M)]  # complete alphabet: model indicators
    rf = mixed_decomposition(T, U, V, M, ind)
    full['cases'] += 1; full['synergy_zero'] += rf['synergy'] == 0; full['delta_nonpositive'] += rf['delta'] <= 0
# constructed: synergy in coordinate x and redundancy in coordinate y cancel exactly
G3 = frozenset(itertools.product((-1, 0, 1), repeat=2)); phi3 = [lambda m: m[0], lambda m: m[1]]
U3 = [frozenset(m for m in G3 if m[0] <= 0 and m[1] == 0)]; V3 = [frozenset(m for m in G3 if m[0] >= 0 and m[1] == 0)]
dec['constructed_cancellation'] = mixed_decomposition([G3], U3, V3, G3, phi3)
out['T3_synergy_redundancy'] = dec; out['T3_complete_alphabet'] = full

# ---- T2: load-bearing = intersection of all minimal sufficient subsets; relevance = union
lb = dict(cases=0, theorem_holds=0, relevant_not_necessary=0)
for _ in range(400):
    n = rng.randint(4, 8); M = frozenset(range(n))
    T = [rs(M, 0.7) for _ in range(rng.randint(2, 5))]
    phi_s = frozenset(Mod(T, M) | rs(M, 0.3))  # entailed by T by construction
    mins = minimal_sufficient(T, phi_s, M); nec = load_bearing(T, phi_s, M)
    inter = set(range(len(T))) if not mins else set.intersection(*[set(m) for m in mins])
    union = set().union(*[set(m) for m in mins]) if mins else set()
    lb['cases'] += 1; lb['theorem_holds'] += set(nec) == inter; lb['relevant_not_necessary'] += len(union) > len(nec)
out['T2_load_bearing'] = lb

# ---- T5: symmetry reduction (WLOG) for G-invariant theories and conclusions
sy = dict(cases=0, reduction_agrees=0, entailed=0)
for _ in range(300):
    n = rng.choice([6, 8, 9, 10]); M = list(range(n)); p = list(range(n)); rng.shuffle(p)
    act = lambda s, p=p: frozenset(p[m] for m in s)
    G = [list(range(n))]
    while True:
        q = [p[x] for x in G[-1]]
        if q == G[0]: break
        G.append(q)
    T = []
    for _ in range(rng.randint(1, 2)):
        s = rs(M, 0.8)
        for g in G: T.append(frozenset(g[m] for m in s))  # T closed under the group
    orbit = lambda m: {g[m] for g in G}
    phi_s = frozenset().union(*[orbit(m) for m in M if rng.random() < 0.7]) if M else frozenset()
    reps = []; seen = set()
    for m in M:
        if m not in seen: reps.append(m); seen |= orbit(m)
    KT = Mod(T, frozenset(M))
    direct = KT <= phi_s; reduced = frozenset(r for r in reps if r in KT) <= phi_s
    sy['cases'] += 1; sy['reduction_agrees'] += direct == reduced; sy['entailed'] += direct
out['T5_symmetry_reduction'] = sy
out['seconds'] = time.time() - t0
json.dump(out, open('results.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
