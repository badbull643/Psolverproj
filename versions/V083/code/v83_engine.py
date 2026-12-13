"""
V83 engine: one engine running both halves.
Construction half: the V81 engine (fixed slots, per-move seeds).
Implication half, inside the orbit stage: the subgroup languages form a lattice by containment (L_H is inside L_K
when every K-orbit lies inside one H-orbit). The engine searches the finest open language first. When a search
COMPLETES without beating the incumbent, that is a certificate that the language cannot improve the answer,
and by containment neither can any language inside it; those are skipped without search. Improvements raise
the target, which keeps every earlier certificate valid (a language below the old target is below the new one).
"""
import sys, os, time, random, zlib, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves_v79 as mv
import v79_engine as E9
import v78_engine as V8
from v78_engine import Clock, direct

def lattice_orbit_stage(P, f, best, t_end, log, clock, rng, stats):
    if P.kind == "cover": return E9.orbit_stage(P, f, best, t_end, log, clock, rng, True)
    G = V8.close_group(E9.pmaps(P, f["problem_symmetries"]), P.N); I = list(range(P.N))
    nontriv = [g for g in G if list(g) != I]
    seen, langs = set(), []
    for gens in [[g] for g in nontriv] + [[g, h] for g, h in itertools.combinations(nontriv, 2)]:
        orb = V8.orbits_of(gens, P.N); key = tuple(map(tuple, orb))
        if key in seen: continue
        seen.add(key); langs.append(orb)
    n = len(langs); block = []
    for orb in langs:
        m = {}
        for i, o in enumerate(orb):
            for x in o: m[x] = i
        block.append(m)
    inside = [[all(len({block[h][y] for y in ko}) == 1 for ko in langs[k]) for k in range(n)] for h in range(n)]   # L_h inside L_k
    status = {}
    while time.perf_counter() < t_end:
        open_ = [i for i in range(n) if i not in status]
        if not open_: break
        i = max(open_, key=lambda j: (len(langs[j]), -j))
        budget = max(0.5, (t_end - time.perf_counter()) / len(open_))
        t0 = time.perf_counter(); be = min(t_end, t0 + budget)
        cand = V8.max_search(P, langs[i], best, be, log, "group.orbits", clock)
        completed = time.perf_counter() < be - 0.01
        stats["searched"] += 1
        if len(cand) > len(best) and P.valid(cand):
            best = cand; status[i] = "improved"
        elif completed:
            status[i] = "certified"; stats["certified"] += 1
            for h in range(n):
                if h != i and inside[h][i] and h not in status: status[h] = "implied"; stats["implied"] += 1
        else:
            status[i] = "timeout"
    stats["languages"] = n
    return best

def engine(P, T, seed=0, lattice=True):
    clock = Clock(T); log = []; trace = []; slot = T / 5
    rng_for = lambda name: random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))
    f = mv.features(P.name, *P.spec)
    av, _ = mv.propose(f); av2, _ = mv.propose(dict(f, has_incumbent=True))
    execs = []
    if "quotient" in av and hasattr(P, "rule"): execs.append("quotient")
    if "change.multiplicative" in av and hasattr(P, "mrule"): execs.append("change.multiplicative")
    if "group.orbits" in av and (E9.pmaps(P, f["problem_symmetries"]) or P.kind == "cover"): execs.append("group.orbits")
    if "repair.local" in av2 and P.objective == "max": execs.append("repair.local")
    best, _ = direct(P, slot, (), log, clock); trace.append(dict(stage="search.direct", value=len(best)))
    stats = dict(searched=0, certified=0, implied=0, languages=0)
    for m in execs:
        t_end = time.perf_counter() + slot; before = len(best); rng = rng_for(m)
        if m == "quotient": best, _ = E9.quotient_move(P, t_end, best, log, clock, rng)
        elif m == "change.multiplicative": best = E9.change_multiplicative(P, t_end, best, log, clock)
        elif m == "group.orbits":
            best = lattice_orbit_stage(P, f, best, t_end, log, clock, rng, stats) if lattice else E9.orbit_stage(P, f, best, t_end, log, clock, rng, "restrict.stabilizer" in av2)
        elif m == "repair.local": best = E9.repair(P, best, t_end, log, clock, rng)
        trace.append(dict(stage=m, value=len(best), gain=len(best) - before))
    return best, log, trace, stats
