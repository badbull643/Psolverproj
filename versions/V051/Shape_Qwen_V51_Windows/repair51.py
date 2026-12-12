"""A proof either closes at a parity leaf or covers both values of the next bit."""
from controller import Controller,number,bits,require
from math49 import span,positions,support,check
from verify import verify,sat
from itertools import product
CAP=32
class Budget(Exception):pass
def repair(t,code,limit=CAP):
 v=verify(t,code)
 require(v['feasible'] and v['rows_ok'],'unverified inputs')
 lower=v['bound'];witness=code[:8];trees=[];seen=0;aborted=False
 rows=span(t) if not v['certificate'] else []
 def search(s,k):
  nonlocal seen
  if seen>=limit:raise Budget
  seen+=1
  taken=s.count('1');free=255^(2**len(s)-1);val=number(s)
  need=sorted(((a&free,p) for a,b,p in rows if (a&val).bit_count()%2!=b),key=lambda z:(z[0].bit_count(),z))
  if need and not need[0][0]:return None,{'odd':[bits(need[0][1],5)]}
  used=0;pack=[]
  for m,p in need:
   if not used&m:
    used|=m;pack.append(bits(p,5))
  if taken+len(pack)>k:return None,{'odd':pack}
  if len(s)==8:return s,None
  pref=code[len(s)]
  child={}
  for b in (pref,str(1-int(pref))):
   x,child[b]=search(s+b,k)
   if x is not None:return x,None
  return None,child
 while lower<witness.count('1'):
  try:x,tree=search('',lower)
  except Budget:
   aborted=True;break
  if x is not None:
   witness=x;break
  trees.append(tree);lower+=1
 return dict(draft=code,witness=witness,lower=lower,upper=witness.count('1'),trees=trees,
             complete=lower==witness.count('1'),nodes=seen,aborted=aborted)
def symbolic(t,arm='D'):
 c=Controller(t,arm);s=''
 while len(s)<33:
  opts=c.options(s)
  s+=str(max((j for j,(why,_) in enumerate(opts) if why is None),key=lambda j:opts[j][1]))
 return s
def conventional(t):
 # Explicit row reduction over GF(2), then enumerate only the free coordinates.
 rows=[a|(((t['b']>>i)&1)<<8) for i,a in enumerate(t['A'])]
 piv=[]
 for i in range(8):
  h=len(piv);k=next((j for j in range(h,len(rows)) if rows[j]>>i&1),None)
  if k is None:continue
  piv.append(i);rows[h],rows[k]=rows[k],rows[h]
  for j,r in enumerate(rows):
   if j!=h and r>>i&1:rows[j]^=rows[h]
 require(len(piv)==5,'rank assumption')
 free=[i for i in range(8) if i not in piv];out=[]
 for sel in product((0,1),repeat=len(free)):
  x=sum(b<<j for j,b in zip(free,sel))
  for j,r in zip(piv,rows):x|=((r>>8)^((r&x).bit_count()%2))<<j
  out.append(bits(x,8))
 return out
