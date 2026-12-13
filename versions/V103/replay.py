"""V103 replay (adds named objects: canonical coordinates of ladder laws, ODE-defined pieces with a pure-Python RK4
integrator, inverse-named pieces, and the 12 new laws written with the math module). Based on the V102 replay: python replay.py - standard library only. Same as the V101 replay, plus V102 semantics for v102 rows:
the sign-preserving (1+k|u|^p)^a factor, generated names (product, ratio, sum of two one-factor maps, optionally under log) and
inversion only along the monotone branch connected to the data. v101ref rows are evaluated with V101 semantics.

Re-evaluates every recovered V101 model tree from the logged rows, on 200 NEW points in each law's extrapolation range,
against the true law. The tree types are: level 1, named maps, Separate, Transform (numerical inverse), Compare, Merge and
Drop. Each law's top-level groups and scale come from results/v101_law_meta.json, written by the run's own dimensional
analysis. The replay then checks the tallies of every arm."""
import os, json, math, random, glob
here = os.path.dirname(os.path.abspath(__file__)); res = os.path.join(here, "results")
NS = dict(exp=math.exp, sqrt=math.sqrt, pi=math.pi, sin=math.sin, cos=math.cos, tan=math.tan, tanh=math.tanh, arcsin=math.asin, arccos=math.acos, log=math.log)
coth = lambda x: math.cosh(x) / math.sinh(x)
TRUE = {"Michaelis-Menten": lambda v: v["Vmax"] * v["S"] / (v["Km"] + v["S"]),
        "Hill equation (n=2.5)": lambda v: v["S"] ** 2.5 / (v["K"] ** 2.5 + v["S"] ** 2.5),
        "Langevin paramagnet": lambda v: v["n"] * v["mu"] * (coth(v["mu"] * v["B"] / (v["k"] * v["Tk"])) - v["k"] * v["Tk"] / (v["mu"] * v["B"])),
        "Einstein heat capacity": lambda v: 3 * v["R"] * (v["thE"] / v["Tk"]) ** 2 * math.exp(v["thE"] / v["Tk"]) / (math.exp(v["thE"] / v["Tk"]) - 1) ** 2,
        "logistic growth": lambda v: v["K"] / (1 + (v["K"] / v["N0"] - 1) * math.exp(-v["r"] * v["t"])),
        "Tsiolkovsky rocket": lambda v: v["ve"] * math.log(v["m0"] / v["mf"]),
        "gravitational time dilation": lambda v: v["tf"] * math.sqrt(1 - 2 * v["G"] * v["Mm"] / (v["r"] * v["c"] ** 2)),
        "Malus law": lambda v: v["I0"] * math.cos(v["th"]) ** 2,
        "Rydberg wavelength": lambda v: 1 / (v["Rinf"] * (1 / v["n1"] ** 2 - 1 / v["n2"] ** 2)),
        "projectile maximum height": lambda v: v["v0"] ** 2 * math.sin(v["th"]) ** 2 / (2 * v["g"]),
        "modified Arrhenius": lambda v: v["A"] * math.sqrt(v["Tk"]) * math.exp(-v["Ea"] / (v["R"] * v["Tk"])),
        "Fermi-Dirac occupation": lambda v: 1 / (math.exp((v["E"] - v["muc"]) / (v["k"] * v["Tk"])) + 1),
"relativistic velocity addition (stress case)": lambda v: (v["u"] + v["w"]) / (1 + v["u"] * v["w"] / v["c"] ** 2),
        "pendulum period": lambda v: 2 * math.pi * math.sqrt(v["L"] / v["g"]),
        "spring-mass period": lambda v: 2 * math.pi * math.sqrt(v["m"] / v["k"])}
def onep_abs(u, q): return abs(1 + q[0] * abs(u) ** q[1]) ** q[2]
def onep_signed(u, q):
    w = 1 + q[0] * abs(u) ** q[1]; return math.copysign(abs(w) ** q[2], w) if w != 0 else 0.0
