import json,time,itertools as it,math
from collections import Counter,defaultdict
start=time.perf_counter();results=dict(map(json.loads,open('records.jsonl')));D=json.load(open('records.json'));assert len(D)==len(results)==116
def hist(R,T,k):
 # exact equalities by bit sets, within-sort slot pairs
 pairs=[(i,j) for i,j in it.combinations(range(k*len(T)),2) if T[i%len(T)]==T[j%len(T)]]
 C=Counter()
 for w in it.product(R,repeat=k):
  x=sum(w,[]);C[sum(1<<h for h,(i,j) in enumerate(pairs) if x[i]==x[j])]+=1
 return C,pairs
def check_perms(N,T,A,B,key):
 if key=='cycle10':return # checked below by cycle lengths
 target=sorted(B)
 return any(sorted([[p[t][x] for t,x in zip(T,r)] for r in A])==target for p in it.product(*(it.permutations(range(n)) for n in N)))
S=defaultdict(Counter)
for key,N,T,A,B,K in D:
 z=results[key];can=key.endswith('_copy')
 assert len(A)==len(B)
 if key=='cycle10':
  def period(R):
   m=dict(R);return next(i for i in range(1,11) if __import__('functools').reduce(lambda j,_:m[j],range(i),0)==0)
  assert (period(A),period(B))==(10,5)
 else:assert check_perms(N,T,A,B,key)==can
 pi,nodes=z['direct'][0];assert bool(pi)==can
 if pi:
  assert all(sorted(m.values())==list(range(n)) for m,n in zip(pi,N))
  assert sorted([[pi[t][str(x)] for t,x in zip(T,r)] for r in A])==sorted(B)
 k,p,a,b,work=z['guide'][0];assert [k,p,a,b]==z['fixed'][0][:4]
 family=next(m for m in ['graph','freq','cycle','latin','table','triple'] if key.startswith(m))
 s=S[family];s['cases']+=1;s['copy']+=can;s['k'+str(k)]+=1;s['nodes']+=nodes
 for m,(v,t) in z.items():
  s[m+'ms']+=1000*t
  if m in ['guide','fixed']:
   for field,x in v[-1].items():s[m+field]+=x
  if m=='profile':s['sequences']+=v[-1]
 for j in range(1,(k or K)+1):
  X,P=hist(A,T,j);Y,_=hist(B,T,j)
  if j!=k:assert X==Y;continue
  assert X!=Y
  def mask(w):
   assert len(w)==j*len(T) and all(w[i]!=w[h] or t==u for i,t in enumerate(T*j) for h,u in enumerate(T*j))
   return sum(1<<l for l,(i,h) in enumerate(P) if w[i]==w[h])
  def count(C,u):return sum(y for x,y in C.items() if x&u==u)
  u=mask(p);assert count(X,u)==a!=b==count(Y,u)
  h,w,x,y,_=z['profile'][0];assert h==j and X[mask(w)]==x!=y==Y[mask(w)]
  # all lower link budgets, including redundant choices
  cost=len(p)-len(set(p))
  for r in range(cost):
   for L in it.combinations(range(len(P)),r):
    m=sum(1<<i for i in L);assert count(X,m)==count(Y,m)
 if not k:assert z['profile'][0][0] is None
print(time.perf_counter()-start);print(json.dumps(S,indent=2));json.dump(S,open('record_summary.json','w'),indent=2)
