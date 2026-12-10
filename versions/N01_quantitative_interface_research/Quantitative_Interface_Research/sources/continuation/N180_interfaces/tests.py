"""N180 seeded finite checks of the interface theorems (they test the proofs in the note; they are not proofs)."""
import random, json, time, itertools
import sympy as sp
from interface import *

rng = random.Random(180); out = {}; t0 = time.time()
rel = lambda A, B, p: frozenset((a, b) for a in A for b in B if rng.random() < p)

# ---- I1: exchange through the interface (product semantics) and semantic interpolants
c = dict(cases=0, exchange_exact=0, inconsistent=0, interpolant_ok=0,
         background_cases=0, background_failures=0)
for _ in range(500):
    X, Z, Y = range(rng.randint(1, 5)), range(rng.randint(1, 5)), range(rng.randint(1, 5))
    RT, RU = rel(X, Z, 0.4), rel(Z, Y, 0.4)
    c['cases'] += 1
    c['exchange_exact'] += joint_x(RT, RU) == exchange_x(RT, proj_Z_U(RU))
    if not joint_x(RT, RU):
        c['inconsistent'] += 1
        KT = proj_Z_T(RT)  # interpolant candidate: T |= z in KT ; U u {z in KT} inconsistent
        c['interpolant_ok'] += not (KT & proj_Z_U(RU))
    B = rel(X, Y, 0.6)
    c['background_cases'] += 1
    c['background_failures'] += joint_x(RT, RU, B) != (exchange_x(RT, proj_Z_U(RU)) & frozenset(x for (x, _) in B) if B else frozenset()) \
        and joint_x(RT, RU, B) != exchange_x(RT, proj_Z_U(RU))
# constructed background failure: T: x = 0, U: y = 1, background x = y, one-point interface
RT0 = frozenset([(0, 0)]); RU0 = frozenset([(0, 1)]); B0 = frozenset([(0, 0), (1, 1)])
c['constructed_background'] = dict(joint=sorted(joint_x(RT0, RU0, B0)), via_interface=sorted(exchange_x(RT0, proj_Z_U(RU0))))
out['I1_exchange'] = c

# ---- I2: T-sufficient interface alphabets = those expressing every T-closed set
s = dict(cases=0, criterion_iff=0, incompat_sufficient=0, closed_count_eq_residual=0,
         irreducible_removal_breaks=0, irreducible_tested=0, sufficient_random=0)
for _ in range(250):
    X, Z = list(range(rng.randint(1, 4))), list(range(rng.randint(1, 5)))
    RT = rel(X, Z, 0.5)
    subsets = [frozenset(S) for r in range(len(Z) + 1) for S in itertools.combinations(Z, r)]
    closed = {closure_T(RT, Z, S) for S in subsets}
    residual = {image(RT, S) for S in subsets}  # N147 residual classes of the one-way task
    s['closed_count_eq_residual'] += len(closed) == len(residual)
    A = [S for S in subsets if rng.random() < 0.35]
    H = hull_from_alphabet(A, Z)
    sufficient = all(image(RT, H(S)) == image(RT, S) for S in subsets)
    criterion = all(H(C) == C for C in closed)
    s['cases'] += 1; s['criterion_iff'] += sufficient == criterion; s['sufficient_random'] += sufficient
    N = incompatibility_alphabet(RT, X, Z); AN = list(N.values())
    HN = hull_from_alphabet(AN, Z)
    s['incompat_sufficient'] += all(image(RT, HN(S)) == image(RT, S) for S in subsets)
    for x, a in N.items():  # meet-irreducible members: not an intersection of the other closed sets strictly above
        others = [b for b in AN if b != a and a < b]
        meet = frozenset(Z)
        for b in others: meet &= b
        if meet != a and a != frozenset(Z):
            s['irreducible_tested'] += 1
            Hm = hull_from_alphabet([b for b in closed if b != a], Z)
            s['irreducible_removal_breaks'] += not all(image(RT, Hm(S)) == image(RT, S) for S in subsets)
