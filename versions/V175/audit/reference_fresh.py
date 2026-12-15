"""Independent reference computations after 160 measured executions completed.
Reuse exposed reference algorithms on analogous inputs; new constraint
forms checked with independent math/DP/enumeration/ILP. No engine imports."""
import json,math,itertools,time
from pathlib import Path
import sympy as sp
from inherited_reference import solve as old, opt_ind, residues, ref, rng
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'cases/fresh/index.json').read_text())
# Crosswalk of analogous literal problem shapes, not numerical answers.
MAP={'N2':'N3','N4':'N6','A1':'A1','A3':'A5','C1':'C2','C2':'C4','C3':'C6','C4':'C5',
     'G2':'G4','G3':'G6','H1':'H2','H2':'H3','H3':'H5','H4':'H6',
     'L2':'L4','L3':'L5','L4':'L6','S1':'S2','S2':'S4','S3':'S5','S4':'S6','D1':'D2','D3':'D5','D4':'D6'}
def solve(k,p):
    if k in MAP:
        r=old(MAP[k],p)
        if k=='L4':
            # The attaining equal-coordinate point is inside the box (radius 4).
            assert p['lo']<=-math.sqrt(p['r2']) and p['hi']>=math.sqrt(p['r2'])
            r['method']='Cauchy-Schwarz and equal-coordinate attaining point in box; if bound exceeds threshold use that counterexample'
        return r
    if k=='N1':return ref(sum(x%p['m']==0 or x%p['k']==0 for x in rng(p)),'independent interval enumeration')
    if k=='N3':
        c=residues(p['lo'],p['hi'],p['m']);return ref(sum(a for i,a in enumerate(c) if pow(i,p['pow'],p['m'])==p['r']),'exact periodic residue-class counts')
    if k=='A2':return ref(sum(x*y==p['p'] for x,y in itertools.product(rng(p),repeat=2)),'independent ordered integer pair enumeration')
    if k=='A4':
        x=sp.Symbol('x');f=sp.Poly(x**p['pow6']-p['a']*x**p['pow4']+p['b']*x**p['pow2'],x)
        return ref(int(f.sqf_part().count_roots(p['lo'],p['hi'])),'square-free polynomial exact real root count')
    if k=='G1':return ref(sum((x-p['a'])**2+(y+p['b'])**2<=p['r2'] for x,y in itertools.product(rng(p),repeat=2)),'independent lattice enumeration')
    if k=='G4':
        score=sp.sqrt((p['a']**2+p['b']**2)*p['r2'])
        # Equal-to-weight-vector coordinates give equality in Cauchy-Schwarz.
        for co in (p['a'],p['b']):
            x=co*sp.sqrt(sp.Rational(p['r2'],p['a']**2+p['b']**2));assert p['lo']<=x<=p['hi']
        return ref(str(score),'exact weighted Cauchy-Schwarz bound and attaining feasible point')
    if k=='L1':return ref(any(a[p['a']]+a[p['b']]+a[p['c']]==p['t'] and a[p['c']]==a[p['d']] for a in itertools.product(range(2),repeat=p['n'])),'independent Boolean enumeration')
    if k=='D2':return opt_ind(list(rng(p)),lambda a,b:(a-b)%p['m']==0 or abs(a-b)==p['a'])
    raise KeyError(k)
if __name__=='__main__':
    out={}
    for r in rows:
        k=r['id'];t=time.monotonic()
        try:z=solve(k,r['params'])
        except Exception as e:z=dict(exact=False,answer=None,error=repr(e))
        z['seconds']=time.monotonic()-t;out[k]=z
        print(k,z.get('answer'),z.get('exact'),round(z['seconds'],3),z.get('error',''),flush=True)
        (ROOT/'references.json').write_text(json.dumps(dict(exposed=json.loads((ROOT/'exposed_references.json').read_text()),fresh=out),indent=1,sort_keys=True)+'\n')
