"""V79b replay (standard library): python replay.py
Frozen code unchanged; every certificate re-checked with the exact test and against its bound; summary recomputed."""
import os, sys, json, hashlib, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "code"))
for line in open(os.path.join(HERE, "PROTOCOL.sha256")):
    h, f = line.split(); assert hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == h, f
import implications as I
P = lambda s: tuple(int(x) for x in s.strip("()").split(","))
n = 0
for line in open(os.path.join(HERE, "results", "implications.jsonl")):
    r = json.loads(line); fam = r["family"]; B = I.BOUND[fam]
    data = [(tuple(p), v) for p, v in r["data"]]
    for q, v in r["forced"].items():
        cert = [(tuple(p), x) for p, x in v["certificate"]]
        assert not I.realizable(fam, cert + [(P(q), 1 - v["value"])]) and len(cert) <= B - 1 and v["value"] == r["truth"][q]; n += 1
    for v in r["implications"]:
        cert = [(tuple(p), x) for p, x in v["certificate"]]
        assert not I.realizable(fam, cert + [(P(v["if_q"]), v["equals"]), (P(v["then_q"]), 1 - v["must_be"])]) and len(cert) <= B - 2; n += 1
    for v in r["higher"]:
        cert = [(tuple(p), x) for p, x in v["certificate"]]
        assert not I.realizable(fam, cert + [(P(q), x) for q, x in zip(v["questions"], v["pattern"])]); n += 1
    assert I.realizable(fam, data + [(P(q), x) for q, x in r["truth"].items()])
tmp = tempfile.mkdtemp(); shutil.copy(os.path.join(HERE, "results", "implications.jsonl"), tmp)
subprocess.run([sys.executable, "-B", os.path.join(HERE, "code", "analyze_v79b.py"), tmp], check=True, capture_output=True)
assert json.load(open(os.path.join(tmp, "V79b_summary.json"))) == json.load(open(os.path.join(HERE, "results", "V79b_summary.json")))
print(f"REPLAY PASSED: {n} certificates re-checked exactly and within their bounds; summary recomputed")