out['I2_sufficient_alphabet'] = s

# ---- I3: iterated exchange with restricted interface alphabets
def run_I3(kind, trials=300):
    r = dict(cases=0, sound=0, complete=0, one_round_complete=0, iterated_beats_one_round=0,
             expressible_side=0, expressible_side_complete_le2=0, max_rounds=0, joint_unsat=0, unsat_detected=0)
    for _ in range(trials):
        k = rng.choice([3, 4])
        Z = frozenset(itertools.product(range(k), repeat=2))
        H = make_box_H(Z, 2) if kind == 'box' else make_affine_H(Z)
        KT = frozenset(p for p in Z if rng.random() < 0.4); KU = frozenset(p for p in Z if rng.random() < 0.4)
        fix, rounds, hist = exchange(KT, KU, H, Z)
        true = H(KT & KU); one = H(KT) & H(KU)
        r['cases'] += 1; r['sound'] += true <= fix; r['complete'] += fix == true
        r['one_round_complete'] += one == true; r['iterated_beats_one_round'] += fix < one
        r['max_rounds'] = max(r['max_rounds'], rounds)
        if not (KT & KU): r['joint_unsat'] += 1; r['unsat_detected'] += not fix
        if H(KT) == KT or H(KU) == KU:
            r['expressible_side'] += 1
            r['expressible_side_complete_le2'] += (fix == true and (len(hist) <= 3))
    return r
out['I3_box_alphabet'] = run_I3('box'); out['I3_affine_alphabet'] = run_I3('affine', 150)
Z1 = frozenset((i,) for i in range(5)); H1 = make_box_H(Z1, 1)
KT1, KU1 = frozenset([(0,), (2,), (4,)]), frozenset([(1,), (3,)])
fix1, r1, hist1 = exchange(KT1, KU1, H1, Z1)
out['I3_constructed_iteration_needed'] = dict(one_round=sorted(H1(KT1) & H1(KU1)), history=[sorted(h) for h in hist1], fixpoint=sorted(fix1), rounds=r1)
Z2 = frozenset(itertools.product(range(2), repeat=2)); KT2, KU2 = frozenset([(0, 1), (1, 0)]), frozenset([(0, 0), (1, 1)])
out['I3_constructed_box_incomplete'] = dict(box_fixpoint=sorted(exchange(KT2, KU2, make_box_H(Z2, 2), Z2)[0]),
                                           affine_fixpoint=sorted(exchange(KT2, KU2, make_affine_H(Z2), Z2)[0]), joint=sorted(KT2 & KU2))

# ---- I4: linear interfaces: Goursat coupling dimension is the exact message size
L = dict(cases=0, goursat_symmetric=0, reduced_message_exact=0, message_le_c=0, zero_interface_needs_c=0, max_c=0)
for _ in range(120):
    nx, nz = rng.randint(1, 3), rng.randint(1, 3)
    V = sp.Matrix(nx + nz, rng.randint(1, nx + nz), lambda i, j: rng.randint(-2, 2)); V = colspace(V)
    if V.cols == 0: continue
    info = coupling(V, nx, nz)
    L['cases'] += 1; L['goursat_symmetric'] += info['cZ'] == info['cX']; L['max_c'] = max(L['max_c'], info['cZ'])
    P = colspace(sp.Matrix(nz, rng.randint(0, nz), lambda i, j: rng.randint(-2, 2))) if rng.random() < 0.8 else sp.zeros(nz, 0)
    Mmsg, kerM, _ = reduced_message(V, nx, P)
    L['reduced_message_exact'] += same_space(effect(V, nx, P), effect(V, nx, kerM))
    L['message_le_c'] += Mmsg.rows <= info['cZ']
    M0, _, _ = reduced_message(V, nx, sp.zeros(nz, 0))
    L['zero_interface_needs_c'] += M0.rows == info['cZ']
out['I4_linear_goursat'] = L
out['seconds'] = round(time.time() - t0, 2)
json.dump(out, open('results.json', 'w'), indent=1)
print(json.dumps(out, separators=(',', ':')))
