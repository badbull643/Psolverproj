"""Finite verification for compact private-verifier graph and direct CP endpoint.
No asymptotic proof search. All arithmetic CP inferences replayed using sparse counters.
"""
from itertools import combinations, product
from collections import Counter
from math import ceil,log2
import networkx as nx
C=Counter()
class CNF:
    def __init__(self): self.n=0;self.cl=[];self.program=[]
    def var(self): self.n+=1;return self.n
    def unit(self,x): self.cl.append((x,))
    def gate(self,a,b,table):
        z=self.var();self.program.append((z,a,b,table))
        for i,j,k in product(range(2),repeat=3):
            if k!=((table>>(2*i+j))&1):
                c=tuple(dict.fromkeys((a if not i else -a,b if not j else -b,z if not k else -z)))
                if not any(-x in c for x in c):self.cl.append(c)
        return z
    def AND(self,a,b):return self.gate(a,b,8)
    def XOR(self,a,b):return self.gate(a,b,6)
    def evaluate(self,initial):
        d=dict(initial)
        for z,a,b,t in self.program:d[z]=(t>>(2*d[a]+d[b]))&1
        assert len(d)==self.n
        return d
    def sat(self,d):return all(any(d[abs(x)]==(x>0) for x in cl) for cl in self.cl)

def verifiers(M,k):
    edges=list(combinations(range(M),2));L=CNF();R=CNF();s=[L.var() for i in range(M)];zero=L.var();L.unit(-zero)
    # exact binary count with ripple carry, no overflow (width >= log2(M+1)).
    b=M.bit_length();digits=[zero]*b
    for x in s:
        carry=x;nd=[]
        for y in digits:
            nd.append(L.XOR(y,carry));carry=L.AND(y,carry)
        digits=nd
    for j,x in enumerate(digits):L.unit(x if k>>j&1 else -x)
    lp={e:L.AND(s[e[0]],s[e[1]]) for e in edges}
    c=k-1;w=max(1,(c-1).bit_length());colors=[[R.var() for j in range(w)] for i in range(M)]
    one=R.var();R.unit(one)
    for v in colors:
        ok=one
        for j,x in enumerate(v):ok=R.gate(x,ok,11 if (c-1)>>j&1 else 2)
        R.unit(ok)
    # gate XOR -> equality using literal negation via a binary truth table (XNOR).
    rp={}
    for i,j in edges:
        bits=[R.gate(a,b,9) for a,b in zip(colors[i],colors[j])];eq=bits[0]
        for x in bits[1:]:eq=R.AND(eq,x)
        rp[i,j]=eq
    return L,R,s,zero,colors,one,lp,rp

def graph(L,R,lp,rp):
    G=nx.Graph();groups=[];side={};labels={}
    def group(vs,S):
        groups.append(vs);G.add_nodes_from(vs);G.add_edges_from(combinations(vs,2));side.update({v:S for v in vs})
    for S,F in enumerate((L,R)):
        for x in range(1,F.n+1):group([(S,'v',x,0),(S,'v',x,1)],S)
        for j,cl in enumerate(F.cl):
            vs=[(S,'c',j,i) for i in range(len(cl))];group(vs,S)
            for v,x in zip(vs,cl):G.add_edge(v,(S,'v',abs(x),int(x<0)))
    for e,x in lp.items():
        u=(0,'v',x,1);v=(1,'v',rp[e],1);G.add_edge(u,v);labels[frozenset((u,v))]=e
    return G,groups,side,labels

def witness(F,S,d):
    assert F.sat(d);out={(S,'v',x,d[x]) for x in d}
    for j,cl in enumerate(F.cl):out.add((S,'c',j,next(i for i,x in enumerate(cl) if d[abs(x)]==(x>0))))
    return out

def independent(G,I):return all(not(u in I and v in I) for u,v in G.edges)

