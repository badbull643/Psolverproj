"""Exact least-dominator normalization of EXTENDED facts on fixed segment topology.
Tests include noncanonical safe overcoverage, branch merging, and early closure.
A closed nondead fact retains its old residual obligation; verified true here.
"""
from context_solver import *
from random import Random

# node: (layer,D,g, ordered skip/take child ids or None)
def safe(E,b,order,j,D,g):
    A=frozenset(order[:j]);V=vertices(E)
    return all(g+len(Q)>b for Q in subsets(V-A) if all(Q.intersection(e) for e in D))

def verify_segment(E,b,order,nodes,root):
    seen=set();todo=[root];assert nodes[root][0]==0 and nodes[root][2]<=0
    labels=set()
    while todo:
        u=todo.pop()
        if u in seen:continue
        seen.add(u);j,D,g,ch=nodes[u];A=frozenset(order[:j]);assert D<=E and safe(E,b,order,j,D,g)
        assert (j,D,g) not in labels;labels.add((j,D,g))
        if ch is None:
            if j==len(order) and not isdead(D,A):assert not D and g>b
            continue
        assert j<len(order) and not isdead(D,A);v=order[j]
        for k,w in enumerate(ch):
            j1,D1,g1,_=nodes[w];assert j1==j+1 and D1<=(delete(D,{v}) if k else D) and g1<=g+k;todo.append(w)
    assert seen==set(nodes)

def normalize(E,b,order,nodes,root):
    """Layerwise least incoming dominator; preserve closed fact labels.
    Coalesce equal labels in a layer and discard unreachable outgoing branches.
    """
    out={};incoming={root:[(E,0)]};parents={};newroot=None
    for j in range(len(order)+1):
        reps={};next_in={};next_parents={};mapping={}
        for u,inc in incoming.items():
            oldj,D,g,ch=nodes[u];assert j==oldj
            if ch is not None:
                D=frozenset.intersection(*(a for a,_ in inc));g=min(z for _,z in inc)
                if isdead(D,frozenset(order[:j])):ch=None
            label=(j,D,g)
            if label in reps:mapping[u]=reps[label];continue
            mapping[u]=u;reps[label]=u;out[u]=(j,D,g,ch)
        if j==0:newroot=mapping[root]
        for u,arcs in parents.items():
            for a,k in arcs:
                jj,D,g,ch=out[a];ch=list(ch);ch[k]=mapping[u];out[a]=(jj,D,g,tuple(ch))
        for u in reps.values():
            jj,D,g,ch=out[u]
            if ch is None:continue
            v=order[j]
            for k,w in enumerate(ch):
                next_in.setdefault(w,[]).append((delete(D,{v}) if k else D,g+k));next_parents.setdefault(w,[]).append((u,k))
        incoming=next_in;parents=next_parents
        if not incoming:break
    return out,newroot

def check_language(E,order,nodes,root):
    """Explicit syntactic decision-prefix sets, not just independent-set paths."""
    P={root:{frozenset()}};count=0
    for u in sorted(nodes,key=lambda u:nodes[u][0]):
        j,D,g,ch=nodes[u];ps=P[u]
        if ch is None:continue
        U=frozenset().union(*ps);assert D==delete(E,U) and g==min(map(len,ps));count+=1
        for k,w in enumerate(ch):
            P.setdefault(w,set()).update(p|({order[j]} if k else set()) for p in ps)
    return count

def check_independent_routes(E,order,nodes,root):
    count=0
    for I in subsets(vertices(E)):
        if any(set(e)<=I for e in E):continue
        u=root
        while True:
            j,D,g,ch=nodes[u];A=frozenset(order[:j]);P=A-I
            assert D<=delete(E,P) and g<=len(P) and not isdead(D,A)
            count+=1
            if ch is None:break
            u=ch[int(order[j] not in I)]
    return count

def generate(E,b,order,rng,depth):
    # Generate actual safe facts, allowing arbitrary overcoverage and cost slack.
    nodes={};nextid=0
    def add(j,D,g):
        nonlocal nextid
        for u,(jj,D1,g1,ch) in nodes.items():
            if (j,D,g)==(jj,D1,g1):return u
        u=nextid;nextid+=1;nodes[u]=(j,D,g,None);return u
    def perturb(j,D,g):
        for e in sorted(D):
            if rng.random()<.32 and safe(E,b,order,j,D-{e},g):D=D-{e}
        if rng.random()<.4 and safe(E,b,order,j,D,g-1):g-=1
        return D,g
    D,g=perturb(0,E,0);root=add(0,D,g);layer={root};merges=0
    for j in range(depth):
        arcs=[]
        for u in sorted(layer):
            _,D,g,_=nodes[u]
            if isdead(D,frozenset(order[:j])):continue
            v=order[j]
            for k in (0,1):arcs.append((u,k,delete(D,{v}) if k else D,g+k))
        rng.shuffle(arcs);groups=[]
        for a in arcs:
            placed=False
            for grp in groups:
                if rng.random()>.45:continue
                D=frozenset.intersection(*(q[2] for q in grp+[a]));g=min(q[3] for q in grp+[a])
                if safe(E,b,order,j+1,D,g):grp.append(a);merges+=1;placed=True;break
            if not placed:groups.append([a])
        children={};layer=set()
        for grp in groups:
            D=frozenset.intersection(*(q[2] for q in grp));g=min(q[3] for q in grp);D,g=perturb(j+1,D,g)
            w=add(j+1,D,g);layer.add(w)
            for u,k,_,_ in grp:children.setdefault(u,[None,None])[k]=w
        for u,ch in children.items():
            jj,D,g,_=nodes[u];nodes[u]=(jj,D,g,tuple(ch))
    return nodes,root,merges

if __name__=='__main__':
    rng=Random(3402); totals=[0]*7
    graphs=[complete_graph(4),frozenset((a,b) for a in range(3) for b in range(3,6)),frozenset({(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)})]
    for i in range(150):
        E=graphs[i%3];order=list(sorted(vertices(E)));rng.shuffle(order);b=rng.randrange(max(0,tau(E)-2),tau(E))
        nodes,root,merges=generate(E,b,order,rng,min(4,len(order)));verify_segment(E,b,order,nodes,root)
        new,r=normalize(E,b,order,nodes,root);verify_segment(E,b,order,new,r);assert len(new)<=len(nodes)
        # Any surviving originally closed node keeps its exact label and residual obligation.
        for u,(j,D,g,ch) in new.items():
            if nodes[u][3] is None:assert (j,D,g)==nodes[u][:3]
            elif ch is None:assert isdead(D,frozenset(order[:j]))
        vals=[len(nodes),len(new),merges,sum(nodes[u][:3]!=new[u][:3] for u in new),check_language(E,order,new,r),check_independent_routes(E,order,new,r),sum(nodes[u][3] is not None and new[u][3] is None for u in new)]
        totals=[a+b for a,b in zip(totals,vals)]
    print('150 generated segment DAGs verified')
    print(dict(zip(['original nodes','normalized nodes','merged arc insertions','changed retained labels','extended language identities','independent-set route visits','new dead closures'],totals)))
