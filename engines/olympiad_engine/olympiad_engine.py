
# olympiad_engine.py -- general engine, fixed before reading BMO1 2026/27 problems 2-6.
# Input: a literal spec. Operations: direct evaluation, VARY each constant (restrict), NAME sequences
# from a fixed library, CHANGE REPRESENTATION of objects, and WITNESS search (invariants, relations,
# smallest determining feature set, image of that set, structure of optimal objects).
import itertools, math, time, collections
import multiprocessing as mp
from fractions import Fraction as Fr

# ---------- time-capped evaluation ----------
def timed(fn, cap):
    ctx = mp.get_context('fork'); r, w = ctx.Pipe(False)
    def tgt():
        try: w.send(('ok', fn()))
        except Exception as e: w.send(('err', repr(e)))
    p = ctx.Process(target=tgt); p.start()
    if r.poll(cap):
        try: st, v = r.recv()
        except EOFError: st, v = 'err', None
        p.join(1); return v if st == 'ok' else None
    p.kill(); p.join(); return None

def _ok(spec, o, c):
    t = spec.get('test'); return True if t is None else bool(t(o, **c))

def answer(spec, c):
    k = spec['kind']
    if k == 'count': return sum(1 for o in spec['objects'](**c) if _ok(spec, o, c))
    if k in ('max', 'min'):
        vals = [spec['value'](o, **c) for o in spec['objects'](**c) if _ok(spec, o, c)]
        if not vals: return None
        return max(vals) if k == 'max' else min(vals)
    if k == 'holds': return bool(spec['holds'](**c))
    if k == 'compute': return spec['compute'](**c)
    if k == 'solutions': return tuple(o for o in spec['objects'](**c) if _ok(spec, o, c))
    raise ValueError(k)

def good_objects(spec, c):
    k = spec['kind']
    S = [o for o in spec['objects'](**c) if _ok(spec, o, c)]
    if k in ('max', 'min') and S:
        vals = [spec['value'](o, **c) for o in S]; best = max(vals) if k == 'max' else min(vals)
        return [o for o, v in zip(S, vals) if v == best], S
    return S, None

# ---------- linear algebra over Q ----------
def solve(A, b):
    n = len(A[0]); M = [list(map(Fr, r)) + [Fr(x)] for r, x in zip(A, b)]
    row = 0; piv = []
    for col in range(n):
        p = next((i for i in range(row, len(M)) if M[i][col] != 0), None)
        if p is None: return None
        M[row], M[p] = M[p], M[row]
        for i in range(len(M)):
            if i != row and M[i][col] != 0:
                f = M[i][col] / M[row][col]; M[i] = [a - f * bb for a, bb in zip(M[i], M[row])]
        piv.append(row); row += 1
    return [M[i][n] / M[i][i] for i in range(n)]

def nullspace(A):
    m = len(A); n = len(A[0]); M = [list(map(Fr, r)) for r in A]; pivcols = []; row = 0
    for col in range(n):
        p = next((i for i in range(row, m) if M[i][col] != 0), None)
        if p is None: continue
        M[row], M[p] = M[p], M[row]; pv = M[row][col]; M[row] = [x / pv for x in M[row]]
        for i in range(m):
            if i != row and M[i][col] != 0:
                f = M[i][col]; M[i] = [a - f * bb for a, bb in zip(M[i], M[row])]
        pivcols.append(col); row += 1
        if row == m: break
    free = [j for j in range(n) if j not in pivcols]; basis = []
    for fj in free:
        v = [Fr(0)] * n; v[fj] = Fr(1)
        for i, pc in enumerate(pivcols): v[pc] = -M[i][fj]
        basis.append(v)
    return basis

# ---------- NAME: fixed library of sequence descriptions ----------
def _consec(seq):
    ks = sorted(seq); out = [ks[0]]
    for k in ks[1:]:
        if k == out[-1] + 1: out.append(k)
        else: break
    return out

