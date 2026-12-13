"""V83 comparison: the V81 orbit stage vs the lattice-aware stage, same engine otherwise. python -B run_v83.py OUT"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v83_engine as E, v79_problems as PR
CASES = [("no3", 12), ("corner", 9), ("rect", 10), ("sidon2d", 9), ("rect", 13), ("corner", 12)]
MAKE = {"no3": PR.DEV["no3"], "corner": PR.EVAL["corner"], "sidon2d": PR.EVAL["sidon2d"], "rect": PR.RETEST["rect"]}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for kind, n in CASES:
    for lattice in (False, True):
        P = MAKE[kind](n); b, log, tr, st = E.engine(P, 20, lattice=lattice)
        row = dict(problem=kind, n=n, engine="lattice" if lattice else "v81", value=len(b), valid=P.valid(b),
                   orbit_gain=next(t["gain"] for t in tr if t["stage"] == "group.orbits"), **st)
        open(os.path.join(out, "v83.jsonl"), "a").write(json.dumps(row) + "\n"); print(row, flush=True)
