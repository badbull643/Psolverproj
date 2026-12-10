import itertools as it, random, functools as ft, collections as co
import networkx as nx
R=random.Random(20261204); C=co.Counter()
class Proof:
 def __init__(self,G):
  self.G=G;self.lines=[(frozenset(),0,'T',())];self.memo={frozenset():0}
 def add(self,W,t,rule,args):
  W=frozenset(W);L=self.lines
  if rule=='M':
   A,a,*_=L[args[0]];assert W<=A and t>=a
  elif rule=='B':
   v,l,r=args;A,a,*_=L[l];B,b,*_=L[r];assert v in W and A==W-{v} and B==W-({v}|set(self.G[v])) and t==max(a,b+1)
  elif rule=='A':
   A,a,*_=L[args[0]];B,b,*_=L[args[1]];assert not A&B and W==A|B and t==a+b
  else:raise AssertionError(rule)
  L.append((W,t,rule,args));C['proof_lines']+=1;C['rule_'+rule]+=1;return len(L)-1
 def exact(self,W):
  W=frozenset(W)
  if W in self.memo:return self.memo[W]
  H=self.G.subgraph(W);parts=list(nx.connected_components(H))
  if len(parts)>1:
   l=self.exact(parts[0]);r=self.exact(W-parts[0]);out=self.add(W,self.lines[l][1]+self.lines[r][1],'A',(l,r))
  else:
   v=max(W,key=lambda v:(H.degree(v),repr(v)));l=self.exact(W-{v});r=self.exact(W-({v}|set(self.G[v])));out=self.add(W,max(self.lines[l][1],1+self.lines[r][1]),'B',(v,l,r))
  self.memo[W]=out;return out

def compile_check(P,A,labels,alice,bob,root,i0,j0,all_states=False):
 records=alice+bob;mask=(1<<len(records))-1;an=len(alice)
 xs={e:sum(1<<r for r,(_,X) in enumerate(records) if e in X) for e in set(labels.values())}
 def AND(vals):
  a=mask
  for v in vals:a&=v;C['gate_ops']+=1
  return a
 def OR(vals):
  a=0
  for v in vals:a|=v;C['gate_ops']+=1
  return a
 @ft.lru_cache(None)
 def go(l,i,j):
  W,t,rule,args=P.lines[l];assert i>=0 and j>=0 and i+j>t
  if i>len(W&A):out=0
  elif j>len(W-A):out=mask
  elif rule=='T':raise AssertionError('nonempty axiom rectangle')
  elif rule=='M':out=go(args[0],i,j)
  elif rule=='B':
   v,a,b=args;leaves=[xs[labels[frozenset((v,u))]] for u in P.G[v] if u in W and ((u in A)!=(v in A))];ex=go(a,i,j)
   if v in A:out=OR([ex,AND([go(b,max(0,i-1),j)]+leaves)])
   else:out=AND([ex,OR([go(b,i,max(0,j-1))]+leaves)])
  elif rule=='A':
   a,b=args;ta=P.lines[a][1];tb=P.lines[b][1];out=OR(AND([go(a,z,max(0,ta+1-z)),go(b,i-z,max(0,tb+1-i+z))]) for z in range(i+1))
  else:raise AssertionError(rule)
  for r,(I,X) in enumerate(records):
   if r<an and len(I&W)>=i:assert (out>>r)&1;C['positive_checks']+=1
   if r>=an and len(I&W)>=j:assert not ((out>>r)&1);C['negative_checks']+=1
  C['states']+=1;return out
 go(root,i0,j0)
 if all_states:
  for l,(W,t,*_) in enumerate(P.lines):
   for i in range(len(W&A)+1):
    for j in range(len(W-A)+1):
     if i+j>t:go(l,i,j)

def indeps(G,W):
 return [frozenset(S) for r in range(len(W)+1) for S in it.combinations(W,r) if not any(G.has_edge(a,b) for a,b in it.combinations(S,2))]

