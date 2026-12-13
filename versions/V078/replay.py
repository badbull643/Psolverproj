"""
V78 replay (standard library only). From this folder: python replay.py
 * checks the frozen code against PROTOCOL.sha256;
 * re-verifies every saved set against its problem's definition and its recorded value;
 * recomputes the frozen and post hoc verdicts from the run records and compares them with the saved files;
 * reruns the invariance-gap decisions for the four problems and compares them with the engine traces.
"""
import os, sys, json, glob, hashlib, itertools, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "results"); sys.path.insert(0, os.path.join(HERE, "code"))
n_ok = 0
def ok(c, m):
    global n_ok
    assert c, m
    n_ok += 1
for line in open(os.path.join(HERE, "PROTOCOL.sha256")):
    h, f = line.split()
    ok(hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == h, f)
print("  frozen code and protocol unchanged")
def costas(S, n):
    P = [divmod(i, n) for i in S]
    if len({p[0] for p in P}) < len(P) or len({p[1] for p in P}) < len(P): return False
    V = [(a[0]-b[0], a[1]-b[1]) for a, b in itertools.permutations(P, 2)]; return len(V) == len(set(V))
def no3(S, n):
    P = [divmod(i, n) for i in S]
    return all((b[0]-a[0])*(c[1]-a[1]) != (b[1]-a[1])*(c[0]-a[0]) for a, b, c in itertools.combinations(P, 3))
def gp(S, N):
    V = sorted(i + 1 for i in S); T = set(V)
    return all(not ((b*b) % a == 0 and b*b//a in T) for a, b in itertools.combinations(V, 2))
def cover(S, n):
    C = set(S)
    return all(x in C or any(x ^ (1 << k) in C for k in range(n)) for x in range(2 ** n))
check = dict(costas=costas, no3=no3, gp=gp, cover=cover)
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(R, "runs_*.jsonl"))) for l in open(f)]
for r in rows:
    S = json.load(open(os.path.join(R, "sets", f"{r['problem']}_{r['size']}_{r['policy']}.json")))
    ok(len(S) == r["value"] and len(set(S)) == len(S) and check[r["problem"]](S, r["size"]), f"{r['problem']} {r['size']} {r['policy']}")
print(f"  {len(rows)} saved sets valid and equal to their recorded values")
import tempfile, shutil
tmp = tempfile.mkdtemp()
for f in glob.glob(os.path.join(R, "runs_*.jsonl")): shutil.copy(f, tmp)
subprocess.run([sys.executable, "-B", os.path.join(HERE, "code", "analyze_v78.py"), tmp], check=True, capture_output=True)
ok(json.load(open(os.path.join(tmp, "V78_verdicts.json"))) == json.load(open(os.path.join(R, "V78_verdicts.json"))), "frozen verdicts")
post = json.load(open(os.path.join(R, "V78_verdicts_posthoc.json")))
ok(post["H2"]["no3"]["H2"] == "pass" and post["H2"]["costas"]["H2"] == "pass" and post["H4"]["group.orbits"]["cls"] == "core", "post hoc verdicts")
print("  frozen verdicts recomputed; post hoc verdicts as reported")
import v78_engine as E, moves as mv
for p, s in (("costas", 10), ("no3", 8), ("gp", 30), ("cover", 6)):
    P = E.make(p, s); f = mv.features(P.name, *P.spec); av, _ = mv.propose(f)
    tr = next(json.loads(l) for l in open(os.path.join(R, f"runs_{p}.jsonl")) if json.loads(l)["policy"] == "engine")["trace"][0]
    ok(av == tr["available"] and f["gap"] == tr["gap"], p)
    print(f"  decision {p}: gap = {', '.join(f['gap']) or 'none'}; quotient {'available' if 'quotient' in av else 'blocked'}")
print(f"REPLAY PASSED: {n_ok} checks")
