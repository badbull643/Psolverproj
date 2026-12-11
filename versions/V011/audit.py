import json,itertools,time,statistics as st,collections,sys
from fractions import Fraction as F
import sympy as s
from pathlib import Path
X=s.symbols('x y');cases={c['id']:c for c in json.load(open('protocol.json'))['cases']}; rs=json.load(open('results.json'))
# Symbolic verification replays original maps, not solver's intermediate states.
def sub(p,v,h): return s.expand(p.xreplace(dict(zip(v,h))))
def termfun(e,vars):
 p=s.Poly(e,*vars,domain=s.QQ); terms=[(exp,F(int(c.p),int(c.q))) for exp,c in p.terms()];
 def ev(vals):
  a=F(0)
  for ex,c in terms:
   v=c
   for b,i in zip(vals,ex):v*=b**i
   a+=v
  return a
 return ev

def verify(r):
 start=time.perf_counter(); case=cases[r['id']]; T=list(map(s.sympify,case['T'])); q=s.sympify(case['q']); res=r['result'];k=res['k'];h=[q]
 for _ in range(k):h.append(sub(h[-1],X,T))
 assert all(s.expand(a-s.sympify(b))==0 for a,b in zip(h,res['h']+[res['target']]))
 z=s.symbols('z0:'+str(k)); denominators=[]; globalbranch=False; functions=[]; identities=0
 for b in res['branches']:
  A=s.sympify(b['A']);B=s.sympify(b['B']); aa=sub(A,z,h[:-1]);bb=sub(B,z,h[:-1]);assert aa!=0 and s.expand(aa*h[-1]-bb)==0;identities+=1;denominators.append(aa); f=None
  if b['fallback'] is not None:
   f=s.sympify(b['fallback']); diff=h[-1]-sub(f,z,h[:-1]);assert s.expand(diff**b['power']-aa*s.sympify(b['quotient']))==0;globalbranch=True;identities+=1
  elif aa.is_number:globalbranch=True
  assert b['global_']==(f is not None or aa.is_number)
  functions.append((termfun(A,z),termfun(B,z),termfun(f,z) if f is not None else None))
 cover=None
 if not globalbranch:
  # independent explicit Bezout witness for the only multi-guard case in frozen results.
  assert case['id']=='singular_affine';x,y=X
  coeff=[s.Integer(1) if s.expand(d-x*y-1)==0 else -y if d==x else s.Integer(0) for d in denominators]; assert s.expand(sum(a*b for a,b in zip(coeff,denominators)))==1
  cover=list(map(str,coeff));identities+=1
 evT=[termfun(p,X) for p in T];evq=termfun(q,X);pairs=0;branchhits=[0]*len(functions);fallbackhits=0;maxbits=0
 for point in itertools.product(map(F,range(-2,3)),repeat=2):
  vals=[];p=point
  for i in range(9):
   vals.append(evq(p));p=tuple(f(p) for f in evT)
  pred=vals[:k]
  while len(pred)<len(vals):
   zz=pred[-k:]
   for j,(a,b,f) in enumerate(functions):
    d=a(zz)
    if d:out=b(zz)/d;branchhits[j]+=1;break
    if f is not None:out=f(zz);fallbackhits+=1;break
   else:raise AssertionError('uncovered branch')
   assert out==vals[len(pred)];pred.append(out);pairs+=1;maxbits=max(maxbits,abs(out.numerator).bit_length(),out.denominator.bit_length())
 return dict(id=r['id'],method=r['method'],repeat=r['repeat'],identity_checks=identities,point_predictions=pairs,branchhits=branchhits,fallbackhits=fallbackhits,max_output_bits=maxbits,bezout=cover,seconds=time.perf_counter()-start)
if __name__=='__main__':
 a=[verify(r) for r in rs if r['result']];Path('audit_results.json').write_text(json.dumps(a,indent=2)+'\n');print('certificates',len(a),'identity checks',sum(v['identity_checks'] for v in a),'point predictions',sum(v['point_predictions'] for v in a),'fallback hits',sum(v['fallbackhits'] for v in a),'time ms',sum(v['seconds'] for v in a)*1000,'max bits',max(v['max_output_bits'] for v in a));print('first rep',sum(v['identity_checks'] for v in a if v['repeat']==0),sum(v['point_predictions'] for v in a if v['repeat']==0));print('all checks passed')