def name_numeric(seq):
    """seq: dict int->number. Returns list of (complexity, description, predictor) consistent with ALL terms,
    with at least 2 terms beyond those used to fit."""
    ks = _consec(seq); a = [Fr(seq[k]) for k in ks]; N = len(ks); out = []
    if N < 4: return out
    if all(x == a[0] for x in a): out.append((0, f"constant {a[0]}", lambda v, c=a[0]: c))
    # polynomial
    for d in range(1, 7):
        if N < d + 3: break
        pts = list(zip(ks[:d + 1], a[:d + 1]))
        def P(x, pts=pts):
            s = Fr(0)
            for i, (xi, yi) in enumerate(pts):
                t = yi
                for j, (xj, _) in enumerate(pts):
                    if j != i: t *= Fr(x - xj, xi - xj)
                s += t
            return s
        if all(P(k) == y for k, y in zip(ks, a)):
            coeffs = solve([[Fr(k) ** e for e in range(d + 1)] for k in ks[:d + 1]], a[:d + 1])
            desc = "polynomial " + " + ".join(f"({c})*v^{e}" for e, c in enumerate(coeffs) if c != 0)
            for s_ in range(-4, 5):
                if all(Fr(math.comb(k + s_, d)) != 0 for k in ks[-2:]):
                    r = a[-1] / math.comb(ks[-1] + s_, d) if math.comb(ks[-1] + s_, d) else None
                    if r is not None and all(Fr(math.comb(k + s_, d)) * r == y for k, y in zip(ks, a) if k + s_ >= 0):
                        desc += f"  [= {r}*C(v{s_:+d},{d})]"; break
            out.append((d + 1, desc, P)); break
    # quasi-polynomial (depends on v mod m)
    for m in range(2, 5):
        for d in range(0, 4):
            ok = True; preds = {}
            for r in range(m):
                sub = [(k, y) for k, y in zip(ks, a) if k % m == r]
                if len(sub) < d + 2: ok = False; break
                pts = sub[:d + 1]
                def P(x, pts=pts):
                    s = Fr(0)
                    for i, (xi, yi) in enumerate(pts):
                        t = yi
                        for j, (xj, _) in enumerate(pts):
                            if j != i: t *= Fr(x - xj, xi - xj)
                        s += t
                    return s
                if not all(P(k) == y for k, y in sub): ok = False; break
                preds[r] = P
            if ok and N >= m * (d + 1) + 2:
                out.append((m * (d + 1) + 1, f"quasi-polynomial degree {d} by v mod {m}", lambda v, p=preds, m=m: p[v % m](v)))
                break
    # linear recurrence with constant term, order r
    for r in range(1, 4):
        if N < 2 * (r + 1) + 2: break
        A = [[a[i - j] for j in range(1, r + 1)] + [1] for i in range(r, 2 * r + 1)]
        b = [a[i] for i in range(r, 2 * r + 1)]
        co = solve(A, b)
        if co is None: continue
        if all(sum(co[j - 1] * a[i - j] for j in range(1, r + 1)) + co[r] == a[i] for i in range(r, N)):
            def R(v, co=co, ks=ks, a=a, r=r):
                vals = {k: y for k, y in zip(ks, a)}; k = ks[-1]
                if v in vals: return vals[v]
                while k < v:
                    k += 1; vals[k] = sum(co[j - 1] * vals[k - j] for j in range(1, r + 1)) + co[r]
                return vals[v]
            out.append((2 * r + 2, f"linear recurrence a(v)=" + " + ".join(f"({co[j-1]})a(v-{j})" for j in range(1, r + 1)) + f" + ({co[r]})", R)); break
    # hypergeometric: Q(v) a(v) = P(v) a(v-1), deg <= 2
    if N >= 9 and all(x != 0 for x in a):
        rows = [[a[i] * Fr(ks[i]) ** e for e in range(3)] + [-a[i - 1] * Fr(ks[i]) ** e for e in range(3)] for i in range(1, N)]
        ns = nullspace(rows)
        if len(ns) == 1:
            q = ns[0][:3]; p = ns[0][3:]
            def H(v, q=q, p=p, ks=ks, a=a):
                vals = {k: y for k, y in zip(ks, a)}; k = ks[-1]
                if v in vals: return vals[v]
                while k < v:
                    k += 1; Q = sum(q[e] * k ** e for e in range(3)); P = sum(p[e] * k ** e for e in range(3))
                    vals[k] = P * vals[k - 1] / Q
                return vals[v]
            out.append((7, f"hypergeometric a(v)/a(v-1) = ({p[0]}+{p[1]}v+{p[2]}v^2)/({q[0]}+{q[1]}v+{q[2]}v^2)", H))
    return sorted(out, key=lambda t: t[0])

