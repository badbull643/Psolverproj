"""V96 replay: python replay.py — standard library only. Re-evaluates every recovered formula on 200 NEW random points in
each law's extrapolation range (fresh points, not the ones used in the run) against the true law."""
import os, json, math, random, ast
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
FAC = {"pow": (1, lambda u, q: abs(u) ** q[0]), "onep": (3, lambda u, q: abs(1 + q[0] * abs(u) ** q[1]) ** q[2]),
       "exp": (2, lambda u, q: math.exp(q[0] * abs(u) ** q[1])), "sin": (2, lambda u, q: math.sin(q[0] * abs(u) ** q[1])),
       "cos": (2, lambda u, q: math.cos(q[0] * abs(u) ** q[1]))}
def model(t, U, q):
    if t[0] == "const": return q[0]
    i = 1 if t[0] == "mul" else 2; parts = []
    for f, g in t[1:]:
        n = FAC[f][0]; parts.append(FAC[f][1](U[g], q[i:i + n])); i += n
    return q[0] * math.prod(parts) if t[0] == "mul" else q[0] * parts[0] + q[1] * parts[1]
rng = random.Random(2026); recovered = []
for F in json.load(open(os.path.join(res, "v96_formulas.json"))):
    rng_spec, f = TRUE[F["law"]]
    for key, (tmpl, params) in (("engine", (F["template"], F["params"])), ("diag", (F.get("diagnostic_64_starts", {}).get("template"), F.get("diagnostic_64_starts", {}).get("params")))):
        if tmpl is None: continue
        t = ast.literal_eval(tmpl); worst = 0.0
        for _ in range(200):
            v = {k: (rng.uniform(*s) if isinstance(s, tuple) else s) for k, s in rng_spec.items()}
            scale = math.prod(v[k] ** e for k, e in zip(F["names"], F["scale"]))
            U = [math.prod(v[k] ** e for k, e in zip(F["names"], g)) for g in F["groups"]]
            worst = max(worst, abs(scale * model(t, U, params) / f(v) - 1))
        assert worst < 1e-6, (F["law"], key, worst); recovered.append(F["law"] + (" (64-start diagnostic)" if key == "diag" else ""))
rows = [json.loads(l) for l in open(os.path.join(res, "v96.jsonl"))]
cnt = {a: sum(r[a]["recovered"] for r in rows) for a in ("engine", "no_quotient", "polynomial")}
assert cnt == {"engine": 10, "no_quotient": 6, "polynomial": 1}, cnt
assert len(recovered) == 11
print("REPLAY PASSED: recovered formulas hold on fresh extrapolation points:", len(recovered), "| counts", cnt)
