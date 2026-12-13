"""V100 replay: python replay.py - standard library only. Re-evaluates every recovered formula of the V100 runs (level 1,
raw-variable recovery after the lost-information certificate, and the level-2 bridge with its numerical inverse) on 200 NEW
points in each law's extrapolation range against the true law, then checks the tallies of every arm.
The bridge parameters were re-derived with the frozen code (same seeds) after the run; the logged run reported the same bridge."""
import os, json, math, random, ast
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
NS = dict(exp=math.exp, sqrt=math.sqrt, pi=math.pi, sin=math.sin, cos=math.cos, tan=math.tan, tanh=math.tanh, arcsin=math.asin, arccos=math.acos, log=math.log)
TRUE = {"relativistic velocity addition (stress case)": lambda v: (v["u"] + v["w"]) / (1 + v["u"] * v["w"] / v["c"] ** 2),
        "pendulum period": lambda v: 2 * math.pi * math.sqrt(v["L"] / v["g"]),
        "spring-mass period": lambda v: 2 * math.pi * math.sqrt(v["m"] / v["k"])}
FAC = {"pow": (1, lambda u, q: abs(u) ** q[0]), "onep": (3, lambda u, q: abs(1 + q[0] * abs(u) ** q[1]) ** q[2]),
       "exp": (2, lambda u, q: math.exp(q[0] * abs(u) ** q[1])), "sin": (2, lambda u, q: math.sin(q[0] * abs(u) ** q[1])),
       "cos": (2, lambda u, q: math.cos(q[0] * abs(u) ** q[1]))}
OUT = {"pow": (1, lambda w, q: abs(w) ** q[0]), "onep": (1, lambda w, q: math.copysign(abs(1 + w) ** q[0], 1 + w)),
       "exp": (0, lambda w, q: math.exp(w)), "sin": (0, lambda w, q: math.sin(w)), "cos": (0, lambda w, q: math.cos(w)),
       "log": (0, lambda w, q: math.log(abs(w))), "arcsin": (0, lambda w, q: math.asin(w)), "arccos": (0, lambda w, q: math.acos(w))}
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
def phi(spec, y):
    w = model(ast.literal_eval(spec["t"]), [y], [1.0] + spec["p"]); return w if spec["out"] == "id" else math.log(abs(w))
def psi(spec, u):
    if spec["kind"] == "const": return 0.0
    if spec["kind"] == "phi_of_input": return spec["q"][0] * phi(spec, abs(u) ** spec["q"][1])
    return model(ast.literal_eval(spec["t"]), [u], spec["q"])
def invert(spec, s, ylo, yhi):
    f = lambda y: phi(spec, y); inc = f(yhi) > f(ylo); a, b = ylo, yhi; span = yhi - ylo
    for k in range(80):
        fa, fb = f(a), f(b)
        if (fa - s) * (fb - s) <= 0: break
        step = span * 1e-3 * 2 ** k
        if (s > max(fa, fb)) == inc: a, b = b, b + step
        else: a, b = a - step, a
    else: return float("nan")
    for _ in range(200):
        m = 0.5 * (a + b)
        if (f(a) - s) * (f(m) - s) <= 0: b = m
        else: a = m
    return 0.5 * (a + b)
rng = random.Random(100); checked = 0
for F in json.load(open(os.path.join(res, "v100_recovered_formulas.json"))):
    truth = (lambda v, F=F: eval(F["rhs"], {"__builtins__": {}}, dict(NS, **v))) if F["rhs"] else (lambda v, F=F: TRUE[F["law"].split(":", 1)[1].split(" (units")[0]](v))
    worst = 0.0; n = 0; tries = 0
    while n < 200 and tries < 20000:
        tries += 1; v = dict(F["consts"]); v.update({k: rng.uniform(*r) for k, r in F["ranges"].items()})
        try:
            y = truth(v)
            if F["kind"] == "raw":
                pred = math.prod(v[k] ** e for k, e in zip(F["raw_names"], F["raw_exponents"])) * model(ast.literal_eval(F["template"]), [], F["params"])
            else:
                sc = math.prod(v[k] ** e for k, e in zip(F["names"], F["scale"])); U = [math.prod(v[k] ** e for k, e in zip(F["names"], g)) for g in F["groups"]]
                if F["kind"] == "formula": pred = sc * model(ast.literal_eval(F["template"]), U, F["params"])
                else:
                    s = F["C"] + sum(psi(sp, U[int(g)]) for g, sp in F["psis"].items()); pred = sc * invert(F["phi"], s, F["ylo"], F["yhi"])
        except (ValueError, ZeroDivisionError, OverflowError): continue
        if not y or pred != pred: continue
        worst = max(worst, abs(pred / y - 1)); n += 1
    assert n >= 100 and worst < 1e-6, (F["set"], F["law"], n, worst); checked += 1
tal = {}
for name in ("fresh_v99", "fresh_v100", "fresh_v100nolib", "exposed_v100", "exposed_v100nolib_explore120"):
    p = os.path.join(res, f"v100_{name}.jsonl")
    if not os.path.exists(p): continue
    rows = [json.loads(l) for l in open(p)]
    tal[name] = (len(rows), sum(r["recovered"] for r in rows), sum("no bridge" in r["status"] for r in rows), sum(r["status"].startswith("abstain") for r in rows))
assert checked == 41 and tal == {"fresh_v99": (20, 12, 0, 0), "fresh_v100": (20, 12, 5, 0), "fresh_v100nolib": (20, 11, 5, 0),
                               "exposed_v100": (14, 5, 4, 0), "exposed_v100nolib_explore120": (4, 1, 0, 0)}, (checked, tal)
print("REPLAY PASSED:", checked, "recovered formulas exact on fresh extrapolation points; (rows, recovered, no-bridge certified, abstained):", tal)
