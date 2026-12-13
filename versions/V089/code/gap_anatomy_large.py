"""
V88 part B (frozen 13 December 2026, after part A's first rows, before any run of this file):
the exact best symmetric answer at the larger sizes where the engine stopped short, against reference values.
Same automatic languages (V87 rule); each orbit-language integer program gets at most 15 s (reported whether proved).
References: corner d>0 n=10, 11 = 53, 63 (V84, proved by HiGHS); no-three-in-line n=12 = 24 (2n, known);
rectangle-free n=10 = 34, n=13 = 52 (Zarankiewicz numbers; 52 from the projective plane of order 3);
cap set F_3^5 = 45; binary code n=10 d=3 = 72; square-free 12x12: 84 is only CP-SAT's best in 25 s (no proof).
Usage: python -B gap_anatomy_large.py OUT
"""
import sys, os, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gap_anatomy as A
G, R = A.G, A.R
A.TL = 15.0
CASES = [("corner d>0", 10, lambda: G.corner(10, 0), 53, None), ("corner d>0", 11, lambda: G.corner(11, 0), 63, None),
         ("no-three-in-line", 12, lambda: G.no3(12), 24, 22), ("rectangle-free", 10, lambda: G.rect(10), 34, 27),
         ("rectangle-free", 13, lambda: G.rect(13), 52, 36), ("cap set", 5, lambda: R.cap_set(5), 45, 42),
         ("binary code n=10 d=3", 10, lambda: R.code(10, 3), 72, 64), ("square-free", 12, lambda: R.square_free(12), 84, 80)]
# last column: what the automatic engine itself reached (V86/V87 runs), for comparison; None = not run at that size
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    done = {(r['family'], r['n']) for r in map(json.loads, open(os.path.join(out, 'v88_large.jsonl')))} if os.path.exists(os.path.join(out, 'v88_large.jsonl')) else set()
    for fam, n, make, ref, eng in CASES:
        if (fam, n) in done: continue
        t0 = time.time(); P = make(); gens, order = G.symmetry(P); langs = R.languages_v87(P, gens, random.Random(0))
        vals = []
        for orb in langs:
            S, pr = A.symmetric_best(P, orb); assert P.valid(S); vals.append((len(S), pr, len(orb)))
        best = max(vals) if vals else (None, None, None)
        row = dict(family=fam, n=n, reference=ref, engine=eng, group_order=order, languages=len(langs),
                   sym_best=best[0], sym_best_proved_in_family=best[1], sym_values=sorted(v[0] for v in vals),
                   families_reaching_reference=sum(v[0] >= ref for v in vals), all_proved=all(v[1] for v in vals),
                   seconds=round(time.time() - t0, 1))
        open(os.path.join(out, "v88_large.jsonl"), "a").write(json.dumps(row) + "\n"); print(row, flush=True)
