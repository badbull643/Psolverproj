import json,random
r=random.Random(480013)
with open('parity.jsonl','w') as out:
 for k in range(40):
  n=6+k%2
  S={0};A=[]
  while len(A)<n:
   a=r.randrange(1,2**n)
   if a in S:continue
   S|={x^a for x in S};A.append(a)
  A.append(0)
  for x in A[:-1]:A[-1]^=x
  b=r.randrange(2**n);b|=(1-b.bit_count()%2)<<n
  f=[b^sum(((a&x).bit_count()%2)<<i for i,a in enumerate(A)) for x in range(2**n)]
  assert len(set(f))==2**n and all(x.bit_count()%2 for x in f)
  w=[1 if k%4<2 else r.randint(1,5) for _ in range(n)]
  print(json.dumps(dict(id='parity'+str(k),w=w,f=f,A=A,b=b)),file=out)
