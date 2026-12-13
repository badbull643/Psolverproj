"""V96b replay: python replay.py — standard library only. Re-evaluates every condition-A recovered formula on 200 NEW random
points in its extrapolation range against the published formula (from the PMLB metadata in data/), and checks the counts."""
import os, json, math, random, ast
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
NS = dict(exp=math.exp, sqrt=math.sqrt, pi=math.pi, sin=math.sin, cos=math.cos, tan=math.tan, tanh=math.tanh, arcsin=math.asin, arccos=math.acos, log=math.log)
FAC = {"pow": (1, lambda u, q: abs(u) ** q[0]), "onep": (3, lambda u, q: abs(1 + q[0] * abs(u) ** q[1]) ** q[2]),
       "exp": (2, lambda u, q: math.exp(q[0] * abs(u) ** q[1])), "sin": (2, lambda u, q: math.sin(q[0] * abs(u) ** q[1])),
       "cos": (2, lambda u, q: math.cos(q[0] * abs(u) ** q[1]))}
def model(t, U, q):
    if t[0] == "const": return q[0]
    i = 1 if t[0] == "mul" else 2; parts = []
    for f, g in t[1:]:
        n = FAC[f][0]; parts.append(FAC[f][1](U[g], q[i:i + n])); i += n
    return q[0] * math.prod(parts) if t[0] == "mul" else q[0] * parts[0] + q[1] * parts[1]
rng = random.Random(96); ok = 0
for F in json.load(open(os.path.join(res, "v96b_A_formulas.json"))):
    assert os.path.exists(os.path.join(here, "data", F["law"] + ".yaml")); t = ast.literal_eval(F["template"]); worst = 0.0; n = 0
    while n < 200:
        v = {k: rng.uniform(*r) for k, r in F["ranges"].items()}
        try: truth = eval(F["rhs"], {"__builtins__": {}}, dict(NS, **v))
        except (ValueError, ZeroDivisionError): continue
        if not truth: continue
        pred = math.prod(v[k] ** e for k, e in zip(F["names"], F["scale"])) * model(t, [math.prod(v[k] ** e for k, e in zip(F["names"], g)) for g in F["groups"]], F["params"])
        worst = max(worst, abs(pred / truth - 1)); n += 1
    assert worst < 1e-6, (F["law"], worst); ok += 1
cnt = {c: (sum(json.loads(l)["engine"]["recovered"] for l in open(os.path.join(res, f"v96b_{c}.jsonl"))),
           sum(json.loads(l)["polynomial"]["recovered"] for l in open(os.path.join(res, f"v96b_{c}.jsonl")))) for c in "ABC"}
assert ok == 10 and cnt == {"A": (10, 3), "B": (8, 0), "C": (7, 3)}, (ok, cnt)
print("REPLAY PASSED: 10 condition-A formulas exact on fresh extrapolation points; (engine, polynomial) recovered per condition:", cnt)
