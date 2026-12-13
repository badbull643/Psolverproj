"""
V78 evaluation runner (frozen with PROTOCOL.md). Usage: python run_v78.py OUT_FOLDER PROBLEM [PROBLEM ...]
Writes one JSON line per run to OUT/runs_<problem>.jsonl and the best sets to OUT/sets/.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v78_engine as E

T = 60.0                                                       # seconds per run (frozen)
SIZES = {"costas": [10, 14, 18], "no3": [8, 12, 16], "gp": [30, 60, 120], "cover": [6, 7, 8]}
REFERENCE = {"costas": lambda n: n, "no3": lambda n: 2 * n, "cover": {6: 12, 7: 16, 8: 32}.get, "gp": None}
ABLATE = ["group.orbits", "restrict.stabilizer", "count.size_witness"]
T_REF = 300.0                                                  # exact reference search for geometric progressions

def time_to(log, target, objective):
    for t, v, lab in log:
        if (objective == "max" and v >= target) or (objective == "min" and v <= target): return t
    return None

def record(out, problem, size, policy, best, log, P, ref, seconds, trace=None):
    row = dict(problem=problem, size=size, policy=policy, value=len(best), valid=bool(best) and P.valid(best),
               reference=ref, reached=(ref is not None and ((P.objective == "max" and len(best) >= ref) or
                                                            (P.objective == "min" and 0 < len(best) <= ref))),
               time_to_reference=time_to(log, ref, P.objective) if ref is not None else None,
               time_to_best=log[-1][0] if log else None, seconds=round(seconds, 2), trace=trace)
    with open(os.path.join(out, f"runs_{problem}.jsonl"), "a") as fh: fh.write(json.dumps(row) + "\n")
    with open(os.path.join(out, "sets", f"{problem}_{size}_{policy}.json"), "w") as fh: json.dump(sorted(best), fh)
    print({k: v for k, v in row.items() if k != "trace"}, flush=True)
    return row

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(os.path.join(out, "sets"), exist_ok=True)
    for problem in sys.argv[2:]:
        for size in SIZES[problem]:
            P = E.make(problem, size)
            ref = REFERENCE[problem](size) if REFERENCE[problem] else None
            if problem == "gp":                                # exact reference, run separately before the policies
                t0 = time.perf_counter(); best, log = E.direct(P, T_REF); el = time.perf_counter() - t0
                ref = len(best)
                record(out, problem, size, "reference_exact" if el < T_REF - 5 else "reference_unproved", best, log, P, None, el)
            t0 = time.perf_counter(); best, log = E.direct(P, T); record(out, problem, size, "direct", best, log, P, ref, time.perf_counter() - t0)
            t0 = time.perf_counter(); best, log = E.specialist(P, T)
            if best is not None: record(out, problem, size, "specialist", best, log, P, ref, time.perf_counter() - t0)
            t0 = time.perf_counter(); best, log, trace = E.engine(P, T)
            record(out, problem, size, "engine", best, log, P, ref, time.perf_counter() - t0, trace)
            plan = next(s for s in trace if s["stage"] == "plan")["executable"]
            for move in ABLATE:
                if move not in plan: continue                  # no effect by construction; recorded in the plan
                t0 = time.perf_counter(); best, log, tr = E.engine(P, T, disabled=frozenset({move}))
                record(out, problem, size, f"engine_without_{move}", best, log, P, ref, time.perf_counter() - t0, tr)
