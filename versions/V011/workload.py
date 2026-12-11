import json,time,itertools,statistics as st
from pathlib import Path
from fractions import Fraction as F
import sympy as s
from audit import termfun
from experiment import solve
cfg=json.load(open('protocol.json'));main=json.load(open('results.json'));W=json.load(open('workload_protocol.json')); X=s.symbols('x y'); points=sorted(itertools.product(range(-5,5),repeat=2),key=lambda p:(sum(v*v for v in p),p));points=[tuple(map(F,p)) for p in points];eligible={r['id'] for r in main if r['method']=='selective' and r['repeat']==0 and r['result']};rows=[]
def direct(c,b):
 start=time.perf_counter(); T=[termfun(s.sympify(t),X) for t in c['T']]; q=termfun(s.sympify(c['q']),X); prep=time.perf_counter()-start; vals=[];ev=time.perf_counter()
 for p in points[:b]:
  for _ in range(W['horizon']):p=tuple(f(p) for f in T)
  vals.append(q(p))
 return vals,dict(discovery=0,prepare=prep,evaluate=time.perf_counter()-ev)
def compiled(c,b,method):
 res=solve(c,method);assert res['result']; d=res['result']; start=time.perf_counter(); k=d['k']; z=s.symbols('z0:'+str(k)); initial=[termfun(s.sympify(h),X) for h in d['h']]; funcs=[(termfun(s.sympify(f['A']),z),termfun(s.sympify(f['B']),z),termfun(s.sympify(f['fallback']),z) if f['fallback'] is not None else None) for f in d['branches']]; prep=time.perf_counter()-start; vals=[];ev=time.perf_counter()
 for p in points[:b]:
  seq=[f(p) for f in initial]
  while len(seq)<=W['horizon']:
   zz=seq[-k:]
   for a,num,f in funcs:
    den=a(zz)
    if den:seq.append(num(zz)/den);break
    if f is not None:seq.append(f(zz));break
   else:raise AssertionError('uncovered')
  vals.append(seq[W['horizon']])
 return vals,dict(discovery=res['seconds'],prepare=prep,evaluate=time.perf_counter()-ev)
for rep in range(3):
 for c in cfg['cases']:
  if c['id'] not in eligible:continue
  for b in W['batch_sizes']:
   out={}
   for method in (['direct','selective','elimination'] if rep%2==0 else ['elimination','selective','direct']):
    vals,cost=direct(c,b) if method=='direct' else compiled(c,b,method);out[method]=vals;rows.append(dict(id=c['id'],batch=b,method=method,repeat=rep,**cost,total=sum(cost.values()),max_output_bits=max(max(abs(v.numerator).bit_length(),v.denominator.bit_length()) for v in vals)))
   assert out['direct']==out['selective']==out['elimination']
 Path('workload_results.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('repeat',rep,'completed',flush=True)
for b in W['batch_sizes']:
 print('batch',b)
 med={m:{i:st.median(v['total'] for v in rows if v['batch']==b and v['method']==m and v['id']==i) for i in eligible} for m in ['direct','selective','elimination']}
 for m in med:print(m,'sum medians ms',sum(med[m].values())*1000,'wins against direct',sum(med[m][i]<med['direct'][i] for i in eligible))
print('all exact output batches agree')
