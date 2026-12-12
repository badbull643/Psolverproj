"""Derive one local Boolean operation directly from the required returns. No gate menu."""
from itertools import product,combinations
from functools import reduce
from operator import and_
from engine import check_input
def derive(A):
 check_input(A)
 for k in range(4):
  for S in combinations(range(4),k):
   fibre=[15]*(1<<k)
   for i,a in enumerate(A):
    j=sum(((i>>(3-s))&1)<<(k-1-h) for h,s in enumerate(S))
    fibre[j]&=a
   if not all(fibre):continue
   for a,b in combinations(range(4),2):
    if all(m&((1<<a)|(1<<b)) for m in fibre):
     table=''.join('0' if m&(1<<a) else '1' for m in fibre)
     if table[0]=='1':
      a,b=b,a;table=''.join('1' if x=='0' else '0' for x in table)
     return dict(inputs=list(S),table=table,decoder=[a,b],allowed=fibre)
 return None
def oracle(A):
 # Scalar exhaustive search, independently project by selecting the literal string digits.
 X=[format(i,'04b') for i in range(16)];tries=0
 for k in range(4):
  for S in combinations(range(4),k):
   idx=[int(''.join(x[j] for j in S) or '0',2) for x in X]
   for t in product((0,1),repeat=(1<<k)-1):
    tries+=1
    labels=[set(range(4)),set(range(4))]
    for i,v in enumerate(idx):
     labels[((0,)+t)[v]].intersection_update(h for h in range(4) if A[i]>>h&1)
    if all(labels):return k,tries
 return None,tries
def check(A,obj):
 if obj is None:return
 for i,a in enumerate(A):
  x=format(i,'04b');j=int(''.join(x[h] for h in obj['inputs']) or '0',2)
  label=obj['decoder'][int(obj['table'][j])]
  if not (a>>label)&1:raise ValueError('bad label')
if __name__=='__main__':
 import sys,json
 from pathlib import Path
 a=json.loads(Path(sys.argv[1]).read_bytes())
 z=derive(a);check(a,z)
 if (None if z is None else len(z['inputs']))!=oracle(a)[0]:raise ValueError('oracle mismatch')
 print(json.dumps(z,indent=2))
