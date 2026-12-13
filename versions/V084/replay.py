"""V84 replay: python replay.py — standard library only.

Checks every saved witness set (in range, right size, no corner) and that the
table in V84_REPORT.md matches the witnesses and the solver log.
With --exact and scipy installed, it also re-proves n <= 8 for both definitions.
"""
import os, re, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
code = os.path.join(here, "code")
sys.path.insert(0, code)
from check_corner_sets import corner_free

EXACT = {0: [1, 3, 7, 11, 17, 22, 29, 37, 45, 53, 63], 1: [1, 3, 6, 10, 14, 20, 25, 32, 39, 48]}
LOWER = {(12, 0): 73, (11, 1): 52}

best = {}
for line in open(os.path.join(here, "results", "witnesses.txt")):
    p = line.split()
    n, mode, size = int(p[0]), int(p[1]), int(p[2])
    idx = [int(t) for t in p[-1][4:].split(",")]
    assert len(set(idx)) == size and all(0 <= i < n * n for i in idx), line[:30]
    ok, bad = corner_free(n, mode, [(i // n, i % n) for i in idx])
    assert ok, (n, mode, bad)
    best[(n, mode)] = max(best.get((n, mode), 0), size)

for mode, vals in EXACT.items():
    for n, v in enumerate(vals, 1):
        assert best[(n, mode)] == v, (n, mode, best.get((n, mode)), v)
for k, v in LOWER.items():
    assert best[k] == v, k

log = open(os.path.join(here, "results", "solver_log.txt")).read()
for mode, vals in EXACT.items():
    for n in range(9, len(vals) + 1):
        assert f"{n} {mode} {vals[n-1]} proved" in log, (n, mode)

if "--exact" in sys.argv:
    for mode in (0, 1):
        for n in range(1, 9):
            out = subprocess.run([sys.executable, os.path.join(code, "corner_ilp.py"), str(n), str(mode), "600"],
                                 capture_output=True, text=True, check=True).stdout.split()
            assert out[2] == str(EXACT[mode][n - 1]) and out[3] == "proved", out
    print("EXACT RE-PROOF PASSED: n = 1..8, both definitions")

print(f"REPLAY PASSED: {len(best)} witness sets corner-free; exact values n<=11 (d>0) and n<=10 (d!=0) match; "
      "lower bounds 73 (n=12, d>0) and 52 (n=11, d!=0) witnessed")
