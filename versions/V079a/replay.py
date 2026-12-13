"""V79a replay (standard library only): python replay.py
 * frozen moves (pre-selection) and frozen protocol unchanged;
 * every saved set valid for its problem and equal to its recorded value;
 * frozen verdicts recomputed; stage attribution recomputed from the traces;
 * routing decisions rerun for the four problems."""
import os, sys, json, glob, hashlib, itertools, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "results"); sys.path.insert(0, os.path.join(HERE, "code"))
n = 0
def ok(c, m):
    global n; assert c, m; n += 1
for man in ("MOVES_FROZEN.sha256", "PROTOCOL.sha256"):
    for line in open(os.path.join(HERE, man)):
        parts = line.split()
        if len(parts) != 2: continue
        ok(hashlib.sha256(open(os.path.join(HERE, parts[1]), "rb").read()).hexdigest() == parts[0], parts[1])
print("  moves frozen before selection, and protocol, unchanged")
import v79_problems as PR, moves_v79 as mv
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(R, "runs_*.jsonl"))) for l in open(f)]
for r in rows:
    P = PR.EVAL[r["problem"]](r["size"]); S = json.load(open(os.path.join(R, "sets", f"{r['problem']}_{r['size']}_{r['policy']}.json")))
    ok(len(S) == r["value"] and P.valid(S), f"{r['problem']} {r['size']} {r['policy']}")
print(f"  {len(rows)} saved sets valid")
tmp = tempfile.mkdtemp()
for f in glob.glob(os.path.join(R, "runs_*.jsonl")): shutil.copy(f, tmp)
subprocess.run([sys.executable, "-B", os.path.join(HERE, "code", "analyze_v79.py"), tmp], check=True, capture_output=True)
ok(json.load(open(os.path.join(tmp, "V79_verdicts.json"))) == json.load(open(os.path.join(R, "V79_verdicts.json"))), "verdicts")
print("  frozen verdicts recomputed")
improved = {}
for r in rows:
    if r["policy"] != "engine": continue
    prev = None
    for t in r["trace"][2:]:
        if prev is not None and t.get("value", 0) > prev: improved.setdefault(t["stage"], set()).add(r["problem"])
        prev = t.get("value", prev)
ok("quotient" not in improved and "change.multiplicative" not in improved, "new moves never improved")
print("  stages that improved the incumbent:", {k: sorted(v) for k, v in improved.items()})
for p, s in (("sidon2d", 6), ("corner", 6), ("msidon", 30), ("code4", 8)):
    P = PR.EVAL[p](s); f = mv.features(P.name, *P.spec); av, _ = mv.propose(f)
    tr = next(json.loads(l) for l in open(os.path.join(R, f"runs_{p}.jsonl")) if json.loads(l)["policy"] == "engine")["trace"][0]
    ok(av == tr["available"], p)
print(f"REPLAY PASSED: {n} checks")
