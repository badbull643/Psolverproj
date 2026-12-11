import sympy as s, json, itertools as it, hashlib
from pathlib import Path
x,y,z,w=s.symbols('x y z w'); V=(x,y,z,w)
cases=[]
def add(name,f,n,truth=True,group='diagnostic'):
    p=s.Poly(f,*V[:n]);cases.append(dict(name=name,n=n,group=group,known_nonnegative=truth,terms=[[list(m),str(c)] for m,c in p.terms()]))
def orbit(e):
    return sum(s.prod(v**a for v,a in zip(V,m)) for m in sorted(set(it.permutations(e))))
# Complete named library, Macaulay2 SumsOfSquares documentation and Debian source 1.17.1+ds-2.
add('Motzkin',x**4*y**2+x**2*y**4-3*x**2*y**2*z**2+z**6,3,group='public')
add('Robinson',orbit((6,0,0))-orbit((4,2,0))+3*x*x*y*y*z*z,3,group='public')
add('Schmuedgen',200*(x**3-4*x*z*z)**2+200*(y**3-4*y*z*z)**2+(y*y-x*x)*x*(x+2*z)*(x*x-2*x*z+2*y*y-8*z*z),3,group='public')
add('Lax-Lax',sum(v*s.prod(v-u for u in V if u!=v) for v in V)+x*y*z*w,4,group='public')
add('Choi-Lam',x*x*y*y+y*y*z*z+x*x*z*z+w**4-4*x*y*z*w,4,group='public')
add('Scheiderer',x**4+x*y**3+y**4-3*x*x*y*z-4*x*y*y*z+2*x*x*z*z+x*z**3+y*z**3+z**4,3,group='public')
add('Harris',16*orbit((10,0,0))-36*orbit((8,2,0))+20*orbit((6,4,0))+57*orbit((6,2,2))-38*orbit((4,4,2)),3,group='public')
# Diagnostic statements fixed before solver execution. Public classical identities are not blind tasks.
add('AMGM-3',x**3+y**3+z**3-3*x*y*z,3)
add('pair-square',(x-y)**2,2)
add('fourth-flat',(x-y)**4,2)
add('two-zero-ratios',(x-y)**2*(x-2*y)**2,2)
add('scaled-square',(x-2*y)**2,2)
add('strict-offset',x*x+y*y-x*y,2)
add('Schur-3',orbit((3,0,0))-orbit((2,1,0))+3*x*y*z,3)
add('Schur-4',orbit((4,0,0))-orbit((3,1,0))+orbit((2,1,1)),3)
add('Nesbitt-cleared',2*sum(v*s.prod(sum(V[:3])-u for u in V[:3] if u!=v) for v in V[:3])-3*s.prod(sum(V[:3])-v for v in V[:3]),3)
add('Cauchy-Lagrange',(x*x+y*y)*(z*z+w*w)-(x*z+y*w)**2,4)
add('disjoint-pairs',(x-y)**2+(z-w)**2,4)
add('connected-pairs',(x-y)**2+(y-z)**2+(z-w)**2,4)
add('cyclic-square',(x*y-y*z)**2+(y*z-z*x)**2+(z*x-x*y)**2,3)
add('false-AMGM',x**3+y**3+z**3-4*x*y*z,3,False)
add('false-off-diagonal',(x-y)**2-y*y/4,2,False)
add('false-away-from-ones',x*x-5*x*y+5*y*y,2,False)
# One independently specified complete library, plus all 16 diagnostics retained.
protocol=dict(version='V12',domain='strictly positive real variables; polynomial extension to nonnegative orthant by continuity; not global real sign proof',methods=['balanced-AMGM','direct-factor-order'],repetitions=3,denominator_cap=100000,ordering_cap=24,multiplier_degrees=[0,1,2],witness_grid=['1/4','1/2','1','2','3','4'],cases=cases,public_sources=['https://macaulay2.com/doc/Macaulay2/share/doc/Macaulay2/SumsOfSquares/html/_library.html','https://sources.debian.org/src/macaulay2/1.17.1%2Bds-2/M2/Macaulay2/packages/SumsOfSquares.m2'])
Path('protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
print(len(cases), hashlib.sha256(Path('protocol.json').read_bytes()).hexdigest())