def cubic(G,side,labels):
    H=nx.Graph();paths={};ports={};sides={};lab={};fill=[]
    def nodes(d,S):
        p=list(range(len(H),len(H)+d));H.add_nodes_from(p);sides.update({x:S for x in p});return p
    for v in G:
        p=nodes(2*max(1,G.degree(v))-1,side[v]);paths[v]=p;H.add_edges_from(zip(p,p[1:]))
        for j,u in enumerate(G[v]):ports[v,u]=p[2*j]
    for u,v in G.edges:
        a,b=ports[u,v],ports[v,u];H.add_edge(a,b)
        if frozenset((u,v)) in labels:lab[frozenset((a,b))]=labels[frozenset((u,v))]
    for v in list(H):
        for _ in range(3-H.degree(v)):
            p=nodes(5,sides[v]);H.add_edges_from((p[a],p[b]) for a,b in combinations(range(4),2) if (a,b)!=(0,1));H.add_edges_from(((p[0],p[4]),(p[1],p[4]),(p[4],v)));fill.append(p)
    assert all(d==3 for _,d in H.degree());return H,paths,ports,sides,lab,fill

def lift(I,S,paths,sides,fill):
    return set(x for v,p in paths.items() if sides[p[0]]==S for x in (p[::2] if v in I else p[1::2]))|{x for p in fill if sides[p[0]]==S for x in p[:2]}