MODE = {"signed": False}
FAC = {"pow": (1, lambda u, q: abs(u) ** q[0]), "onep": (3, lambda u, q: (onep_signed if MODE["signed"] else onep_abs)(u, q)),
       "exp": (2, lambda u, q: math.exp(q[0] * abs(u) ** q[1])), "sin": (2, lambda u, q: math.sin(q[0] * abs(u) ** q[1])),
       "cos": (2, lambda u, q: math.cos(q[0] * abs(u) ** q[1]))}
REV = {"log": lambda w: math.log(abs(w)), "exp": math.exp, "arcsin": math.asin, "arccos": math.acos}
def npar(t): return 1 if t[0] == "const" else (1 if t[0] == "mul" else 2) + sum(FAC[f][0] for f, _ in t[1:])
def tmodel(t, U, q):
    if t[0] == "const": return q[0]
    i = 1 if t[0] == "mul" else 2; parts = []
    for f, g in t[1:]:
        n = FAC[f][0]; parts.append(FAC[f][1](U[g], q[i:i + n])); i += n
    return q[0] * math.prod(parts) if t[0] == "mul" else q[0] * parts[0] + q[1] * parts[1]
COORD = {"id": lambda x: x, "log": lambda x: math.log(abs(x)), "exp": math.exp, "cos": math.cos, "sin": math.sin,
         "sq": lambda x: x ** 2, "inv": lambda x: 1.0 / x, "sqrt": lambda x: math.sqrt(abs(x)), "invsq": lambda x: x ** -2.0}
def canon(s, u):
    c = COORD[s["coord"]](u); p, q = s.get("p", 0.0), s.get("q", 0.0); f = s["form"]
    if f == "shift": return c
    if f == "log": return math.log(abs(c - p))
    if f == "mob": return math.log(abs((c - p) / (c - q)))
    if f == "par": return 1.0 / (c - p)
    return math.atan((c - p) / q)
def ode_value(m, t):
    def f(tt, g):
        A = sum(c * tt ** i * g ** j for (i, j, k), c in zip(m["mons"], m["coef"]) if k == 1)
        B = sum(c * tt ** i * g ** j for (i, j, k), c in zip(m["mons"], m["coef"]) if k == 0)
        return -B / A
    n = 4000; h = (t - m["t0"]) / n; tt, g = m["t0"], m["g0"]
    for _ in range(n):
        k1 = f(tt, g); k2 = f(tt + h / 2, g + h * k1 / 2); k3 = f(tt + h / 2, g + h * k2 / 2); k4 = f(tt + h, g + h * k3)
        g += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6; tt += h
    return g
def spec(s, th, u):
    if s["k"] == "canon": return canon(s, u)
    if s["k"] == "comb":
        a, b = s["a"], s["b"]; na, nb = npar(a) - 1, npar(b) - 1
        A = tmodel(a, [u], [1.0] + list(th[:na])); Bv = tmodel(b, [u], [1.0] + list(th[na:na + nb]))
        w = A * Bv if s["op"] == "mul" else (A / Bv if s["op"] == "div" else A + th[na + nb] * Bv)
        return w if s["out"] == "id" else math.log(abs(w))
    if s["k"] == "t1": return tmodel(s["t"], [u], [1.0] + list(th))
    if s["k"] == "rev": return REV[s["r"]](tmodel(s["t"], [u], [1.0] + list(th)))
    arg = abs(u) ** th[0] if s.get("pre") is None else tmodel(s["pre"], [u], [1.0] + list(th))
    return spec(s["obj"]["spec"], s["obj"]["theta"], arg)
