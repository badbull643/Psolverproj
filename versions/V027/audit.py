import json,math,time,itertools as it,statistics as st
from collections import Counter,defaultdict
from sympy import Matrix,ones
start=time.perf_counter()
D,R,G=json.load(open('data.json'));D=dict(D);G={k:(A,B) for k,A,B in G}
assert len(set(R))==156 and len(G)==246
E=list(it.combinations(range(6),2))
def mask(A):return sum(2**i*A[a][b] for i,(a,b) in enumerate(E))
def degree(x):return sorted(sum((x>>i)&1 for i,e in enumerate(E) if j in e) for j in range(6))
assert set(G)=={str(a)+'_'+str(b) for a,b in it.combinations(sorted(R),2) if degree(a)==degree(b)}|{str(a)+'_copy' for a in R}
for name,(A,B) in G.items():
 i,j=name.split('_');assert mask(A)==int(i) and all(M[a][b]==M[b][a] and M[a][a]==0 for M in [A,B] for a,b in E)
 if j=='copy':assert B==[row[::-1] for row in A[::-1]]
 else:
  assert mask(B)==int(j)
  assert all(any(A[a][b]!=B[p[a]][p[b]] for a,b in E) for p in it.permutations(range(6)))
seen=set();expected={(n,'dev') for n in D}|{(n,'plain') for n in G}
summary=defaultdict(Counter)
def length(e):
 if e[0]=='f':return (0,0,1)
 if e[0]=='a':
  k,t,z=length(e[2]);return k,t+1,z+1
 x,y,t=length(e[1]);a,b,u=length(e[2]);return max(x,a)+1,max(y,b)+1,t+u+1
def lower(g,F,M,k):
 V=Matrix.hstack(*F)
 for t in range(k):
  while True:
   W=Matrix.hstack(V,*(m*V for m in M));W=Matrix.hstack(*W.columnspace())
   if W.cols==V.cols and V.rank()==V.cols:break
   V=W
  assert (g.T*W).is_zero_matrix
  if t<k-1:V=Matrix.hstack(*(x.multiply_elementwise(y) for x,y in it.combinations_with_replacement(W.columnspace(),2)))
for line in open('raw.jsonl'):
 name,b,z,*tail=json.loads(line);s=summary[b];assert (name,b) not in seen;seen.add((name,b))
 if b=='dev':
  a,f,m=D[name];g=Matrix(a);F=[ones(len(a),1)]+list(map(Matrix,f));M=list(map(Matrix,m))
 else:
  A,B=G[name];p=tail[0][0];assert (p is not None)==name.endswith('_copy')
  if p:assert sorted(p)==list(range(6)) and all(A[i][j]==B[p[i]][p[j]] for i,j in E)
  import sympy as sy
  if b=='marked':
   M=[sy.diag(*([Matrix(A)]*6+[Matrix(B)]*6))]
   I=list(sy.eye(6));g=Matrix(I+[-x for x in I]);F=[ones(72,1),Matrix(I*2)]
  else:
   M=[sy.diag(Matrix(A),Matrix(B))];g=Matrix([1]*6+[-1]*6);F=[ones(12,1)]
   s['iso_ms']+=1000*st.median(tail[1])
  s['encode_ms']+=1000*tail[2]
 def ev(e):
  if e[0]=='f':return F[e[1]]
  if e[0]=='a':return M[e[1]]*ev(e[2])
  assert e[0]=='p';return ev(e[1]).multiply_elementwise(ev(e[2]))
 k=z['guide'][0]['depth'];assert k==z['fixed'][0]['depth']
 s[str(k)]+=1
 if k is None and b=='plain':expected.add((name,'marked'))
 if k:lower(g,F,M,k)
 for m,(res,times) in z.items():
  assert len(times)==3;s[m+'ms']+=1000*st.median(times)
  if m=='refine':continue
  for key,val in res['stats'].items():
   if key=='pivot_bits':s[m+key]=max(s[m+key],val)
   else:s[m+key]+=val
  if k is not None:
   e=res['expr'];assert g.dot(ev(e))==res['value']!=0
   h,t,u=length(e);assert h==k
   s[m+'maxnodes']=max(s[m+'maxnodes'],u);s[m+'maxdepth']=max(s[m+'maxdepth'],t)
   if t==0 and m=='guide':s['seed']+=1
  else:
   # the recorded basis must span a closed space by direct matrix rank
   V=[ev(e) for e in res['basis']];X=Matrix.hstack(*V);assert (g.T*X).is_zero_matrix
   if m=='guide':
    assert res['basis']==z['fixed'][0]['basis']
    Y=Matrix.hstack(X,*F,*(m*X for m in M),*(a.multiply_elementwise(b) for a,b in it.combinations_with_replacement(V,2)))
    from sympy.polys.matrices import DomainMatrix
    assert DomainMatrix.from_Matrix(Y).rank()==len(V)==DomainMatrix.from_Matrix(X).rank()
 # recompute partition using sorted sets of member indices
 prev=[tuple(int(x[j]) for x in F) for j in range(len(g))]
 for c in z['refine'][0]['log']:
  assert len(set(prev))==len(set(zip(prev,c)))==len(set(c))
  parts=[[j for j,v in enumerate(c) if v==i] for i in sorted(set(c))]
  prev=[(c[i],*(sum(m[i,j] for j in P) for m in M for P in parts)) for i in range(len(c))]
 ok=any(sum(g[i] for i in P) for P in parts)
 assert ok==z['refine'][0]['proved']==(k is not None)
 if not ok:assert len(set(prev))==len(parts)
assert seen==expected
print(len(seen),time.perf_counter()-start);print(json.dumps(summary,indent=2));json.dump(summary,open('summary.json','w'),indent=2)
