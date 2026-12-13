"""V98 replay: python replay.py - standard library only. Re-evaluates all 30 recovered formulas on 200 NEW points in each
law's extrapolation range against the true law (PMLB metadata in data/, or the V96 definitions), and checks the tallies."""
import os, json, math, random, ast, collections
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
G_, C_, R_, EPS_, GRAV = 1.3, 3.0, 0.8, 0.7, 2.1
TRUE = {
 "Kepler third law": (dict(a=(2, 4), M=(2, 4), G=G_), lambda v: 2 * math.pi * math.sqrt(v["a"] ** 3 / (v["G"] * v["M"]))),
 "pendulum period": (dict(L=(2, 4), g=(2, 4)), lambda v: 2 * math.pi * math.sqrt(v["L"] / v["g"])),
 "spring-mass period": (dict(m=(2, 4), k=(2, 4)), lambda v: 2 * math.pi * math.sqrt(v["m"] / v["k"])),
 "Newton gravity": (dict(m1=(2, 4), m2=(2, 4), r=(2, 4), G=G_), lambda v: v["G"] * v["m1"] * v["m2"] / v["r"] ** 2),
 "Coulomb law": (dict(q1=(2, 4), q2=(2, 4), r=(2, 4), eps=EPS_), lambda v: v["q1"] * v["q2"] / (4 * math.pi * v["eps"] * v["r"] ** 2)),
 "ideal gas": (dict(n=(2, 4), Tk=(2, 4), V=(2, 4), R=R_), lambda v: v["n"] * v["R"] * v["Tk"] / v["V"]),
 "kinetic + potential energy": (dict(m=(2, 4), v=(2, 4), h=(2, 4), g=GRAV), lambda v: 0.5 * v["m"] * v["v"] ** 2 + v["m"] * v["g"] * v["h"]),
 "projectile range": (dict(v=(2, 4), th=(0.6, 1.4), g=GRAV), lambda v: v["v"] ** 2 * math.sin(2 * v["th"]) / v["g"]),
 "relativistic energy": (dict(m=(2, 4), v=(1.8, 2.7), c=C_), lambda v: v["m"] * v["c"] ** 2 / math.sqrt(1 - v["v"] ** 2 / v["c"] ** 2)),
 "relativistic Doppler": (dict(f0=(2, 4), v=(1.8, 2.7), c=C_), lambda v: v["f0"] * math.sqrt((1 + v["v"] / v["c"]) / (1 - v["v"] / v["c"]))),
 "exponential decay": (dict(x0=(2, 4), t=(1.0, 3.0), tau=0.5), lambda v: v["x0"] * math.exp(-v["t"] / v["tau"])),
 "relativistic velocity addition (stress case)": (dict(u=(1.5, 2.7), w=(1.5, 2.7), c=C_), lambda v: (v["u"] + v["w"]) / (1 + v["u"] * v["w"] / v["c"] ** 2)),
}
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
rng = random.Random(98); checked = 0
for F in json.load(open(os.path.join(res, "v98_recovered_formulas.json"))):
    t = ast.literal_eval(F["template"]); worst = 0.0; n = 0
    if F["rhs"] is None: spec, f = TRUE[F["law"][4:]]; truth = lambda v: f(v)
    else: spec = {k: tuple(r) for k, r in F["ranges"].items()}; truth = lambda v: eval(F["rhs"], {"__builtins__": {}}, dict(NS, **v))
    while n < 200:
        v = {k: (rng.uniform(*s) if isinstance(s, tuple) else s) for k, s in spec.items()}
        if "z" in F["names"] and "z" not in v: v["z"] = rng.uniform(5, 9)
        try: y = truth(v)
        except (ValueError, ZeroDivisionError): continue
        if not y: continue
        pred = math.prod(v[k] ** e for k, e in zip(F["names"], F["scale"])) * model(t, [math.prod(v[k] ** e for k, e in zip(F["names"], g)) for g in F["groups"]], F["params"])
        worst = max(worst, abs(pred / y - 1)); n += 1
    assert worst < 1e-6, (F["law"], worst); checked += 1
tal = {}
for name in ("dev_v98", "dev_v98data", "hold_v96", "hold_v98", "hold_v98data", "dev_v98esc", "hold_v98esc"):
    rows = [json.loads(l) for l in open(os.path.join(res, f"v98_{name}.jsonl"))]
    tal[name] = (len(rows), sum(r["recovered"] for r in rows), sum(r["status"].startswith("certified") for r in rows))
assert checked == 30 and tal == {"dev_v98": (32, 21, 4), "dev_v98data": (31, 21, 0), "hold_v96": (19, 9, 0), "hold_v98": (20, 9, 3),
                                 "hold_v98data": (19, 9, 0), "dev_v98esc": (7, 0, 0), "hold_v98esc": (8, 0, 0)}, tal
print("REPLAY PASSED: 30 recovered formulas exact on fresh extrapolation points; (rows, recovered, certified) per arm:", tal)
