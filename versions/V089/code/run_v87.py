"""
V87 frozen mixed benchmark (13 December 2026). Frozen before any run on these problems.

Ten problems in the V86 format (elements + forbidden configurations), three groups:
  symmetric combinatorics : square-free grid 12x12, cap set F_3^5, binary code n=10 d=3, tile packing 2x3 on 10x10
  little/no symmetry      : 3-AP-free in 1..120, Sidon in 1..100, independent set G(200, 0.1), random 3-uniform hypergraph
  outside pure combinatorics: random exam timetable (40 courses, 8 slots), tile packing (also listed above)
Methods, T = 25 s each, seed 0, run one after another:
  engine : V86 generic engine; languages = all 1- and 2-generated subgroups when the found group has < 5000 elements,
           else generators + random elements + pairs (V86); stages split ALL of T: direct T/3, orbits T/3, repair T/3
           (direct T/2, repair T/2 when no symmetry is found)
  cpsat  : CP-SAT on  max sum x  s.t.  sum_{c} x <= |c|-1  for each configuration; 2 workers; reports its proved bound
  local  : the engine's repair (local search) alone, from an empty start, for all of T
Every answer is validated against the configuration list. Usage: python -B run_v87.py OUT
"""
import sys, os, json, time, random, itertools, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "..", "v86save", "V86", "code")): sys.path.insert(0, p)
import generic as G, v78_engine as V8, v79_engine as E9

T = 25.0

# ------------------------------------------------------------------ problems
def square_free(n=12):
    C = [(x*n+y, (x+d)*n+y, x*n+y+d, (x+d)*n+y+d) for x in range(n) for y in range(n) for d in range(1, n) if x+d < n and y+d < n]
    return G.Problem(f"square-free grid {n}x{n}", n*n, C)

def cap_set(k=5):
    pts = list(itertools.product(range(3), repeat=k)); ix = {p: i for i, p in enumerate(pts)}; C = []
    for a, b in itertools.combinations(range(len(pts)), 2):
        c = ix[tuple((-pts[a][t] - pts[b][t]) % 3 for t in range(k))]
        if c > b: C.append((a, b, c))
    return G.Problem(f"cap set F_3^{k}", len(pts), C)

def code(n=10, d=3):
    C = [(a, b) for a in range(2**n) for b in range(a+1, 2**n) if bin(a ^ b).count("1") < d]
    return G.Problem(f"binary code n={n} d={d}", 2**n, C)

def tiles(n=10, a=2, b=3):
    places = []
    for (h, w) in {(a, b), (b, a)}:
        for x in range(n-h+1):
            for y in range(n-w+1): places.append(frozenset((x+i)*n+y+j for i in range(h) for j in range(w)))
    C = [(i, j) for i, j in itertools.combinations(range(len(places)), 2) if places[i] & places[j]]
    return G.Problem(f"pack {a}x{b} tiles on {n}x{n}", len(places), C)

def ap_free(N=120):
    C = [(a-1, a+d-1, a+2*d-1) for a in range(1, N+1) for d in range(1, N) if a+2*d <= N]
    return G.Problem(f"3-AP-free in 1..{N}", N, C)

def sidon(N=100):
    by = {}
    for a, b in itertools.combinations_with_replacement(range(N), 2): by.setdefault(a+b, []).append((a, b))
    C = [p + q for prs in by.values() for p, q in itertools.combinations(prs, 2)]
    return G.Problem(f"Sidon set in 1..{N}", N, C)

def random_graph(n=200, p=0.1, seed=7):
    r = random.Random(seed)
    return G.Problem(f"independent set G({n},{p})", n, [(a, b) for a, b in itertools.combinations(range(n), 2) if r.random() < p])

def random_hyper(n=120, m=1200, seed=8):
    r = random.Random(seed); C = set()
    while len(C) < m: C.add(tuple(sorted(r.sample(range(n), 3))))
    return G.Problem(f"random 3-hypergraph n={n} m={m}", n, sorted(C))

def timetable(courses=40, slots=8, p=0.3, seed=9):
    """Elements are (course, slot). Forbidden: one course in two slots; two clashing courses in one slot."""
    r = random.Random(seed); clash = [(a, b) for a, b in itertools.combinations(range(courses), 2) if r.random() < p]
    e = lambda c, s: c*slots + s
    C = [(e(c, s), e(c, t)) for c in range(courses) for s, t in itertools.combinations(range(slots), 2)]
    C += [(e(a, s), e(b, s)) for a, b in clash for s in range(slots)]
    return G.Problem(f"exam timetable {courses} courses {slots} slots", courses*slots, C)