def _isprime(v): return v > 1 and all(v % d for d in range(2, int(v ** .5) + 1))
BOOL_LIB = [
    ("always", lambda v: True), ("never", lambda v: False),
    ("v is prime", _isprime), ("v is a power of 2", lambda v: v > 0 and v & (v - 1) == 0),
    ("v is a perfect square", lambda v: v >= 0 and math.isqrt(v) ** 2 == v),
    ("v is odd", lambda v: v % 2 == 1), ("v is even", lambda v: v % 2 == 0),
]
def name_bool(seq):
    ks = sorted(seq); out = []
    if len(ks) < 6: return out
    for nm, f in BOOL_LIB:
        if all(bool(f(k)) == seq[k] for k in ks): out.append((1, nm, f))
    for m in range(3, 13):
        R = {k % m for k in ks if seq[k]}
        if len(ks) >= 2 * m and all((k % m in R) == seq[k] for k in ks):
            out.append((2, f"v mod {m} in {sorted(R)}", lambda v, m=m, R=R: v % m in R)); break
    for t in ks:
        if all(seq[k] == (k >= t) for k in ks) and 0 < ks.index(t) < len(ks) - 2:
            out.append((2, f"v >= {t}", lambda v, t=t: v >= t))
    T = [k for k in ks if seq[k]]
    if T and len(T) <= 3 and ks[-1] - T[-1] >= 4: out.append((3, f"only v in {T} (in range tested)", lambda v, T=T: v in T))
    return sorted(out, key=lambda t: t[0])

# ---------- CHANGE REPRESENTATION + generic features ----------
def otype(o):
    if isinstance(o, int): return 'int'
    if isinstance(o, tuple) and o and all(isinstance(x, tuple) for x in o): return 'grid'
    if isinstance(o, tuple) and all(isinstance(x, int) for x in o):
        if o and set(o) <= {0, 1}: return 'binary'
        if sorted(o) == list(range(min(o), min(o) + len(o))) and len(set(o)) == len(o) and list(o) != sorted(o): return 'perm'
        if list(o) == sorted(set(o)): return 'set'
        return 'seq'
    return 'other'

def set_feats(s, p=''):
    s = sorted(s); f = {}
    f[p+'size'] = len(s)
    if not s: return f
    mn, mx = s[0], s[-1]; f[p+'min'] = mn; f[p+'max'] = mx; f[p+'sum'] = sum(s); f[p+'range'] = mx - mn
    gaps = tuple(x for x in range(mn, mx + 1) if x not in set(s))
    f[p+'n_gaps_inside'] = len(gaps); f[p+'gaps_inside'] = gaps
    runs = 1 + sum(1 for a, b in zip(s, s[1:]) if b != a + 1); f[p+'n_runs'] = runs
    d = [b - a for a, b in zip(s, s[1:])]
    if d: f[p+'min_diff'] = min(d); f[p+'max_diff'] = max(d); f[p+'is_AP'] = int(len(set(d)) == 1)
    for m in (2, 3, 4): f[p+f'n_res0_mod{m}'] = sum(1 for x in s if x % m == 0); f[p+f'sum_mod{m}'] = sum(s) % m
    f[p+'all_same_parity'] = int(len({x % 2 for x in s}) == 1)
    f[p+'reflect_sym'] = int(sorted(mn + mx - x for x in s) == s)
    return f

def seq_feats(t, p=''):
    f = {p+'len': len(t), p+'sum': sum(t), p+'min': min(t), p+'max': max(t), p+'first': t[0], p+'last': t[-1],
         p+'n_distinct': len(set(t)), p+'n_ascents': sum(1 for a, b in zip(t, t[1:]) if b > a),
         p+'n_descents': sum(1 for a, b in zip(t, t[1:]) if b < a), p+'is_palindrome': int(tuple(t) == tuple(t[::-1])),
         p+'n_blocks': 1 + sum(1 for a, b in zip(t, t[1:]) if a != b), p+'alt_sum': sum(x * (-1) ** i for i, x in enumerate(t))}
    for m in (2, 3): f[p+f'sum_mod{m}'] = sum(t) % m
    return f

