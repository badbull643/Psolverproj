"""V94 frozen evaluation: continuous only, splicing INCLUDED, payoff-based time sharing; seeds 3000 and 4000, compared with
V91 B2 (18, 17) and V93 without splicing (16, 16) from V93. (Older text:) V93 frozen evaluation (same design as V92; continuous seeds offset 3000) (13 December 2026, before any run).
Part 1, subset problems, 25 s each: the nine V87 problems + rectangle-free 10 and 13 + no x+y=3z in 1..150, with the
problems' own labels. Compared with: V89 engine and CP-SAT alone (25 s, V87 values; CP-SAT alone run here for the three
extra problems), and best known values.
Part 2, continuous: Lennard-Jones 8..26 (5 s each) and LJ 38 (30 s), fresh seeds (offset 2000), V92 against the V91 B2 engine
run here with the same seeds. Usage: python -B run_v92.py subset|cont-v93|cont-b2|cpsat-extra OUT"""
import sys, os, json, time, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import engine_v94 as V
G, R, CV = V.G, V.R, V.CV; V.SubsetAdapter = V.V.SubsetAdapter; V.cpsat = V.V.cpsat

def grid_labels(n): return [(i // n, i % n) for i in range(n * n)]
def tile_labels(n=10, a=2, b=3):
    L = []
    for (h, w) in {(a, b), (b, a)}:
        for x in range(n - h + 1):
            for y in range(n - w + 1): L.append((x, y))
    return L
SUBSET = [
    ("square_free", lambda: R.square_free(12), lambda: grid_labels(12), None),
    ("cap_set", lambda: R.cap_set(5), lambda: list(itertools.product(range(3), repeat=5)), 45),
    ("code", lambda: R.code(10, 3), lambda: [tuple((i >> b) & 1 for b in range(10)) for i in range(1024)], 72),
    ("tiles", lambda: R.tiles(), tile_labels, 16),
    ("ap_free", lambda: R.ap_free(120), lambda: [(i + 1,) for i in range(120)], None),
    ("sidon", lambda: R.sidon(100), lambda: [(i + 1,) for i in range(100)], None),
    ("random_graph", lambda: R.random_graph(), lambda: None, None),
    ("random_hyper", lambda: R.random_hyper(), lambda: None, None),
    ("timetable", lambda: R.timetable(), lambda: [(i // 8, i % 8) for i in range(320)], 40),
    ("rect10", lambda: G.rect(10), lambda: grid_labels(10), 34),
    ("rect13", lambda: G.rect(13), lambda: grid_labels(13), 52),
    ("x3z", lambda: G.x3z(150), lambda: [(i + 1,) for i in range(150)], None)]
LJ38 = -173.928427

if __name__ == "__main__":
    part, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    if part == "subset":
        v87 = {json.loads(l)["problem"]: json.loads(l) for l in open("/home/claude/v87save/V87/results/v87.jsonl")}
        v89 = {json.loads(l)["problem"]: json.loads(l)["v89"] for l in open("/home/claude/v89save/V89/results/v89.jsonl")}
        for name, mk, lab, known in SUBSET:
            P = mk(); A = V.SubsetAdapter(P, lab()); t0 = time.perf_counter()
            S, info = V.subset_solve(A, 25.0, seed=0)
            row = dict(problem=P.name, key=name, v93=len(S), valid=P.valid(S), v89=v89.get(P.name), cpsat_v87=v87.get(P.name, {}).get("cpsat"),
                       known=known, seconds=round(time.perf_counter() - t0, 1), **info)
            json.dump(sorted(S), open(os.path.join(out, f"v93_{name}.json"), "w"))
            open(os.path.join(out, "v93_subset.jsonl"), "a").write(json.dumps(row) + "\n")
            print(name, "v93", len(S), "v89", row["v89"], "cpsat", row["cpsat_v87"], "known", known, "valid", row["valid"],
                  "parts", info["partitions"], "closed", info["closed"], flush=True)
    elif part == "cpsat-extra":
        for name, mk, lab, known in SUBSET:
            if name not in ("rect10", "rect13", "x3z"): continue
            P = mk(); S, proved = V.cpsat(P, 25.0, seed=0)
            row = dict(key=name, cpsat=len(S), valid=P.valid(S), proved=proved)
            json.dump(sorted(S), open(os.path.join(out, f"cpsat_{name}.json"), "w"))
            open(os.path.join(out, "v93_cpsat_extra.jsonl"), "a").write(json.dumps(row) + "\n"); print(row, flush=True)
    else:
        arm = part.split("-")[1]; library = {}; off = int(sys.argv[3]) if len(sys.argv) > 3 else 3000; tag = arm + ("" if off == 3000 else f"_seed{off}")
        cases = [(n, 5.0) for n in sorted(CV.LJ)] + [(38, 30.0)]
        for n, T in cases:
            if n == 38: CV.LJ[38] = LJ38
            P = CV.Problem("lj", n)
            if arm == "v94": E, X, info = V.continuous_solve(P, T, seed=n + off, library=library if n != 38 else {}, double_on_same=False, allow_splice=True, share=True)
            else: E, X, info = CV.engine(P, T, "B2", library if n != 38 else {}, seed=n + off)
            library[n] = X; ok = E <= P.ref + 1e-6 * max(1, abs(P.ref))
            row = dict(arm=arm, n=n, T=T, ref=P.ref, best=float(E), success=bool(ok), attempts=len(info["log"]),
                       stats=info["stats"], log=info["log"])
            open(os.path.join(out, f"v94_cont_{tag}.jsonl"), "a").write(json.dumps(row) + "\n")
            json.dump(np.round(X, 12).tolist(), open(os.path.join(out, f"X_{tag}_lj_{n}.json"), "w"))
            print(arm, n, round(E, 6), P.ref, "OK" if ok else "--", flush=True)