PROBLEMS = [("symmetric", square_free), ("symmetric", cap_set), ("symmetric", code), ("symmetric/outside", tiles),
            ("low-symmetry", ap_free), ("low-symmetry", sidon), ("low-symmetry", random_graph), ("low-symmetry", random_hyper),
            ("outside", timetable)]

# ------------------------------------------------------------------ methods
def languages_v87(P, gens, rng, cap=12, n_random=20):
    Gs = V8.close_group(gens, P.N, cap=5000) if gens else []
    if not gens or len(Gs) >= 5000: return V86_LANG(P, gens, rng, cap, n_random)
    I = tuple(range(P.N)); nt = [g for g in Gs if tuple(g) != I]; seen, langs = set(), []
    for c in [[g] for g in nt] + [[a, b] for a, b in itertools.combinations(nt, 2)]:
        orb = V8.orbits_of(c, P.N); key = tuple(map(tuple, orb))
        if len(orb) in (P.N, 1) or key in seen: continue
        seen.add(key); langs.append(orb)
    return langs
V86_LANG = G.languages

def engine(P, T, seed=0):
    clock = V8.Clock(T); log = []; trace = []
    rng_for = lambda name: random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))
    t0 = time.perf_counter(); gens, order = G.symmetry(P); langs = languages_v87(P, gens, rng_for("languages"))
    setup = time.perf_counter() - t0; rest = T - setup; k = 3 if langs else 2; slot = rest / k
    best, _ = V8.direct(P, slot, (), log, clock); trace.append(dict(stage="direct", value=len(best)))
    st = dict(searched=0, certified=0, implied=0, languages=0)
    if langs:
        b0 = len(best); best = G.orbit_stage(P, langs, best, time.perf_counter() + slot, log, clock, st)
        trace.append(dict(stage="orbits", value=len(best), gain=len(best) - b0))
    b0 = len(best); best = E9.repair(P, best, time.perf_counter() + slot, log, clock, rng_for("repair.local"))
    trace.append(dict(stage="repair", value=len(best), gain=len(best) - b0))
    st["languages"] = len(langs)
    return best, dict(group_order=order, setup_s=round(setup, 2), trace=trace, **st)

def local(P, T, seed=0):
    clock = V8.Clock(T); P.reset()
    return E9.repair(P, [], time.perf_counter() + T, [], clock, random.Random(seed)), {}

def cpsat(P, T, seed=0):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel(); x = [m.NewBoolVar(str(i)) for i in range(P.N)]
    for c in P.configs:
        if len(c) == 2: m.AddBoolOr([x[c[0]].Not(), x[c[1]].Not()])
        else: m.Add(sum(x[i] for i in c) <= len(c) - 1)
    m.Maximize(sum(x)); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = T; s.parameters.num_workers = 2
    s.parameters.random_seed = seed; st = s.Solve(m)
    S = [i for i in range(P.N) if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(x[i])]
    return S, dict(status=s.StatusName(st), bound=int(s.BestObjectiveBound()))

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for group, make in PROBLEMS:
        P = make(); row = dict(problem=P.name, group=group, elements=P.N, configurations=len(P.configs))
        for name, meth in (("engine", engine), ("cpsat", cpsat), ("local", local)):
            P.reset(); t0 = time.perf_counter(); S, info = meth(P, T)
            row[name] = len(S); row[name + "_valid"] = P.valid(S); row[name + "_info"] = info
            row[name + "_seconds"] = round(time.perf_counter() - t0, 1)
            json.dump(sorted(S), open(os.path.join(out, f"{name}_{make.__name__}.json"), "w"))
        open(os.path.join(out, "v87.jsonl"), "a").write(json.dumps(row) + "\n")
        print(P.name, "| engine", row["engine"], "cpsat", row["cpsat"], f"(bound {row['cpsat_info']['bound']}, {row['cpsat_info']['status']})",
              "local", row["local"], "| group", row["engine_info"]["group_order"], "langs", row["engine_info"]["languages"],
              "| trace", [(t["stage"], t["value"]) for t in row["engine_info"]["trace"]],
              "| valid", row["engine_valid"] and row["cpsat_valid"] and row["local_valid"], flush=True)
