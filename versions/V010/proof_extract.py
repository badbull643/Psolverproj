"""Extract exact iterate formula using a nilpotent finite-difference operator.
Exploratory after primary polynomial closure; emits symbolic identity certificates.
"""
import json,time
from pathlib import Path
import sympy as s
x,y,t=s.symbols('x y t');P=json.loads(Path('protocol.json').read_text());R=json.loads(Path('polynomial_results.json').read_text());out=[]
def decode(p):return sum(s.Rational(v)*x**k[0]*y**k[1] for k,v in p)
for c,r in zip(P['polynomial_cases'],R):
 assert c['name']==r['name'];start=time.perf_counter_ns();B=[decode(p) for p in r['basis']];maps=[[s.sympify(v) for v in m] for m in c['maps']];qs=[s.sympify(q) for q in c['queries']]
 def pull(p,m):return s.expand(p.subs({x:m[0],y:m[1]},simultaneous=True))
 # validate discovery chain: raw candidate from previous certified basis, scale/reduction equation
 proven=[]
 for d in r['derivations']:
  src=d['source'];p=qs[src[1]] if src[0]=='query' else pull(proven[src[1]],maps[src[2]]);assert s.expand(p-decode(d['candidate']))==0
  for b in proven:
   k=str(s.Poly(b,x,y).terms()[0][0]);p-=s.Rational(d['reductions'].get(k,'0'))*b
  b=decode(d['basis']);assert s.expand(p-s.Rational(d['scale'])*b)==0;proven.append(b)
 assert proven==B
 if r['status']!='closed' or len(maps)!=1:continue
 q=qs[0];d=q;diffs=[]
 for k in range(len(B)+1):
  if d==0:break
  diffs.append(d);d=s.expand(pull(d,maps[0])-d)
 if d!=0:out.append(dict(name=c['name'],status='not_nilpotent_on_query'));continue
 def binomial_poly(t,k):return s.prod(t-j for j in range(k))/s.factorial(k)
 F=s.expand(sum(binomial_poly(t,k)*d for k,d in enumerate(diffs)));assert s.expand(F.subs(t,0)-q)==0
 # F(t+1,x,y) = F(t, T(x,y)), with F(0)=q; exact induction certificate
 assert s.expand(F.subs(t,t+1)-pull(F,maps[0]))==0
 out.append(dict(name=c['name'],status='proved_by_induction',differences=list(map(str,diffs)),formula=str(F),base_identity=True,step_identity=True,elapsed_ns=time.perf_counter_ns()-start));print(c['name'],F)
Path('proof_certificates.json').write_text(json.dumps(out,indent=2))