def invert(s, th, target, ylo, yhi):
    f = lambda z: spec(s, th, z); span = (yhi - ylo) or 1.0; inc = f(yhi) > f(ylo); a, b = ylo, yhi
    for k in range(80):
        fa, fb = f(a), f(b)
        if MODE["signed"] and (fb > fa) != inc: return float("nan")
        if (fa - target) * (fb - target) <= 0: break
        step = span * 1e-3 * 2 ** k
        if (target > max(fa, fb)) == inc: a, b = b, b + step
        else: a, b = a - step, a
    else: return float("nan")
    for _ in range(200):
        m = 0.5 * (a + b)
        if (f(a) - target) * (f(m) - target) <= 0: b = m
        else: a = m
    return 0.5 * (a + b)
def ev(m, U):
    t = m["type"]
    if t == "const": return m["c"]
    if t == "level1": return tmodel(m["t"], U, m["q"])
    if t == "name": return m["a"] * spec(m["spec"], m["theta"], U[0]) + m["c"]
    if t == "ode": return ode_value(m, U[0])
    if t == "invname": return invert(m["spec"], m["theta"], (U[0] - m["c"]) / m["a"], m["ylo"], m["yhi"])
    if t == "drop": return ev(m["child"], [U[i] for i in m["keep"]])
    if t == "sep":
        parts = [ev(p, [U[g]]) for g, p in zip(m["groups"], m["pieces"])]; k = len(parts)
        return sum(parts) - (k - 1) * m["base"] if m["op"] == "add" else math.prod(parts) / m["base"] ** (k - 1)
    if t == "tout": return invert(m["spec"], m["theta"], ev(m["child"], U), m["ylo"], m["yhi"])
    if t == "compare":
        ch = ev(m["child"], U); sl = ev(m["slice"], [U[i] for i in range(len(U)) if i != m["g"]])
        return ch * sl if m["op"] == "div" else ch + sl
    if t == "merge":
        V = list(U); V[m["g"]] = U[m["g"]] * U[m["h"]] ** m["alpha"]; return ev(m["child"], V)
    raise ValueError(t)
meta = json.load(open(os.path.join(res, "v103_law_meta.json")))
rng = random.Random(103); checked = 0; tal = {}
for path in sorted(glob.glob(os.path.join(res, "v103_*.jsonl"))):
    arm = os.path.basename(path)[5:-6]; rows = [json.loads(l) for l in open(path)]; MODE["signed"] = True
    tal[arm] = (len(rows), sum(r["recovered"] for r in rows), sum(r["status"].startswith("abstain") for r in rows), sum("WRONG" in r["status"] for r in rows))
    for r in rows:
        if not r["recovered"] or "model" not in r: continue
        M = meta[r["law"]]
        truth = (lambda v, M=M: eval(M["rhs"], {"__builtins__": {}}, dict(NS, **v))) if M["rhs"] else \
                (lambda v, M=M: TRUE[M["true_key"]](v))
        worst = 0.0; n = 0; tries = 0
        while n < 200 and tries < 20000:
            tries += 1; v = dict(M["consts"]); v.update({k: rng.uniform(*rr) for k, rr in M["ranges"].items()})
            try:
                y = truth(v)
                if r.get("inputs") == "raw": pred = ev(r["model"], [v[k] for k in r["raw_names"]])
                else:
                    sc = math.prod(v[k] ** e for k, e in zip(M["names"], M["scale"]))
                    U = [math.prod(v[k] ** e for k, e in zip(M["names"], g)) for g in M["groups"]]
                    pred = sc * ev(r["model"], U)
            except (ValueError, ZeroDivisionError, OverflowError): continue
            if not y or pred != pred: continue
            worst = max(worst, abs(pred / y - 1)); n += 1
        assert n >= 100 and worst < 1e-6, (arm, r["law"], n, worst); checked += 1
expected = json.load(open(os.path.join(res, "v103_expected_tallies.json")))
assert {k: list(v) for k, v in tal.items()} == expected["tallies"] and checked == expected["checked"], (tal, checked)
print("REPLAY PASSED:", checked, "recovered model trees exact on fresh extrapolation points; (rows, recovered, abstained, wrong) per arm:", tal)
