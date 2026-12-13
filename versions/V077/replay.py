"""
V77 replay: independent checks of every headline claim, using the Python standard library only.

  * every reported set is re-checked against its problem's definition (odd-cycle powers, codes, caps,
    Golomb rulers, sum-free sets, sets without 3-term progressions), and its size compared with the ledger;
  * every exported language certificate is re-checked with integer arithmetic (check_certificate.py);
  * the two coset-language witnesses are recomputed;
  * the exact r_3 values used for scoring are recomputed by brute force up to n = 26;
  * the invariance-gap analysis is rerun and must pick the same rule for each of the six problems.
Usage (from this folder): python replay.py
Full reruns of the searches need NumPy, SciPy, CVXPY and a C compiler; see README.md.
"""
import os, sys, re, json, csv, math, itertools, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "outputs"); sys.path.insert(0, os.path.join(HERE, "code"))

def read_points(path, q):
    return [tuple(int(ch) for ch in line.strip()) for line in open(path) if line.strip()]

def ok_oddcycle(P, q):
    n = (q - 1) // 2
    return len(set(P)) == len(P) and all(any((a - b) % q in (n, q - n) for a, b in zip(x, y)) for x, y in itertools.combinations(P, 2))
def ok_code(P, dmin): return len(set(P)) == len(P) and all(sum(a != b for a, b in zip(x, y)) >= dmin for x, y in itertools.combinations(P, 2))
def ok_cap(P):
    S = set(P)
    if len(S) != len(P): return False
    for x, y in itertools.combinations(P, 2):
        z = tuple((-a - b) % 3 for a, b in zip(x, y))
        if z in S and z != x and z != y: return False
    return True
def ok_golomb(m):
    d = [b - a for a, b in itertools.combinations(sorted(m), 2)]; return len(d) == len(set(d))
def ok_sumfree(S):
    T = set(S); return not any(a + b in T for a in S for b in S)
def ok_no3ap(S):
    T = set(S); return not any((a + b) % 2 == 0 and (a + b) // 2 in T and a != b for a, b in itertools.combinations(S, 2))

checked = 0
def claim(cond, msg):
    global checked
    assert cond, msg
    checked += 1

# 1 · sets
expected = {"E_set_q7_d4.txt": 17, "E_set_q9_d4.txt": 16, "E_set_q9_d5.txt": 32, "E_set_q7_d5.txt": 32,
            "G_incumbent_q7_d5.txt": 35, "H_set_code3_q2_d8.txt": 20, "H_set_code3_q2_d9.txt": 40,
            "H_set_code3_q2_d10.txt": 72, "H_set_code4_q2_d10.txt": 40, "H_set_code4_q2_d11.txt": 72,
            "H_set_oddcycle_q7_d4.txt": 17, "H_set_oddcycle_q9_d4.txt": 16, "K_set_cap_4.txt": 20,
            "K_set_cap_5.txt": 45, "K_set_cap_6.txt": 112, "K_set_code_3_9.txt": 40, "K_set_code_3_10.txt": 72,
            "K_set_oddcycle_7_4.txt": 17}
for path in sorted(glob.glob(os.path.join(OUT, "*.txt"))):
    f = os.path.basename(path)
    m = re.match(r"(?:E_set|G_incumbent|G_set|F_ils|H_set_oddcycle)_q(\d+)_d(\d+)", f)
    if m: q = int(m.group(1)); P = read_points(path, q); claim(ok_oddcycle(P, q), f)
    elif (m := re.match(r"H_set_code(\d)_q2_d(\d+)", f)): P = read_points(path, 2); claim(ok_code(P, int(m.group(1))), f)
    elif (m := re.match(r"K_set_cap_(\d)", f)): P = read_points(path, 3); claim(ok_cap(P), f)
    elif (m := re.match(r"K_set_code_(\d)_(\d+)", f)): P = read_points(path, 2); claim(ok_code(P, int(m.group(1))), f)
    elif (m := re.match(r"K_set_oddcycle_(\d+)_(\d+)", f)): q = int(m.group(1)); P = read_points(path, q); claim(ok_oddcycle(P, q), f)
    else: continue
    if f in expected: claim(len(P) == expected[f], f"{f}: size {len(P)} != {expected[f]}")
    print(f"  valid  {f:34s} size {len(P)}")
for r in csv.DictReader(open(os.path.join(OUT, "M_golomb_escalation.csv"))):
    m = json.loads(r["ruler"]); claim(len(m) == int(r["m"]) and ok_golomb(m) and max(m) == int(r["found_length"]), f"ruler m={r['m']}")
print("  valid  every Golomb ruler in M_golomb_escalation.csv")
qe = os.path.join(OUT, "N_quotient_execution.csv")
if os.path.exists(qe):
    for r in csv.DictReader(open(qe)):
        S = json.loads(r["set"]); N = int(r["N"])
        claim(all(1 <= x <= N for x in S) and len(S) == int(r["found"]), f"range {r['problem']} {N}")
        claim(ok_sumfree(S) if r["problem"] == "sum-free" else ok_no3ap(S), f"{r['problem']} N={N}")
    print("  valid  every set in N_quotient_execution.csv")

# 2 · certificates
for path in sorted(glob.glob(os.path.join(OUT, "L_certificate_*.json"))):
    res = subprocess.run([sys.executable, os.path.join(HERE, "code", "check_certificate.py"), path], capture_output=True, text=True)
    claim(res.returncode == 0 and "VALID" in res.stdout and res.stdout.strip().endswith("True"), path)
    print("  cert   " + os.path.basename(path) + ": " + res.stdout.strip().split(";")[0])

# 3 · coset-language witnesses
lov = math.floor((1 + 1 / math.cos(math.pi / 7)) ** 4 + 1e-9)
claim(lov == 19 and max(k for k in range(0, lov + 1, 7)) == 14, "C7 d4 divisibility witness")
q = 9
for g in itertools.product(range(q), repeat=2):
    if math.gcd(math.gcd(*g), q) == 1:   # order-9 element: 3g has coordinates in {0, 3, 6}, never +-4
        claim(all(((3 * x) % q) in (0, 3, 6) for x in g), "C9 forced element")
print(f"  witness  C7-complement^4: Lovasz ceiling {lov}, coset language at most 14; C9: 3g is never separated")

# 4 · exact r_3 references
def r3(n):
    best = 0
    def rec(x, ch):
        nonlocal best
        if len(ch) + (n - x + 1) <= best: return
        if x > n: best = max(best, len(ch)); return
        if all(2 * b - a != x for a, b in itertools.combinations(ch, 2)): ch.append(x); rec(x + 1, ch); ch.pop()
        rec(x + 1, ch)
    rec(1, []); return best
ref = {int(a): int(b) for a, b in (l.split() for l in open(os.path.join(OUT, "N_r3_exact.txt")))}
for n in range(1, 27): claim(r3(n) == ref[n], f"r3({n})")
print("  exact  r_3(1..26) recomputed by brute force and equal to N_r3_exact.txt")

# 5 · invariance-gap decisions
import invariance_gap as ig
want = ["R2", "R2", "R2", "R1", "R1", "R1"]
for (name, dom, cons), w in zip(ig.specs(), want):
    rep, _ = ig.analyse(name, dom, cons); claim(rep["rule"] == w, name)
    print(f"  rule   {rep['rule']}  {name}: gap = {rep['constraint_only_symmetries']}")
print(f"REPLAY PASSED: {checked} checks")
