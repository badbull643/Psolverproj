"""Translate source certificates to Chvatal + disjoint addition; replay all inferences."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'reference'))
from context_solver import vertices, incident, delete, tau, lp2, complete_graph, fact, dead, residual, isdead
from global_languages import build
from verify_context import verify, convert_example
from collections import Counter
from itertools import combinations
from fractions import Fraction
from math import factorial, prod

class Chv:
    def __init__(self,G):
        self.G=G; self.V=vertices(G); self.lines=[]; self.rules=[]
        self.ax=self.emit(frozenset(),0,('ax',))
    def emit(self,W,t,rule):
        assert W<=self.V and 0<=t<=len(self.V)
        self.lines.append((frozenset(W),t));self.rules.append(rule);return len(self.lines)-1
    def N(self,v):return vertices(incident(self.G,{v}))|{v}
    def mono(self,i,W,t):
        S,r=self.lines[i]; assert W<=S and r<=t,(S,r,W,t)
        if (S,r)==(W,t):return i
        return self.emit(W,t,('mono',i))
    def branch(self,W,v,i,j):
        assert v in W and self.lines[i][0]==W-{v} and self.lines[j][0]==W-self.N(v)
        return self.emit(W,max(self.lines[i][1],1+self.lines[j][1]),('branch',v,i,j))
    def pad(self,i,W):
        A,t=self.lines[i];assert A<=W
        for v in sorted(W-A):
            B=A|{v};j=self.mono(i,B-self.N(v),t);i=self.branch(B,v,i,j);A=B;t+=1
        return i
    def add(self,i,j):
        A,t=self.lines[i];B,r=self.lines[j];assert not A&B
        return self.emit(A|B,t+r,('add',i,j))
    def goal(self,s):
        if s[0]=='i':return vertices(s[1]),len(vertices(s[1]))-s[2]-1
        _,owner,A,D,c=s;U=vertices(owner[1])-A;Phi=vertices(incident(D,A))-A
        return U-Phi,len(U)-c-1
    def matching(self,E):
        adj={v:[] for v in vertices(E)}
        for a,b in E:adj[a].append(b);adj[b].append(a)
        m={}
        def aug(v,seen):
            for u in adj[v]:
                if u in seen:continue
                seen.add(u)
                if u not in m or aug(m[u],seen):m[u]=v;return True
            return False
        for v in sorted(adj):aug(v,set())
        assert len(m)==lp2(E)
        return {v:u for u,v in m.items()}
    def edge_extend(self,i,v,w):
        A,t=self.lines[i];assert not {v,w}&A and tuple(sorted((v,w))) in self.G
        B=A|{v,w};j=self.pad(i,A|{w});k=self.mono(i,B-self.N(v),t)
        return self.branch(B,v,j,k)
    def path_matching(self,i,path):
        for v,w in zip(path[::2],path[1::2]):i=self.edge_extend(i,v,w)
        if len(path)%2:i=self.pad(i,self.lines[i][0]|{path[-1]})
        return i
    def lp(self,E):
        # Maximum double-cover matching: directed arcs decompose into paths and cycles.
        nxt=self.matching(E); prev={u:v for v,u in nxt.items()};V=vertices(E);seen=set();i=self.ax
        for s in sorted(V-set(prev)):
            path=[s];seen.add(s)
            while path[-1] in nxt:
                w=nxt[path[-1]];assert w not in seen;path.append(w);seen.add(w)
            i=self.path_matching(i,path)
        while seen!=V:
            s=min(V-seen);cyc=[s];seen.add(s);v=nxt[s]
            while v!=s:
                assert v not in seen;cyc.append(v);seen.add(v);v=nxt[v]
            if len(cyc)%2==0:i=self.path_matching(i,cyc)
            else:
                A,t=self.lines[i];B=A|set(cyc);v=cyc[0]
                j=self.path_matching(i,cyc[1:]);k=self.path_matching(i,cyc[2:-1]);k=self.mono(k,B-self.N(v),self.lines[k][1]);i=self.branch(B,v,j,k)
        assert self.lines[i][0]==V and self.lines[i][1]<=len(V)-(lp2(E)+1)//2
        return i
    def compile(self,proof,root):
        done={}
        def visit(s):
            if s in done:return done[s]
            assert s[0]!='d'
            ch,op=proof[s];tag=op[0];W,r=self.goal(s);assert r>=0
            if r>=len(W):i=self.pad(self.ax,W)
            elif s[0]=='i':
                _,E,b=s
                if tag=='leaf':i=self.lp(E)
                elif tag=='weak':i=self.pad(visit(next(iter(ch))),W)
                elif tag=='compose':
                    i=self.ax
                    for w in op[1]:
                        if vertices(w[1]):i=self.add(i,visit(w))
                elif tag=='enter':i=visit(next(iter(ch)))
                elif tag=='exact':
                    v=op[1];N=vertices(incident(E,{v}))|{v};take=('i',delete(E,{v}),b-1);skip=('i',delete(E,N),b-len(N)+1)
                    j=self.pad(visit(take),W-{v});k=self.pad(visit(skip),W-N);k=self.mono(k,W-self.N(v),self.lines[k][1]);i=self.branch(W,v,j,k)
                else:raise AssertionError(tag)
            else:
                if tag=='close':i=self.pad(visit(next(iter(ch))),W)
                elif tag=='extend':
                    _,v,skip,take=op;j=visit(take)
                    if v not in W:i=self.mono(j,W,self.lines[j][1])
                    else:
                        j=self.mono(j,W-{v},self.lines[j][1]);k=visit(skip);k=self.mono(k,W-self.N(v),self.lines[k][1]);i=self.branch(W,v,j,k)
                else:raise AssertionError(tag)
            assert self.lines[i][0]==W and self.lines[i][1]<=min(r,len(W)),(s,op,self.lines[i],W,r)
            done[s]=i;return i
        i=visit(root);assert self.lines[i][0]==self.V and self.lines[i][1]<=len(self.V)-root[2]-1 # relaxed-root audit: stronger result allowed
        return done
    def replay(self):
        for l,((W,t),rule) in enumerate(zip(self.lines,self.rules)):
            tag=rule[0]
            if tag=='ax':assert W==frozenset() and t==0
            elif tag=='mono':
                _,i=rule;assert i<l and W<=self.lines[i][0] and t>=self.lines[i][1]
            elif tag=='branch':
                _,v,i,j=rule;assert max(i,j)<l and v in W
                N={v}|{w for e in self.G if v in e for w in e}
                assert self.lines[i][0]==W-{v} and self.lines[j][0]==W-N and t==max(self.lines[i][1],1+self.lines[j][1])
            elif tag=='add':
                _,i,j=rule;A,r=self.lines[i];B,s=self.lines[j];assert max(i,j)<l and not A&B and W==A|B and t==r+s
            else:raise AssertionError(tag)

# Same complete certificate controls as the wider-research checkpoint.
if __name__=='__main__':
    Gs=[complete_graph(4),complete_graph(4)|complete_graph(4,4),frozenset({(0,1),(0,2),(0,6),(1,3),(1,5),(2,4),(2,7),(3,4),(3,5),(4,6),(5,7),(6,7)}),frozenset().union(*(complete_graph(3,3*i) for i in range(3)))|{(2,3),(5,6)}]
    controls=[build(G,seed,'mixed' if seed%2 else 'segments') for G in Gs for seed in range(10)]
    pr,orders=convert_example(False);controls.append((pr,orders,('i',Gs[0],2)))
    # A true weakening/compose proof: triangle replacement of K4.
    tri=frozenset().union(*(complete_graph(3,3*i) for i in range(4)));ports={(i,j):3*i+k for i in range(4) for k,j in enumerate(x for x in range(4) if x!=i)}
    G=tri|frozenset(tuple(sorted((ports[i,j],ports[j,i]))) for i in range(4) for j in range(i+1,4));r=('i',G,7);w=('i',tri,7);L=tuple(('i',complete_graph(3,3*i),1) for i in range(4));pr={r:(frozenset({w}),('weak',)),w:(frozenset(L),('compose',L)),**{z:(frozenset(),('leaf',)) for z in L}};controls.append((pr,{},r))
    # Explicit merged segments: the two Stage 34 boundary-language witnesses.
    from route_languages import make_segment
    E=frozenset({(0,3),(1,2),(4,5),(6,7),(0,4),(1,6)});r=('i',E,tau(E)-1);order=tuple(range(8))
    for F in ({frozenset({0,1}),frozenset({2,3})},{frozenset({0,2}),frozenset({1,3})}):
        ns,rr,goal=make_segment(E,r[2],order,F);mapping={};pr={}
        for u,(j,D,g,ch) in ns.items():
            A=frozenset(order[:j]);mapping[u]=dead(r,A,next(e for e in D if set(e)<=A)) if isdead(D,A) else fact(r,A,D,r[2]-g)
        pr[r]=(frozenset({mapping[rr]}),('enter',))
        for u,(j,D,g,ch) in ns.items():
            s=mapping[u]
            if s[0]=='d':pr[s]=(frozenset(),('leaf',))
            elif ch is not None:
                a,z=map(mapping.get,ch);pr[s]=(frozenset({a,z}),('extend',order[j],a,z))
            else:
                w=residual(s);pr[s]=(frozenset({w}),('close',));pr[w]=(frozenset(),('leaf',))
        controls.append((pr,{r:order},r))
    stats=Counter()
    for pr,orders,r in controls:
        verify(pr,orders,r);q=Chv(r[1]);q.compile(pr,r);q.replay();stats['certificates']+=1;stats['source_nodes']+=len(pr);stats['lines']+=len(q.lines);stats.update('rule_'+op[0] for op in q.rules)
    print('Full certificates:',dict(stats))
    # LP replay on all labelled graphs on 5 vertices (degree <=3).
    lpcount=0;lines=0
    edges=list(combinations(range(5),2))
    for mask in range(1<<len(edges)):
        E=frozenset(e for j,e in enumerate(edges) if mask>>j&1)
        if any(sum(v in e for e in E)>3 for v in range(5)):continue
        q=Chv(E);i=q.lp(E);q.replay();assert not any(r[0]=='add' for r in q.rules);lpcount+=1;lines+=len(q.lines)
    print('LP controls:',lpcount,'lines:',lines)
    # Exact first moment calculation (small finite n controls).
    def df(m):return prod(range(m,0,-2))
    count=0
    for n in range(2,32,2):
        for m in range(n//2+1):
            num=factorial(3*(n-m))*df(3*(n-2*m)-1);den=factorial(3*(n-2*m))*df(3*n-1)
            p=Fraction(num,den);p2=prod(Fraction(3*(n-m)-j,3*n-2*j-1) for j in range(3*m));assert p==p2;count+=1
    assert 2**14<3**9
    print('Exact pairing formulas checked for',count,'(n,m) choices; endpoint sign verified by integer powers')
