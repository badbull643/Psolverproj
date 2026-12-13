"""V79a evaluation runner (frozen with PROTOCOL.md). Usage: python -B run_v79.py OUT PROBLEM [PROBLEM ...]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v79_engine as E9, v79_problems as PR, v78_engine as V8
T = 60.0; T_REF = 240.0; TOL = 0.1
SIZES = {"sidon2d": [6, 9, 12], "corner": [6, 9, 12], "msidon": [30, 60, 100], "code4": [8, 9, 10]}
LITERATURE = {"code4": {8: 16, 9: 20, 10: 40}}
ABLATE = ["quotient", "change.multiplicative", "group.orbits", "repair.local"]
def time_to(log, target):
    for t, v, lab in log:
        if v >= target: return t
    return None
def record(out, prob, size, policy, best, log, P, ref, seconds, trace=None, extra=None):
    row = dict(problem=prob, size=size, policy=policy, value=len(best), valid=bool(best) and P.valid(best), reference=ref,
               time_to_reference=time_to(log, ref) if ref else None, time_to_best=log[-1][0] if log else None,
               best_source=log[-1][2] if log else None, seconds=round(seconds, 2), trace=trace, **(extra or {}))
    with open(os.path.join(out, f"runs_{prob}.jsonl"), "a") as fh: fh.write(json.dumps(row) + "\n")
    with open(os.path.join(out, "sets", f"{prob}_{size}_{policy}.json"), "w") as fh: json.dump(sorted(best), fh)
    print({k: v for k, v in row.items() if k != "trace"}, flush=True)
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(os.path.join(out, "sets"), exist_ok=True)
    for prob in sys.argv[2:]:
        for size in SIZES[prob]:
            P = PR.EVAL[prob](size)
            if prob in LITERATURE: ref = LITERATURE[prob][size]; status = "literature"
            else:
                t0 = time.perf_counter(); best, log = V8.direct(P, T_REF); el = time.perf_counter() - t0
                ref = len(best); status = "exact" if el < T_REF - 5 else "unproved"
                record(out, prob, size, "reference", best, log, P, None, el, extra=dict(reference_status=status))
            t0 = time.perf_counter(); best, log = V8.direct(P, T); record(out, prob, size, "direct", best, log, P, ref, time.perf_counter() - t0)
            t0 = time.perf_counter(); best, log, tr = E9.engine(P, T); record(out, prob, size, "engine", best, log, P, ref, time.perf_counter() - t0, tr)
            plan = next(s for s in tr if s["stage"] == "plan")["executable"]
            for m in ABLATE:
                if m not in plan: continue
                t0 = time.perf_counter(); best, log, tr2 = E9.engine(P, T, disabled=frozenset({m}))
                record(out, prob, size, f"engine_without_{m}", best, log, P, ref, time.perf_counter() - t0, tr2)
