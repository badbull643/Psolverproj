"""Independent checker. Use normal Python with assertions enabled."""
import sys,json,time
if not __debug__:raise RuntimeError("Enable assertions")
def verify(a):
 t=a['task'];w=t['w'];f=t['f'];n=len(w);N=2**n
 assert 1<=n<=8 and len(f)==N and all(type(x)==int and 0<x<100 for x in w)
 binary=isinstance(f,str)
 if binary:assert set(f)<=set('01')
 else:assert type(f)==list and all(type(x)==int and 0<x<=65535 for x in f)
 def valid(x,j):return (int(f[x])==j if binary else f[x]>>j&1)
 def tree(p,S,I):
  if 'out' in p:
   assert type(p['out'])==int and 0<=p['out']<16 and all(valid(x,p['out']) for x in S)
   c=0
  else:
   i=p['i'];assert type(i)==int and i in I and len(p['children'])==2
   c=w[i]+max(tree(q,[x for x in S if x>>i&1==j],I-{i}) for j,q in enumerate(p['children']))
  assert type(p['cost'])==int and p['cost']==c
  return c
 c=tree(a['plan'],range(N),set(range(n)))
 used=set()
 def proof(M,X,b):
  if b<=0:return
  k=str(M*N+X)+'.'+str(b)
  if k in used:return
  used.add(k);p=a['nodes'][k]
  I=[i for i in range(n) if M>>i&1]
  S=[j for j in range(N) if j&M==j]
  assert not any(all(valid(X+j,h) for j in S) for h in range(2 if binary else 16))
  if p=='degree':
   if binary:
    assert any(sum(w[i] for i in I if m>>i&1)>=b and sum((-1)**j.bit_count()*int(f[X+j]) for j in S if j&m==j) for m in reversed(S))
   else:assert min(w[i] for i in I)>=b
  else:
   assert set(p)=={str(i) for i in I if w[i]<b}
   for i in I:
    if w[i]<b:
     j=p[str(i)];assert type(j)==int and j in (0,1)
     proof(M-2**i,X+j*2**i,b-w[i])
 assert type(a['ok'])==bool
 if a['ok']:proof(N-1,0,c)
 assert used==set(a['nodes'])
 return c
if __name__=='__main__':
 for file in sys.argv[1:]:
  for l in open(file,encoding='utf8'):
   if l.strip():
    a=json.loads(l);start=time.perf_counter();c=verify(a)
    print(a['task'].get('id','custom'),a['mode'],c,'optimal' if a['ok'] else 'upper-only',time.perf_counter()-start)
