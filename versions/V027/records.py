from itertools import product,permutations,combinations
from collections import Counter,defaultdict
import time,json,resource
def recode(R,N,T):return sorted(tuple(N[t]-1-x for t,x in zip(T,r)) for r in R)
def groups(N):
 D=defaultdict(list);T=list(range(len(N)));E=list(product(*map(range,N)))
 P=list(product(*(permutations(range(n)) for n in N)))
 for m in range(2**len(E)):
  R=[r for i,r in enumerate(E) if m>>i&1]
  if any(sorted(tuple(p[t][x] for t,x in enumerate(r)) for r in R)<R for p in P):continue
  key=tuple(tuple(sorted(sum(r[t]==i for r in R) for i in range(n))) for t,n in enumerate(N))
  D[key].append((m,R))
 for h in D.values():
  for (i,A),(j,B) in combinations(h,2):yield [str(i)+'_'+str(j),N,T,A,B,4]
  for i,A in h:yield [str(i)+'_copy',N,T,A,recode(A,N,T),4]
def cases():
 for n,N in [('table',[3,3]),('triple',[2,2,2])]:
  for k,*z in groups(N):yield [n+k,*z]
 A=[(i,j,(i+j)%4) for i in range(4) for j in range(4)];B=[(i,j,i^j) for i in range(4) for j in range(4)]
 for k,R in [('latin',B),('latin_copy',recode(A,[4]*3,[0,1,2]))]:yield [k,[4]*3,[0,1,2],A,R,4]
 def bag(l):return [(i,) for i,n in enumerate(l) for _ in range(n)]
 for i,(x,y) in enumerate([([1,5,6],[2,3,7]),([0,3,5,6],[1,2,4,7])]):yield ['freq'+str(i),[len(x)],[0],bag(x),bag(y),4]
 for n in [6,10]:
  h=n//2;yield ['cycle'+str(n),[n],[0,0],[(i,(i+1)%n) for i in range(n)],[(i,(i+1)%h+i//h*h) for i in range(n)],4]
 def edges(A):return [(i,j) for i,r in enumerate(A) for j,x in enumerate(r) if x]
 for key,X,Y in json.load(open('data.json'))[2]:
  if key in ['1884_5907','1880_5905','2012_5941','4060_7100']:
   A=edges(X)
   yield ['graph'+key,[6],[0,0],A,edges(Y),3]
   yield ['graph'+key+'_copy',[6],[0,0],A,recode(A,[6],[0,0]),3]
def patterns(types,w=(),colors=()):
 if len(w)==len(types):yield w;return
 t=types[len(w)]
 for j,a in enumerate(colors):
  if a==t:yield from patterns(types,w+(j,),colors)
 yield from patterns(types,w+(len(colors),),colors+(t,))
def count(R,p,k,s):
 # row tuples, build join one record at a time
 d=len(p)//k
 tests=[]
 for i in range(k):
  tests.append([(j,p.index(p[i*d+j])) for j in range(d) if p.index(p[i*d+j])!=i*d+j])
 def walk(i,x):
  if i==k:return 1
  if not tests[i] and i+1==k:return len(R)
  ans=0;s['scans']+=len(R)
  for r in R:
   y=x+r
   if all(r[j]==y[h] for j,h in tests[i]):ans+=walk(i+1,y)
  return ans
 return walk(0,())
def reason(p,k,d,uniform):
 blocks=[set(p[i*d:(i+1)*d]) for i in range(k)];u=blocks[0].copy()
 for _ in range(k):
  for b in blocks:
   if b&u:u.update(b)
 if len(u)<len(set(p)):return 'split'
 if uniform and k>1 and any(sum(p.count(a)>1 for a in b)<2 for b in blocks):return 'leaf'
def search(N,T,A,B,K,guided):
 s=Counter()
 uniform=guided and len(set(T))==len(T) and len(A)==len(B) and all(len({sum(r[i]==x for r in R) for x in range(N[t])})==1 for R in [A,B] for i,t in enumerate(T))
 for k in range(1,K+1):
  L=sorted(patterns(T*k),key=lambda p:(-max(p),p));s['formed']+=len(L)
  for p in L:
   why=reason(p,k,len(T),uniform) if guided else None
   if why:s[why]+=1;continue
   s['tested']+=1
   x,y=count(A,p,k,s),count(B,p,k,s)
   if x!=y:return [k,p,x,y,s]
 return [None,None,None,None,s]
def profile(N,T,A,B,K):
 work=0
 def hist(R):
  D=Counter()
  for w in product(R,repeat=k):
   ids={};D[tuple(ids.setdefault((t,x),len(ids)) for r in w for t,x in zip(T,r))]+=1
  return D
 for k in range(1,K+1):
  x,y=hist(A),hist(B);work+=len(A)**k+len(B)**k
  if x!=y:
   p=min((p for p in x.keys()|y.keys() if x[p]!=y[p]),key=lambda p:(max(p),p))
   return [k,p,x[p],y[p],work]
 return [None,None,None,None,work]
def direct(N,T,A,B,K):
 maps=[{} for n in N];target=Counter(B);nodes=0
 def step(t,i):
  nonlocal nodes
  nodes+=1
  if t==len(N):return [dict(m) for m in maps]
  if i==N[t]:return step(t+1,0)
  for j in range(N[t]):
   if j in maps[t].values():continue
   maps[t][i]=j
   C=Counter(tuple(maps[s][x] for s,x in zip(T,r)) for r in A if all(x in maps[s] for s,x in zip(T,r)))
   if C<=target:
    v=step(t,i+1)
    if v:return v
   del maps[t][i]
  return None
 return step(0,0),nodes
if __name__=='__main__':
 start=time.perf_counter();D=list(cases());json.dump(D,open('records.json','w'));print(len(D),time.perf_counter()-start,flush=True)
 with open('records.jsonl','w') as f:
  for key,*d in D:
   z={}
   for name,m in [('fixed',lambda *a:search(*a,False)),('guide',lambda *a:search(*a,True)),('profile',profile),('direct',direct)]:
    t=time.perf_counter();a=m(*d);z[name]=[a,time.perf_counter()-t]
   print(json.dumps([key,z]),file=f,flush=True)
   assert z['fixed'][0][:4]==z['guide'][0][:4] and z['profile'][0][0]==z['fixed'][0][0]
   assert bool(z['direct'][0][0])==key.endswith('_copy')
   if key.startswith(('latin','cycle','freq','graph')):print(key,z['guide'],flush=True)
 print('time,KiB',time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
