"""V81 engine: V80 with a separate random-number generator per move (fixes the V80 ablation confound)."""
import sys, os, time, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves_v79 as mv
import v79_engine as E9
from v78_engine import Clock, direct

def engine(P, T, disabled=frozenset(), seed=0):
    clock = Clock(T); log = []; trace = []; slot = T / 5
    rng_for = lambda name: random.Random(seed * 1_000_003 + zlib.crc32(name.encode()))
    f = mv.features(P.name, *P.spec)
    av, bl = mv.propose(f, disabled); av2, _ = mv.propose(dict(f, has_incumbent=True), disabled)
    execs = []
    if "quotient" in av and hasattr(P, "rule"): execs.append("quotient")
    if "change.multiplicative" in av and hasattr(P, "mrule"): execs.append("change.multiplicative")
    if "group.orbits" in av and (E9.pmaps(P, f["problem_symmetries"]) or P.kind == "cover"): execs.append("group.orbits")
    if "repair.local" in av2 and P.objective == "max": execs.append("repair.local")
    trace.append(dict(stage="compare.symmetry_gap", gap=f["gap"], available=av, executable=execs))
    best, _ = direct(P, slot, (), log, clock); trace.append(dict(stage="search.direct", value=len(best), seconds=round(clock.now(), 2)))
    for m in execs:
        t_end = time.perf_counter() + slot; before = len(best); rng = rng_for(m)
        if m == "quotient": best, _ = E9.quotient_move(P, t_end, best, log, clock, rng)
        elif m == "change.multiplicative": best = E9.change_multiplicative(P, t_end, best, log, clock)
        elif m == "group.orbits": best = E9.orbit_stage(P, f, best, t_end, log, clock, rng, "restrict.stabilizer" in av2)
        elif m == "repair.local": best = E9.repair(P, best, t_end, log, clock, rng)
        trace.append(dict(stage=m, value=len(best), gain=len(best) - before, seconds=round(clock.now(), 2)))
    return best, log, trace
