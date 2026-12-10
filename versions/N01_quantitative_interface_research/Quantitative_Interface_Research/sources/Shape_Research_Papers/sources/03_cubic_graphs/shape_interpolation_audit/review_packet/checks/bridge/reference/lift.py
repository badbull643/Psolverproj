"""Fixed-rule, same-node lift checker; searches prefix sets, not permutations.
No claim of lifting after reselecting rules or duplicating nodes."""
from shared_solver import *

def verify_instances(proof,root):
    # Independent source-rule check, including budget sum with multiplicity.
    seen=set();visiting=set()
    def visit(s):
        if s in seen:return
        assert s not in visiting and s in proof
        visiting.add(s);ch,op=proof[s]
        assert all(a in proof for a in ch)
        if s[0]=='i':
            _,E,b=s;assert tau(E)>b
            if op[0]=='leaf':assert not ch and lp2(E)>2*b
            elif op[0]=='exact':
                v=op[1];assert v in vertices(E)
                N=vertices(incident(E,{v}))-{v}
                assert ch=={('i',delete(E,{v}),b-1),('i',delete(E,N|{v}),b-len(N))}
            elif op[0]=='weak':
                assert len(ch)==1
                a=next(iter(ch));assert a[0]=='i' and a[1]<=E and a[2]==b
            elif op[0]=='compose':
                L=op[1];assert len(L)>=2 and ch==set(L)
                assert all(a[0]=='i' for a in L)
                assert sum(a[2]+1 for a in L)==b+1
                assert frozenset().union(*(a[1] for a in L))==E
                assert sum(len(vertices(a[1])) for a in L)==len(vertices(E))
            elif op[0]=='enter':
                assert len(ch)==1
                a=next(iter(ch));assert a[0]=='f' and a[1]<=E and not a[2] and a[3]>=b and a[4]==len(vertices(E)-vertices(a[1]))
            else:raise AssertionError(op)
        elif s==DEAD:assert not ch and op[0]=='leaf'
        else:
            _,D,J,c,h=s;T,K,_,W,b,_,Phi=info(s)
            assert J<=vertices(D) and not any(set(e)<=J for e in D) and h>=0 and c<=len(Phi)+tau(K if not Phi else delete(D,J|Phi))-1
            if op[0]=='leaf':assert not ch and not T and h==0 and c<0
            elif op[0]=='close':assert ch=={('i',delete(D,J|Phi),b)} and len(T)+h>0
            elif op[0]=='extend':
                _,v,a,z=op;assert ch=={a,z}
                assert a in branch_targets(s,v,False) and z in branch_targets(s,v,True)
            else:raise AssertionError(op)
        for a in ch:visit(a)
        visiting.remove(s);seen.add(s)
    visit(root);assert seen==set(proof)

def lift(proof,root):
    verify_instances(proof,root)
    owners={}; orders={};n=len(vertices(root[1]))
    for entry,(ch,op) in proof.items():
        if op[0]!='enter':continue
        V=vertices(entry[1]);b=entry[2];layers={0:{next(iter(ch))}};dead_in={}
        for j in range(len(V)+1):
            for s in layers.get(j,set()):
                key=(entry,j)
                if s in owners and owners[s]!=key:return None,'context/layer collision'
                owners[s]=key
                if s==DEAD:continue
                if proof[s][1][0]=='extend':
                    _,v,a,z=proof[s][1]
                    if j>=len(V):return None,'extension at terminal layer'
                    layers.setdefault(j+1,set()).update((a,z))
                    for bit,w in enumerate((a,z)):
                        if w==DEAD:dead_in.setdefault(j+1,[]).append((s,v,bit))
        @lru_cache(None)
        def search(A):
            j=len(A);active=layers.get(j,set())
            for s in active:
                if s==DEAD:continue
                _,D,J,c,h=s
                if J!=A&vertices(D) or h!=len(V-A-vertices(D)) or not D<=entry[1]:return None
                g=b-c
                if not b+1-len(V-A)<=g<=j:return None
                if proof[s][1][0]=='leaf' and j!=len(V):return None
            if DEAD in active:
                incoming=dead_in[j];common=None
                for s,v,bit in incoming:
                    D0=delete(s[1],{v}) if bit and v is not None else s[1]
                    common=D0 if common is None else common&D0
                if not any(set(e)<=A for e in common):return None
            if j==len(V):return ()
            for v in sorted(V-A):
                ok=True
                for s in active:
                    if proof[s][1][0]!='extend':continue
                    choice=proof[s][1][1]
                    if (choice is not None and choice!=v) or (choice is None and v in vertices(s[1])):ok=False;break
                if ok:
                    rest=search(A|{v})
                    if rest is not None:return (v,)+rest
            return None
        order=search(frozenset())
        if order is None:return None,'fixed-order incompatibility'
        orders[entry]=order
    if any(s[0]!='i' and s not in owners for s in proof):return None,'orphan fact'
    return orders,'liftable'

def canonical(s,v,bit):
    _,D,J,c,h=s;T=vertices(D)-J
    D1=delete(D,{v}) if bit else D;A=J|{v}
    if any(set(e)<=A for e in D1):return DEAD
    J1=A&vertices(D1);T1=vertices(D1)-J1
    return ('f',D1,J1,c-bit,h+len(T)-len(T1)-1)

def segment_example(conflict):
    G=complete_graph(4);root=('i',G,2);entry=('f',G,frozenset(),2,0);proof={root:(frozenset({entry}),('enter',))}
    def extend(s,v):
        a,z=canonical(s,v,0),canonical(s,v,1)
        proof[s]=(frozenset({a,z}),('extend',v,a,z));return a,z
    a,z=extend(entry,0)
    for s,v in [(a,1),(z,2 if conflict else 1)]:
        for w in extend(s,v):
            if w==DEAD:proof[w]=(frozenset(),('leaf',));continue
            _,D,J,c,h=w;T,K,_,W,b,_,Phi=info(w)
            ch=('i',delete(D,J|Phi),b)
            assert lp2(ch[1])>2*ch[2]
            proof[w]=(frozenset({ch}),('close',));proof[ch]=(frozenset(),('leaf',))
    return proof,root

if __name__=='__main__':
    for conflict in (False,True):
        pr,root=segment_example(conflict);orders,status=lift(pr,root)
        assert bool(orders)==(not conflict)
        print('segment conflict',conflict,'nodes',len(pr),'lift',status,'orders',orders)
    tri=frozenset().union(*(complete_graph(3,i*3) for i in range(3)))
    for name,G,k in [('K4',complete_graph(4),3),('3triangles',tri,4),('2K4',complete_graph(4)|complete_graph(4,4),6),('triangle_chain',tri|{(2,3),(5,6)},5)]:
        m=Model(G);status,pr,_,_=m.solve(k);assert status=='yes'
        orders,why=lift(pr,m.root);assert orders is not None
        print(name,'optimal witness nodes',len(pr),'lift',why)