def feats(o):
    ty = otype(o)
    if ty == 'int':
        v = o; f = {'v': v, 'digitsum': sum(map(int, str(abs(v)))), 'ndiv': sum(1 for d in range(1, abs(v) + 1) if v % d == 0) if v else 0,
                    'is_prime': int(_isprime(v)), 'is_square': int(v >= 0 and math.isqrt(v) ** 2 == v)}
        for m in range(2, 7): f[f'mod{m}'] = v % m
        return f
    if ty == 'binary':   # change of representation: positions (1-based) of each colour
        f = seq_feats(o)
        f.update(set_feats([i + 1 for i, x in enumerate(o) if x == 1], 'ones.'))
        f.update(set_feats([i + 1 for i, x in enumerate(o) if x == 0], 'zeros.'))
        return f
    if ty == 'set': return set_feats(o)
    if ty == 'perm':
        f = seq_feats(o); n0 = min(o)
        f['fixed_points'] = sum(1 for i, x in enumerate(o) if x == i + n0)
        f['inversions'] = sum(1 for i in range(len(o)) for j in range(i + 1, len(o)) if o[i] > o[j])
        seen = set(); cyc = 0
        for i in range(len(o)):
            if i not in seen:
                cyc += 1; j = i
                while j not in seen: seen.add(j); j = o[j] - n0
        f['n_cycles'] = cyc; return f
    if ty == 'seq':
        f = seq_feats(o); f.update(set_feats(set(o), 'values.')); return f
    if ty == 'grid':
        flat = tuple(x for r in o for x in r); f = seq_feats(flat, 'cells.')
        f['row_sums_equal'] = int(len({sum(r) for r in o}) == 1); f['col_sums_equal'] = int(len({sum(c) for c in zip(*o)}) == 1)
        f['transpose_sym'] = int(tuple(zip(*o)) == o); f['rot180_sym'] = int(tuple(r[::-1] for r in o[::-1]) == o)
        return f
    return {}

# ---------- WITNESS search ----------
def witness(spec, csets, maxobj=4000, cap=20):
    """csets: list of constant dicts (small sizes). Returns invariants, relations, determining sets, images."""
    rep = {}
    def work():
        data = []
        for c in csets:
            G, All = good_objects(spec, c)
            if not G or len(G) > maxobj: continue
            data.append((c, [feats(o) for o in G], [feats(o) for o in (All or [])][:maxobj], G))
        return data
    data = timed(work, cap)
    if not data: return {'note': 'no small instance within limits'}
    names = sorted(set.intersection(*[set(F) for _, Fs, _, _ in data for F in Fs]))
    num = [n for n in names if all(isinstance(F[n], int) for _, Fs, _, _ in data for F in Fs)]
    pnames = [k for k in data[0][0] if not spec.get('bound_consts') or k not in spec['bound_consts']]
    # invariants: feature constant on good objects at each size (and not constant on all candidates)
    inv = []
    for n in names:
        if all(len({F[n] for F in Fs}) == 1 for _, Fs, _, _ in data):
            vals = [Fs[0][n] for _, Fs, _, _ in data]
            inv.append((n, vals))
    rep['invariants'] = inv
    # relations: f_i - f_j constant, or f_i - f_j equal to a constant of the problem
    rel = []
    for i, j in itertools.combinations(num, 2):
        ds = [{F[i] - F[j] for F in Fs} for _, Fs, _, _ in data]
        if all(len(d) == 1 for d in ds):
            dv = [d.pop() for d in ds]
            if len(set(dv)) == 1: rel.append(f"{i} - {j} = {dv[0]}")
            else:
                for pn in pnames:
                    if all(dv[t] == data[t][0][pn] for t in range(len(data))): rel.append(f"{i} - {j} = {pn}")
    rep['relations'] = rel[:40]
    # smallest determining feature set (injective on good objects at every size), and its image
    det = []
    for r in (1, 2, 3):
        for combo in itertools.combinations(names, r):
            if all(len({tuple(F[x] for x in combo) for F in Fs}) == len(Fs) for _, Fs, _, _ in data):
                det.append(combo)
        if det: break
    rep['determining_sets'] = det[:10]
    images = []
    for combo in det[:10]:
        flat = []
        for c, Fs, _, _ in data:
            img = set()
            for F in Fs:
                t = []
                for x in combo:
                    v = F[x]; t.extend(v if isinstance(v, tuple) else (v,))
                img.add(tuple(t))
            flat.append((c, img))
        desc = None
        for c, img in flat:
            L = {len(t) for t in img}
            if len(L) != 1: desc = None; break
            L = L.pop(); allv = [x for t in img for x in t]
            lo, hi = min(allv), max(allv)
            for cand, gen in (("all strictly increasing tuples", lambda: itertools.combinations(range(lo, hi + 1), L)),
                              ("all tuples in a box", lambda: itertools.product(*[sorted({t[i] for t in img}) for i in range(L)]))):
                if math.comb(hi - lo + 1, L) <= 200000 and set(gen()) == img:
                    d0 = f"{cand} of length {L} from {lo}..{hi}"; break
            else: d0 = None
            if d0 is None: desc = None; break
            desc = (desc or []) + [(c, d0)]
        if desc: images.append((combo, desc))
    rep['images'] = images
    return rep

