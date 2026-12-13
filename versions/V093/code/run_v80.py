"""V80 short blind retest runner (frozen). Usage: python -B run_v80.py OUT PROBLEM..."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v80_engine as E, v79_problems as PR, v78_engine as V8
T = 30.0; T_REF = 90.0
SIZES = {"rect": [10, 13], "x3z": [60, 150]}
LIT = {"rect": {10: 34, 13: 52}}
def tt(log, ref):
    return next((t for t, v, _ in log if v >= ref), None)
def rec(out, p, s, pol, best, log, P, ref, sec, trace=None, extra=None):
    row = dict(problem=p, size=s, policy=pol, value=len(best), valid=bool(best) and P.valid(best), reference=ref,
               time_to_reference=tt(log, ref) if ref else None, seconds=round(sec, 2), trace=trace, **(extra or {}))
    open(os.path.join(out, f"runs_{p}.jsonl"), "a").write(json.dumps(row) + "\n")
    json.dump(sorted(best), open(os.path.join(out, "sets", f"{p}_{s}_{pol}.json"), "w"))
    print({k: v for k, v in row.items() if k != "trace"}, flush=True)
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(os.path.join(out, "sets"), exist_ok=True)
    for p in sys.argv[2:]:
        for s in SIZES[p]:
            P = PR.RETEST[p](s)
            if p in LIT: ref = LIT[p][s]
            else:
                t0 = time.perf_counter(); b, l = V8.direct(P, T_REF); el = time.perf_counter() - t0; ref = len(b)
                rec(out, p, s, "reference", b, l, P, None, el, extra=dict(reference_status="exact" if el < T_REF - 2 else "unproved"))
            t0 = time.perf_counter(); b, l = V8.direct(P, T); rec(out, p, s, "direct", b, l, P, ref, time.perf_counter() - t0)
            t0 = time.perf_counter(); b, l, tr = E.engine(P, T); rec(out, p, s, "engine", b, l, P, ref, time.perf_counter() - t0, tr)
            for m in tr[0]["executable"]:
                t0 = time.perf_counter(); b, l, tr2 = E.engine(P, T, disabled=frozenset({m}))
                rec(out, p, s, f"engine_without_{m}", b, l, P, ref, time.perf_counter() - t0, tr2)
