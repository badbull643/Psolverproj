import itertools as it,time,json,resource
from collections import Counter,defaultdict
from records import patterns
def constraints(N,A,B):
 d=len(N);uni=set();keys=set()
 for s in range(1<<d):
  J=[i for i in range(d) if s>>i&1]
  size=1
  for i in J:size*=N[i]
  C=[Counter(tuple(r[i] for i in J) for r in R) for R in [A,B]]
  if len(A)==len(B) and all(not c or (len(c)==size and len(set(c.values()))==1) for c in C):uni.add(s)
  if all(len(c)==len(R) for c,R in zip(C,[A,B])):keys.add(s)
 return uni,keys
def norm(cols,perm):
 ids={};return tuple(ids.setdefault((t,c[i]),len(ids)) for i in perm for t,c in enumerate(cols))
def build(d,k,U,K):
 L=list(patterns([0]*k));S=Counter();ans=set()
 def step(cols,shared,pairs):
  t=len(cols);left=(1<<d)-(1<<t)
  if any((a|left) in U for a in shared):S['uniform']+=1;return
  if any(a in K for a in pairs):S['key']+=1;return
  if t==d:
   S['completed']+=1;ans.add(min(norm(cols,p) for p in it.permutations(range(k))));return
  for c in L:
   S['prefix']+=1
   step(cols+[c],[a|((c.count(c[i])>1)<<t) for i,a in enumerate(shared)],
        [a|((x==y)<<t) for a,(x,y) in zip(pairs,it.combinations(c,2))])
 step([],[0]*k,[0]*(k*(k-1)//2))
 return sorted(ans,key=lambda p:(-max(p),p)),S
def join(R,d,p):
 H=[];steps=0
 for i in range(len(p)//d):
  v=p[i*d:i*d+d];J=[j for j,x in enumerate(v) if p.index(x)<i*d]
  m=defaultdict(list)
  for r in R:m[tuple(r[j] for j in J)].append(tuple(r))
  H.append(([p.index(v[j]) for j in J],m))
 def rec(i,x):
  nonlocal steps
  J,m=H[i];rows=m.get(tuple(x[j] for j in J),());steps+=1
  if i+1==len(H):return len(rows)
  return sum(rec(i+1,x+r) for r in rows)
 return rec(0,()),steps
def solve(N,A,B,cap):
 d=len(N);U,K=constraints(N,A,B);log=[]
 for k in range(1,cap+1):
  patterns_k,s=build(d,k,U,K);sol=[]
  for p in patterns_k:
   a,x=join(A,d,p);b,y=join(B,d,p);s['lookups']+=x+y
   if a!=b:sol.append([p,a,b])
  log.append([k,s,len(patterns_k),sol])
  if sol:break
 return [sorted(U),sorted(K),log]
def reduced(n):
 L=tuple(range(n));rows=[[p for p in it.permutations(L) if p[0]==i] for i in L]
 def rec(X):
  if len(X)==n:yield X;return
  for p in rows[len(X)]:
   if all(all(a!=b for a,b in zip(p,r)) for r in X):yield from rec(X+(p,))
 yield from rec((L,))
def orbit(X):
 n=len(X);L=range(n)
 for i,j in it.product(L,repeat=2):
  a=X[i][j]
  for tail in it.permutations(range(1,n)):
   f=tail[:a]+(0,)+tail[a:]
   I=sorted(L,key=lambda x:f[X[x][j]]);J=sorted(L,key=lambda y:f[X[i][y]])
   yield tuple(tuple(f[X[x][y]] for y in J) for x in I)
def rect(X):
 P=list(it.combinations(range(len(X)),2))
 return sum(X[i][a]==X[j][b] and X[i][b]==X[j][a] for i,j in P for a,b in P)
if __name__=='__main__':
 clock=time.perf_counter;start=clock();D=json.load(open('records.json'));old=dict(map(json.loads,open('records.jsonl')))
 out={};stats=Counter()
 for key,N,T,A,B,cap in D:
  if len(set(T))!=len(T):continue
  t=clock();U,K,log=solve(N,A,B,cap);dt=clock()-t
  out[key]=[U,K,log,dt];stats['seconds']+=dt
  for k,s,num,sol in log:stats.update(s);stats['tested']+=num
  i,p,*_=old[key]['fixed'][0]
  assert (i is None)==(not sol)
  if sol:assert i==k and len(set(p))==len(set(sol[0][0]))
 print(len(out),stats,flush=True);json.dump(out,open('inverse.json','w'))
 U,K,log,_=out['latin'];P=[s[0] for s in log[-1][3]]
 assert len(P)==log[-1][2]==1
 for n in [4,5,6]:
  t=clock();pool=set(reduced(n));num=len(pool);gt=clock()-t;results=[];S=Counter()
  while pool:
   t=clock();X=min(pool);H=set(orbit(X));assert H<=pool;pool-=H;S['classify']+=clock()-t
   t=clock();R=[(i,j,z) for i,row in enumerate(X) for j,z in enumerate(row)]
   a,b=constraints([n]*3,R,R);assert (sorted(a),sorted(b))==(U,K)
   S['constraints']+=clock()-t;t=clock();v,c=join(R,3,P[0]);S['join']+=clock()-t;S['lookups']+=c
   t=clock();w=rect(X);S['rectangle']+=clock()-t;assert v==n*n+4*w
   results.append([X,len(H),v,w])
  C=Counter(z[2] for z in results);print(n,num,gt,len(results),C,sum(x*(x-1)//2 for x in C.values()),S,flush=True)
  json.dump([n,num,gt,results,S],open('latin%d.json'%n,'w'))
 print(clock()-start,resource.getrusage(0).ru_maxrss)
