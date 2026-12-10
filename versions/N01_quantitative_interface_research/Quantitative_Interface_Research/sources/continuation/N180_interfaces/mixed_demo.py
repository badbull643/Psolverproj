"""N180 mixed real/integer exchange demo through the N177 real engine (one constructed example).

T (integer side, private x):  x, z integers,  z = 2x + 1.
U (real side, private y):     z = y^2,  z + y^2 <= 3   (real y, z).
Interface vocabulary: z only.  Interface alphabet: interval statements lo <= z <= hi (rational).
Neither side alone entails z = 1; the exchange derives it, then U derives y^2 = 1.
Every real-side step is an exact N177 certificate replayed by the independent N177 verifier.
"""
import importlib.util, json, math, os, sys, time
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__)); n177 = os.path.join(here, '..', 'N177_real_consequences')
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
E = load('n177_engine', os.path.join(n177, 'engine.py')); Vf = load('n177_verify', os.path.join(n177, 'verify.py'))

log = []; t0 = time.time()
def real_side_interval(eqs, ineqs):
    prob = E.Problem(['z', 'y'], ineqs, eqs)
    lo = E.best_bound(prob, 'z', side='lower'); hi = E.best_bound(prob, 'z', side='upper')
    res = {}
    for tag, r in (('lower', lo), ('upper', hi)):
        ok = r['status'] == 'certified' and Vf.verify(E.export_cert(r['cert']))[0]
        res[tag] = dict(status=r['status'], bound=str(r.get('bound')), exact_optimum=r.get('exact_optimum'), verified=bool(ok))
    return res, (Fr(lo['bound']) if lo['status'] == 'certified' else None), (Fr(hi['bound']) if hi['status'] == 'certified' else None)

def integer_side(lo, hi):
    """T's engine: exact enumeration of integer z in the received bounded interval with z = 2x + 1."""
    zs = [z for z in range(math.ceil(lo), math.floor(hi) + 1) if (z - 1) % 2 == 0]
    return zs

# round 1: U -> T
U_eq, U_in = ['z - y**2'], ['3 - z - y**2']
r1, lo, hi = real_side_interval(U_eq, U_in)
log.append(dict(step='U sends interval consequences of U', certificates=r1, interval=[str(lo), str(hi)]))
zs = integer_side(lo, hi)
log.append(dict(step='T: integers z in interval with z = 2x+1', values=zs))
assert zs == [1]
# round 1: T -> U  (interval [1,1], i.e. z = 1)
r2 = E.vanishing(E.Problem(['z', 'y'], U_in, U_eq + ['z - 1']), 'y**2 - 1')
ok2 = r2['status'] == 'certified' and Vf.verify(E.export_cert(r2['cert']))[0]
log.append(dict(step='U receives z = 1 and certifies y^2 - 1 = 0 (real radical)', status=r2['status'], verified=bool(ok2)))
# controls: neither side alone entails z = 1 (exact countermodels)
ctrl_U = dict(z=Fr(1, 4), y=Fr(1, 2)); assert ctrl_U['z'] == ctrl_U['y'] ** 2 and ctrl_U['z'] + ctrl_U['y'] ** 2 <= 3
ctrl_T = dict(x=1, z=3)
log.append(dict(step='controls', U_alone_countermodel={k: str(v) for k, v in ctrl_U.items()}, T_alone_countermodel=ctrl_T,
                note='U alone allows z = 1/4; T alone allows z = 3; the conclusion z = 1 needs the exchange'))
out = dict(log=log, seconds=round(time.time() - t0, 2))
json.dump(out, open(os.path.join(here, 'mixed_demo_results.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