def generic():
 for n in range(2,9):
  for sample in range(20):
   G=nx.Graph();G.add_nodes_from(range(n));G.add_edges_from(e for e in it.combinations(range(n),2) if R.random()<(.2+.3*(sample%3)))
   A=frozenset(range(n//2));lab={frozenset((u,v)):(u,v) if u in A else (v,u) for u,v in G.edges if (u in A)!=(v in A)}
   al=[(I,{e for e in lab.values() if e[0] in I}) for I in indeps(G,A)];bo=[(I,{e for e in lab.values() if e[1] not in I}) for I in indeps(G,set(G)-A)]
   P=Proof(G);root=P.exact(G);t=P.lines[root][1];Q=frozenset(v for v in G if R.random()<.7);P.add(Q,t,'M',(root,));l=P.exact(A);r=P.exact(set(G)-A);P.add(G,P.lines[l][1]+P.lines[r][1],'A',(l,r))
   compile_check(P,A,lab,al,bo,root,min(t+1,len(A)),max(0,t+1-len(A)),True);C['generic_graphs']+=1

def conflict(M,k,c):
 pairs=list(it.combinations(range(M),2));pos=list(it.combinations(range(k),2));A=[('a',i,j,u,v) for i,j in pos for u,v in it.permutations(range(M),2)];B=[('b',u,v,h,l) for u,v in pairs for h,l in it.product(range(c),repeat=2)]
 G=nx.Graph();G.add_nodes_from(A+B);lab={}
 def bad(a,b,inj):
  da=dict(zip(a[1:3],a[3:5]));db=dict(zip(b[1:3],b[3:5]));return any(i in db and db[i]!=v for i,v in da.items()) or (inj and any(i!=j and v==w for i,v in da.items() for j,w in db.items()))
 for V,inj in [(A,True),(B,False)]:G.add_edges_from((a,b) for a,b in it.combinations(V,2) if bad(a,b,inj))
 for a in A:
  e=tuple(sorted(a[3:5]))
  for b in B:
   if b[1:3]==e and b[3]==b[4]:G.add_edge(a,b);lab[frozenset((a,b))]=e
 al=[];bo=[]
 for p in it.permutations(range(M),k):
  I=frozenset(('a',i,j,p[i],p[j]) for i,j in pos);X={tuple(sorted((p[i],p[j]))) for i,j in pos};assert not any(G.has_edge(a,b) for a,b in it.combinations(I,2));al.append((I,X))
 for p in it.product(range(c),repeat=M):
  I=frozenset(('b',u,v,p[u],p[v]) for u,v in pairs);X={e for e in pairs if p[e[0]]!=p[e[1]]};assert not any(G.has_edge(a,b) for a,b in it.combinations(I,2));bo.append((I,X))
 return G,frozenset(A),lab,al,bo

def cubic(G,A,labels,al,bo):
 H=nx.Graph();paths={};even={};odd={};fill={};AA=set();lab={}
 for v in G:
  d=max(1,G.degree(v));p=[(v,i) for i in range(2*d-1)];paths[v]=p;H.add_nodes_from(p);H.add_edges_from(zip(p,p[1:]));even[v]=set(p[1::2]);odd[v]=set(p[::2]);fill[v]=set()
  if v in A:AA.update(p)
 ports={(v,u):paths[v][2*i] for v in G for i,u in enumerate(G[v])}
 for u,v in G.edges:
  a,b=ports[u,v],ports[v,u];H.add_edge(a,b)
  if frozenset((u,v)) in labels:lab[frozenset((a,b))]=labels[frozenset((u,v))]
 for v in list(H):
  for j in range(3-H.degree(v)):
   p=[('pad',v,j,i) for i in range(5)];H.add_nodes_from(p);H.add_edges_from((p[a],p[b]) for a,b in it.combinations(range(4),2) if (a,b)!=(0,1));H.add_edges_from([(p[0],p[4]),(p[1],p[4]),(p[4],v)]);fill[v[0]].update(p[:2]);
   if v in AA:AA.update(p)
 assert all(d==3 for v,d in H.degree())
 def lift(records,owner):
  out=[]
  for I,X in records:
   J=set().union(*((odd[v] if v in I else even[v])|fill[v] for v in owner));assert not any(v in J for u in J for v in H[u]);out.append((frozenset(J),X));C['cubic_witnesses']+=1
  return out
 L=lift(al,A);RR=lift(bo,set(G)-A)
 for a,X in L:
  for b,Y in RR:
   E=[lab[frozenset((u,v))] for u in a for v in H[u] if v in b];assert all(e in X and e not in Y for e in E);C['cubic_pairs']+=1
 assert len(L[0][0])+len(RR[0][0])==len(al[0][0])+len(bo[0][0])+sum(map(len,even.values()))+sum(map(len,fill.values()))
 C['cubic_graphs']+=1

def selectors():
 for M,k,c in [(3,2,1),(3,3,1),(3,3,2),(4,3,2)]:
  G,A,lab,al,bo=conflict(M,k,c);a=len(al[0][0]);b=len(bo[0][0]);s,r=divmod(k,c);gap=(c-r)*(s*(s-1)//2)+r*(s*(s+1)//2)
  for I,X in al:
   for J,Y in bo:
    es=[lab[frozenset((u,v))] for u in I for v in J if G.has_edge(u,v)];assert len(es)>=gap and len(es)==len(set(es)) and all(e in X and e not in Y for e in es);C['selector_pairs']+=1
  if M==3:
   P=Proof(G);root=P.exact(G);assert P.lines[root][1]==a+b-gap;compile_check(P,A,lab,al,bo,root,a,b);C['selector_proofs']+=1
  cubic(G,A,lab,al,bo)

def rook():
 for h in range(1,25):
  G=nx.disjoint_union_all([nx.complete_graph(h+1) for _ in range(h)]);P=Proof(G);p=0;W=frozenset()
  for j in range(h):
   start=p;T=W;t=P.lines[start][1]
   for v in range(j*(h+1),(j+1)*(h+1)):
    W=W|{v};assert W-({v}|set(G[v]))==T;p=P.add(W,max(P.lines[p][1],1+t),'B',(v,p,start))
  assert len(P.lines)==h*(h+1)+1 and P.lines[p][1]==h;C['pigeonhole_proofs']+=1
if __name__=='__main__':
 generic();selectors();rook();print('seed=20261204');print('\n'.join(f'{k}={v}' for k,v in sorted(C.items())));print('ALL ASSERTIONS PASSED')
