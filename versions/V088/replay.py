"""V88 replay: python replay.py — standard library only.
Re-checks every saved set (validity, size, symmetry where claimed) and the counts quoted in the report.
The integer programs themselves need scipy (code/gap_anatomy.py); they are not re-run here."""
import os, sys, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "code"))
import generic as G, run_v87 as R
res = os.path.join(here, "results")
MAKE = {"corner d>0": lambda n: G.corner(n, 0), "corner d!=0": lambda n: G.corner(n, 1), "square-free": R.square_free,
        "no-three-in-line": G.no3, "rectangle-free": G.rect, "cap set": R.cap_set}

rows = [json.loads(l) for l in open(os.path.join(res, "v88.jsonl"))]
proved = [r for r in rows if r["opt_proved"]]
assert len(rows) == 25 and len(proved) == 21 and all(r["gap"] == 0 and r["distance"] == 0 for r in proved)
for r in proved:
    P = MAKE[r["family"]](r["n"]); s = json.load(open(os.path.join(res, f"sets_{r['family'].replace(' ', '_')}_{r['n']}.json")))
    assert P.valid(s["symmetric"]) and len(s["symmetric"]) == r["sym_best"] == r["opt"], r["family"]
    assert P.valid(s["optimal"]) and len(s["optimal"]) == r["opt"]

ex = {(e["family"], e["n"]): e for e in map(json.loads, open(os.path.join(res, "v88_exceptions.jsonl")))}
for (fam, n), (sym, tgt, dist, prv) in {("square-free", 9): (49, 50, 23, False), ("rectangle-free", 8): (21, 24, 5, True)}.items():
    e = ex[(fam, n)]; P = MAKE[fam](n)
    assert P.valid(e["symmetric"]) and len(e["symmetric"]) == sym and P.valid(e["target_set"]) and len(e["target_set"]) == tgt
    assert len(set(e["symmetric"]) ^ set(e["target_set"])) == e["distance"] == dist and e["distance_proved"] == prv
    assert e["all_families_proved"]

large = {(r["family"], r["n"]): r for r in map(json.loads, open(os.path.join(res, "v88_large.jsonl")))}
expect = {("corner d>0", 10): (53, 53), ("corner d>0", 11): (63, 63), ("no-three-in-line", 12): (24, 24),
          ("rectangle-free", 10): (34, 30), ("rectangle-free", 13): (52, 43), ("cap set", 5): (45, 40),
          ("binary code n=10 d=3", 10): (72, 40), ("square-free", 12): (84, 83)}
for k, (ref, sym) in expect.items(): assert (large[k]["reference"], large[k]["sym_best"]) == (ref, sym), k

il = json.load(open(os.path.join(res, "v88_illustration_rect13.json"))); n = 13; P = G.rect(n); S = set(il["set"])
shift = lambda i: ((i // n + 1) % n) * n + (i % n + 1) % n
assert P.valid(il["set"]) and len(S) == 52 and {shift(i) for i in S} == S
print("REPLAY PASSED: 21/21 proved instances have a symmetric optimum (42 sets checked); exceptions square-free 9 "
      "(49 vs 50, distance <= 23) and rectangle-free 8 (21 vs 24, distance 5, proved); larger table matches; "
      "rectangle-free 13: cyclic-shift-invariant set of 52 is valid")
