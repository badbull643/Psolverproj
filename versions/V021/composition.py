import itertools,json,time,pathlib
import sympy as s
from sympy.abc import x
from experiment import parts
P=json.load(open('protocol.json'));start=time.perf_counter();fs={c['id']:s.sympify(c['expr'],locals={'x':x}) for c in P['integrals']};setup=time.perf_counter();H={k:parts(f)[1] for k,f in fs.items()};setup_ms=(time.perf_counter()-setup)*1e3
# Independent criterion from pole orders: proper primitive has denominator dividing gcd(q,q').
def ansatz(f):
 p,q=map(lambda z:s.Poly(z,x,domain='QQ'),f.as_numer_denom());_,p=p.div(q);g=q.gcd(q.diff());m=g.degree()
 if m==0:return p.is_zero
 vs=s.symbols(f'a0:{m}');u=sum(vs[i]*x**i for i in range(m));num=s.cancel(s.diff(u/g.as_expr(),x)-p.as_expr()/q.as_expr()).as_numer_denom()[0];return s.linsolve(s.Poly(num,x).all_coeffs(),vs)!=s.EmptySet
rows=[];pred_ms=ref_ms=0
for i,j in itertools.combinations(fs,2):
 for sign in (1,-1):
  t=time.perf_counter();hh=s.cancel(H[i]+sign*H[j]);pred=hh==0;pred_ms+=(time.perf_counter()-t)*1e3
  t=time.perf_counter();f=s.cancel(fs[i]+sign*fs[j]);ref=ansatz(f);ref_ms+=(time.perf_counter()-t)*1e3
  assert pred==ref
  local=int(H[i]!=0)+int(H[j]!=0)
  rows.append({'i':i,'j':j,'sign':sign,'local_nonrational':local,'rational_combined':pred,'combined_zero':f==0,'combined':str(f),'residual':str(hh)})
a=s.S.One/x;b=1/x**2-1/x;assert parts(a)[1]!=0 and parts(b)[1]!=0 and ansatz(s.cancel(a+b));assert s.cancel(parts(a)[1]+parts(b)[1])==0
res={'cases':len(rows),'rational_combined':sum(r['rational_combined'] for r in rows),'cancelled_switches':[r for r in rows if r['local_nonrational'] and r['rational_combined']],'setup_ms':setup_ms,'prediction_ms':pred_ms,'independent_reference_ms':ref_ms,'total_seconds':time.perf_counter()-start,'rows':rows};pathlib.Path('composition_results.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k!='rows'},indent=2))
