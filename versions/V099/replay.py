"""V99 replay: python replay.py - standard library only. Re-evaluates all 24 recovered formulas (V98 and V99 arms on the
fresh holdout, V99 on the certified set) on 200 NEW points in each law's extrapolation range against the true PMLB law,
and checks the tallies."""
import os, json, math, random, ast
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
NS = dict(exp=math.exp, sqrt=math.sqrt, pi=math.pi, sin=math.sin, cos=math.cos, tan=math.tan, tanh=math.tanh, arcsin=math.asin, arccos=math.acos, log=math.log)
FAC = {"pow": (1, lambda u, q: abs(u) ** q[0]), "onep": (3, lambda u, q: abs(1 + q[0] * abs(u) ** q[1]) ** q[2]),
       "exp": (2, lambda u, q: math.exp(q[0] * abs(u) ** q[1])), "sin": (2, lambda u, q: math.sin(q[0] * abs(u) ** q[1])),
       "cos": (2, lambda u, q: math.cos(q[0] * abs(u) ** q[1]))}
OUT = {"pow": (1, lambda w, q: abs(w) ** q[0]), "onep": (1, lambda w, q: abs(1 + w) ** q[0]), "exp": (0, lambda w, q: math.exp(w)),
       "sin": (0, lambda w, q: math.sin(w)), "cos": (0, lambda w, q: math.cos(w)), "log": (0, lambda w, q: math.log(abs(w))),
       "arcsin": (0, lambda w, q: math.asin(w)), "arccos": (0, lambda w, q: math.acos(w))}
def npar(t): return 1 if t[0] == "const" else (1 if t[0] == "mul" else 2) + sum(FAC[f][0] for f, _ in t[1:])
def model(t, U, q):
    if t[0] == "const": return q[0]
    if t[0] == "comp":
        _, o, inner, others = t; no = OUT[o][0]; ni = npar(inner)
        y = q[0] * OUT[o][1](model(inner, U, q[1 + no:1 + no + ni]), q[1:1 + no])
        for k, g in enumerate(others): y *= abs(U[g]) ** q[1 + no + ni + k]
        return y
    i = 1 if t[0] == "mul" else 2; parts = []
    for f, g in t[1:]:
        n = FAC[f][0]; parts.append(FAC[f][1](U[g], q[i:i + n])); i += n
    return q[0] * math.prod(parts) if t[0] == "mul" else q[0] * parts[0] + q[1] * parts[1]
rng = random.Random(99); checked = 0
for F in json.load(open(os.path.join(res, "v99_recovered_formulas.json"))):
    t = ast.literal_eval(F["template"]); worst = 0.0; n = 0; tries = 0
    while n < 200 and tries < 20000:
        tries += 1; v = {k: rng.uniform(*r) for k, r in F["ranges"].items()}
        try:
            y = eval(F["rhs"], {"__builtins__": {}}, dict(NS, **v))
            pred = math.prod(v[k] ** e for k, e in zip(F["names"], F["scale"])) * model(t, [math.prod(v[k] ** e for k, e in zip(F["names"], g)) for g in F["groups"]], F["params"])
        except (ValueError, ZeroDivisionError): continue
        if not y: continue
        worst = max(worst, abs(pred / y - 1)); n += 1
    assert n >= 100 and worst < 1e-6, (F["law"], n, worst); checked += 1
tal = {}
for s, a in (("fresh", "v98"), ("fresh", "v99"), ("certified", "v99")):
    rows = [json.loads(l) for l in open(os.path.join(res, f"v99_{s}_{a}.jsonl"))]
    tal[f"{s}_{a}"] = (len(rows), sum(r["recovered"] for r in rows), sum(r["status"].startswith("certified") for r in rows))
assert checked == 24 and tal == {"fresh_v98": (20, 10, 4), "fresh_v99": (20, 11, 0), "certified_v99": (7, 3, 0)}, tal
print("REPLAY PASSED: 24 recovered formulas exact on fresh points; (rows, recovered, certified) per arm:", tal)