# CP in <= form. Counter addition with signed coefficients (not Counter.__add__).
class CP:
    def __init__(self,H):
        self.H=H;self.lines=[];self.up={v:self.emit({v:1},1) for v in H};self.edge={frozenset((v,w)):self.emit({v:1,w:1},1) for v,w in H.edges};v=next(iter(H));self.zero=self.div(self.add(self.up[v],self.emit({v:-1},0)),2)
    def emit(self,a,b):self.lines.append(({v:x for v,x in a.items() if x},b));return len(self.lines)-1
    def add(self,i,j):
        a,b=self.lines[i];c,d=self.lines[j];out=a.copy()
        for v,x in c.items():out[v]=out.get(v,0)+x
        C['CP_additions']+=1;return self.emit(out,b+d)
    def div(self,i,k):
        a,b=self.lines[i];assert all(x%k==0 for x in a.values());C['CP_divisions']+=1;return self.emit({v:x//k for v,x in a.items()},b//k)
    def sum(self,ids):
        # use a balanced addition tree to avoid quadratic Python memory for long partial sums
        ids=list(ids)
        if not ids:return self.zero
        while len(ids)>1:ids=[self.add(ids[i],ids[i+1]) if i+1<len(ids) else ids[i] for i in range(0,len(ids),2)]
        return ids[0]
    def triangle(self,p):return self.div(self.sum(self.edge[frozenset(e)] for e in combinations(p,2)),2)
    def path(self,p):
        ids=[self.edge[frozenset((p[i],p[i+1]))] for i in range(0,len(p)-1,2)]
        if len(p)%2:ids.append(self.up[p[-1]])
        return self.sum(ids)
    def expect(self,i,vs,b):assert self.lines[i]==({v:1 for v in vs},b);C['CP_exact_conclusions']+=1

def endpoint(H,paths,ports,fill,groups):
    P=CP(H);proof=[];T=0
    for group in groups:
        base=sum((len(paths[v])-1)//2 for v in group);W=[x for v in group for x in paths[v]]
        if len(group)==1:q=P.path(paths[group[0]])
        else:
            pair=[]
            for v,w in combinations(group,2):
                parts=[]
                for a,b in ((v,w),(w,v)):
                    p=paths[a];o=ports[a,b];i=p.index(o);assert i%2==0
                    parts.extend((P.path(p[:i]),P.path(p[i+1:])))
                parts.append(P.edge[frozenset((ports[v,w],ports[w,v]))]);q=P.sum(parts)
                P.expect(q,paths[v]+paths[w],(len(paths[v])+len(paths[w]))//2);pair.append(q)
            if len(group)==2:q=pair[0]
            elif len(group)==3:q=P.div(P.sum(pair),2)
            else:
                raise AssertionError('width-three encoding violated')
        P.expect(q,W,base+1);proof.append(q);T+=base+1
    for p in fill:
        a,b,c,d,e=p
        q=P.div(P.sum([P.triangle((a,c,d)),P.triangle((b,c,d)),P.edge[frozenset((a,e))],P.edge[frozenset((b,e))]]),2)
        P.expect(q,p,2);proof.append(q);T+=2
    root=P.sum(proof);P.expect(root,list(H),T)
    lower=P.emit({v:-1 for v in H},-T-1) # natural IP threshold T
    assert P.lines[P.add(root,lower)]==({},-1);C['CP_endpoint_refutations']+=1
    C['CP_lines']+=len(P.lines);return T

for M,k in [(2,2),(3,2),(3,3),(4,3),(4,4),(5,3),(5,4),(6,5)]:
    L,R,s,zero,colors,one,lp,rp=verifiers(M,k);G,groups,side,labels=graph(L,R,lp,rp)
    H,paths,ports,sides,lab,fill=cubic(G,side,labels);base=sum(len(p)//2 for p in paths.values())+2*len(fill);T=len(groups)+base
    assert endpoint(H,paths,ports,fill,groups)==T
    AA=[];BB=[]
    for bits in product((0,1),repeat=M):
        d=L.evaluate({zero:0,**dict(zip(s,bits))});assert L.sat(d)==(sum(bits)==k);C['left_verifier_inputs']+=1
        if not L.sat(d):continue
        I=witness(L,0,d);E={e for e in lp if d[lp[e]]};assert E=={e for e in lp if bits[e[0]] and bits[e[1]]};assert independent(G,I);assert all(((0,'v',x,1) in I)==(e in E) for e,x in lp.items());C['left_label_checks']+=len(lp);AA.append((I,E))
    for cs in product(range(1<<len(colors[0])),repeat=M):
        d=R.evaluate({one:1,**{x:(cs[i]>>j)&1 for i,v in enumerate(colors) for j,x in enumerate(v)}});assert R.sat(d)==all(c<k-1 for c in cs);C['right_all_code_inputs']+=1
        if not R.sat(d):continue
        I=witness(R,1,d);E={e for e in rp if d[rp[e]]};assert E=={e for e in rp if cs[e[0]]==cs[e[1]]};assert independent(G,I);assert all(((1,'v',x,1) in I)==(e in E) for e,x in rp.items());C['right_label_checks']+=len(rp);BB.append((I,E));C['right_verifier_inputs']+=1
    # full Cartesian pair comparison on proxy sets (actual labelled edge list).
    one=None
    for I,E in AA:
        assert independent(G,I)
        for J,F in BB:
            hits=E&F;assert hits;C['private_witness_pairs']+=1
            if len(hits)==1:one=(I,J,next(iter(hits)))
    assert one is not None
    I,J,e=one;V=I|J;V.remove((0,'v',lp[e],1));assert independent(G,V) and len(V)==len(groups)-1
    U=lift(I,0,paths,sides,fill);W=lift(J,1,paths,sides,fill);assert independent(H,U) and independent(H,W)
    assert len(U|W)==T
    for edge,label in lab.items():
        a,b=sorted(edge,key=sides.get);assert (a in U)==(label in next(E for V,E in AA if V==I));assert (b in W)==(label in next(E for V,E in BB if V==J));C['lifted_label_checks']+=2
    conflict=[(a,b) for a,b in H.edges if (a in U and b in W) or (b in U and a in W)];assert len(conflict)==1
    # Lift a dense independent set missing one vertex instead of just deleting one lifted port.
    V=lift(I-{(0,'v',lp[e],1)},0,paths,sides,fill)|W;assert independent(H,V) and len(V)==T-1
    C['explicit_maximum_witnesses']+=1;C['graphs']+=1;C['cubic_vertices']+=len(H)
    print(f'M={M} k={k} dense={len(G)} cubic={len(H)} T={T}',flush=True)
print('\n'.join(f'{k}={v}' for k,v in sorted(C.items())))
print('ALL ASSERTIONS PASSED')
