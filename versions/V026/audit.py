import json,time,itertools as it,math,statistics as st
from sympy import QQ,ring
from collections import Counter
start=time.perf_counter()
raw=json.load(open('raw.json'));C=json.load(open('inputs.json'));assert len(C)==len(raw)==37
summary={};proofs=duals=checks=0
for name,ms,p,q in C:
 n=len(p);R,*X=ring('x:'+str(n),QQ)
 Y=[[sum((a*x for a,x in zip(row,X)),R.zero) for row in m] for m in ms]
 def prod(a,y):return math.prod((y[i] for i in a),start=R.one)
 def diff(a):return math.prod(p[i] for i in a)-math.prod(q[i] for i in a)
 def power(a):return tuple(a.count(i) for i in range(n))
 def rat(v):
  a,_,b=v.partition('/');return QQ(int(a),int(b or 1))
 z=raw[name];gd=z['guide']['log']
 for k,t in enumerate(gd,1):
  assert t['k']==k
  if not t['proof']:
   L={(j,power(b)):rat(v) for j,b,v in t['dual']}
   for a in it.combinations_with_replacement(range(n),k):
    val=0
    for j,y in enumerate(Y):
     if L:val+=sum(v*L.get((j,b),0) for b,v in (prod(a,y)-prod(a,X)).items())
    assert diff(a)==val
    checks+=1
   duals+=1
 for mode,h in z.items():
  assert [(t['k'],bool(t['proof'])) for t in h['log']]==[(t['k'],bool(t['proof'])) for t in gd]
  assert gd[-1]['proof'] or len(gd)==4
  w=h['log'][-1]['proof']
  if w:
   assert all(len(a)==len(gd) for a,v in w)
   def ev(y):return sum(prod(a,y)*rat(v) for a,v in w)
   assert all(ev(y)==ev(X) for y in Y) and sum(diff(a)*rat(v) for a,v in w)
   proofs+=1
  key=('sparse' if name.startswith('S') else 'dense' if name.startswith('D') else 'dev')+' '+mode
  c=summary.setdefault(key,Counter());c['ms']+=st.median(h['times'])*1000;c['cases']+=1;c['proved']+=bool(w);c['d'+str(len(gd))]+=bool(w)
  for t in h['log']:
   s=t['stats']
   for f in ['columns','rows','products','replay','neutral','axpy']:c[f]+=s.get(f,0)
   c['peak_entries']=max(c['peak_entries'],s.get('basis_entries',0)+s.get('row_entries',0))
   c['bits']=max(c['bits'],s['bits'])
print('proofs duals identities',proofs,duals,checks)
roots=json.load(open('roots.json'));bad=0
for r in [2,-1]:
 for m in ['linear','closure']:
  log=roots[str(r)+m][0];assert len(log)==24
  for key,(ok,_,cert) in log.items():
   p=list(map(int,key));opp=all(p[i]^2==p[i^2] for i in range(4))
   assert ok==(opp and (m=='linear' or r==2 or (p[0]+p[1])%4==1))
   if ok:continue
   # root j = a*i^j for r=2, zeta^(2j+1) otherwise
   def check(indices):
    d=Counter()
    for a,v in cert:
     h=sum(indices[i] for i in a)
     if r==2:d[len(a)%4,h%2]+=rat(v)*2**(len(a)//4)*(-1)**(h//2)
     else:
      t=2*h+len(a);d[t%4]+=rat(v)*(-1)**(t//4)
    return any(d.values())
   assert not check(range(4)) and check(p);bad+=1
  if m=='closure':assert sum(t[0] for t in log.values())==roots[str(r)+'sympy'][0]
print('root records 96, checked conflicts',bad)
for key,c in summary.items():print(key,dict(c))
json.dump(summary,open('summary.json','w'),indent=2)
print('audit seconds',time.perf_counter()-start)