# ---------- driver ----------
def run(spec, cap=4.0, maxv=16, budget=100):
    t0 = time.time(); R = {'name': spec['name'], 'kind': spec['kind']}
    consts = spec['consts']; actual = dict(consts)
    R['direct'] = timed(lambda: answer(spec, actual), min(cap * 3, 15))
    sweeps = {}
    for x in consts:
        if x in spec.get('bound_consts', ()): continue
        for mode in ('others_actual', 'diagonal', 'others_small'):
            if time.time() - t0 > budget * 0.6: break
            seq = {}; fails = 0
            for v in range(0, maxv + 1):
                if mode == 'others_actual': c = dict(actual); c[x] = v
                elif mode == 'diagonal': c = {k: (v if k not in spec.get('bound_consts', ()) else actual[k]) for k in consts}
                else: c = {k: (min(actual[k], 3) if k != x and k not in spec.get('bound_consts', ()) else actual[k]) for k in consts}; c[x] = v
                if time.time() - t0 > budget * 0.6: break
                r = timed(lambda: answer(spec, c), cap)
                if r is None:
                    fails += 1
                    if seq or fails >= 3: break
                    else: continue
                seq[v] = r
            if len(seq) >= 6: sweeps[(x, mode)] = seq
            if mode == 'others_actual' and len(seq) >= 8: break
    R['sweeps'] = {f"{x}|{m}": s for (x, m), s in sweeps.items()}
    named = {}
    for (x, m), seq in sweeps.items():
        vals = list(seq.values())
        if all(isinstance(v, bool) for v in vals): cand = name_bool(seq)
        elif all(isinstance(v, (int, Fr)) and not isinstance(v, bool) for v in vals): cand = name_numeric(seq)
        else: cand = []
        if cand:
            cx, desc, f = cand[0]; pred = None
            if m == 'others_actual' or (m == 'diagonal' and len(set(actual.values())) == 1):
                try: pred = f(actual[x])
                except Exception: pred = None
            named[f"{x}|{m}"] = {'formula': desc, 'alternatives': [d for _, d, _ in cand[1:3]], 'predicted_at_actual': pred}
    R['named'] = named
    if spec['kind'] in ('count', 'max', 'min', 'solutions'):
        smalls = []
        keys = [k for k in consts if k not in spec.get('bound_consts', ())]
        for v in range(3, 12):
            c = dict(actual)
            for k in keys: c[k] = min(actual[k], v) if len(keys) > 1 else v
            smalls.append(c)
        R['witness'] = witness(spec, smalls[:6]) if time.time() - t0 < budget else {'note': 'budget'}
    R['seconds'] = round(time.time() - t0, 1)
    return R
