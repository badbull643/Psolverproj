import json,time,resource,sys,statistics,math,itertools as it
from fractions import Fraction as Q
from collections import Counter
from sympy import QQ
from sympy.polys.matrices import DomainMatrix
from cases import cases
def plus(x,y,c):
 for i,v in y.items():
  z=x.get(i,0)+c*v
  if z:x[i]=z
  else:x.pop(i,None)
def bits(x):return max(abs(int(x.numerator)).bit_length(),int(x.denominator).bit_length())
def solve(data,mode,k):
 M,p,q=data;n=len(p);s=Counter();trace=[]
 def expand(rows,a):
  h={():1}
  for i in a:
   u={}
   for j,v in enumerate(rows[i]):
    if v:
     for b,w in h.items():
      t=tuple(sorted(b+(j,)));u[t]=u.get(t,0)+v*w;s['products']+=1
   h={b:v for b,v in u.items() if v}
  return h
 def g(a):return math.prod(p[i] for i in a)-math.prod(q[i] for i in a)
 def col(a):
  h={}
  for j,m in enumerate(M):
   u=expand(m,a);plus(u,{a:1},-1);h.update({(j,b):v for b,v in u.items()})
  s['columns']+=1;s['nnz']+=len(h)
  return h
 def fact(a):return math.prod(math.factorial(v) for v in Counter(a).values())
 def row(j,b):
  s['rows']+=1
  u=expand(list(zip(*M[j])),b);plus(u,{b:1},-1)
  return {a:Q(v*fact(a),fact(b)) for a,v in u.items()}
 def finish(w=None,dual=None):
  if w:
   h={}
   for a,c in w.items():plus(h,col(a),c)
   assert not h and sum(g(a)*c for a,c in w.items())
   s['columns']-=len(w);s['replay']=len(w)
  s['bits']=max(s['bits'],max(map(bits,(w or dual or {}).values()),default=0))
  return dict(k=k,stats=dict(s),trace=trace,proof=[[a,str(v)] for a,v in (w or {}).items()],dual=[[j,b,str(v)] for (j,b),v in (dual or {}).items()])
 if mode=='guide':
  h=expand([p],(0,)*k);plus(h,expand([q],(0,)*k),-1)
  d={a:Q(v*fact(a),math.factorial(k)) for a,v in h.items()};lam={}
 else:
  terms=list(it.combinations_with_replacement(range(n),k))
  if mode=='first':terms.sort(key=lambda a:g(a)==0)
  if mode=='kernel':
   H={};idx={}
   for l,a in enumerate(terms):
    for b,v in col(a).items():H.setdefault(idx.setdefault(b,len(idx)),{})[l]=QQ(v)
   B=DomainMatrix(H,(len(idx),len(terms)),QQ).nullspace().to_dod()
   s['basis_entries']=sum(map(len,B.values()))
   for z in B.values():
    w={terms[l]:Q(int(v.numerator),int(v.denominator)) for l,v in z.items()}
    if sum(g(a)*v for a,v in w.items()):return finish(w)
   return finish()
  stream=iter(terms)
 P={};R={}
 while True:
  if mode=='guide':
   if not d:return finish(dual=lam)
   a=min(d)
  else:
   a=next(stream,None)
   if a is None:return finish()
  v=col(a);w={a:Q(1)}
  for b,(u,z) in P.items():
   if b in v:
    c=-v[b];plus(v,u,c);plus(w,z,c);s['axpy']+=2
  if not v:
   if sum(g(i)*c for i,c in w.items()):return finish(w)
   s['neutral']+=1;assert mode!='guide';continue
  b=min(v);f=Q(1,v[b]);v={i:c*f for i,c in v.items()};w={i:c*f for i,c in w.items()}
  P[b]=v,w;s['basis_entries']+=len(v)+len(w)
  s['bits']=max(s['bits'],max(map(bits,it.chain(v.values(),w.values()))))
  if mode=='guide':
   trace.append([a,b]);R[b]=row(*b);s['row_entries']+=len(R[b])
   for t in reversed(P):
    u,z=P[t]
    c=sum(d.get(i,0)*x for i,x in z.items())
    if c:plus(d,R[t],-c);plus(lam,{t:1},c);s['axpy']+=1
   assert a not in d
if __name__=='__main__':
 start=time.perf_counter();C=cases();json.dump(C,open('inputs.json','w'))
 print(sys.version,'setup',time.perf_counter()-start,flush=True)
 modes=['fixed','first','guide','kernel'];out={}
 for name,*data in C:
  out[name]={}
  for r in range(3):
   for m in modes[r:]+modes[:r]:
    t=time.perf_counter();log=[]
    for k in range(1,5):
     log.append(solve(data,m,k))
     if log[-1]['proof']:break
    dt=time.perf_counter()-t
    z=out[name].setdefault(m,dict(log=log,times=[]));assert z['log']==log;z['times'].append(dt)
  print(name,[(m,len(z['log']),bool(z['log'][-1]['proof']),round(statistics.median(z['times'])*1000,2)) for m,z in out[name].items()],flush=True)
  json.dump(out,open('raw.json','w'))
 print('elapsed',time.perf_counter()-start,'rss KiB',resource.getrusage(0).ru_maxrss)
