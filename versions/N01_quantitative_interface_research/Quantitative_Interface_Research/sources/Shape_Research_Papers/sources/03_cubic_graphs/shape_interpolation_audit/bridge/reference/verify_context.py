"""Independent direct source-rule witness checker and finite target regressions."""
from context_solver import *
from random import Random

def verify(proof,orders,root):
    n=len(vertices(root[1])); visiting=set();seen=set();owners=set()
    def visit(s):
        if s in seen:return
        assert s not in visiting and s in proof
        visiting.add(s);ch,op=proof[s];tag=op[0]
        if s[0]=='i':
            _,E,b=s;assert E<=root[1] and -n<=b<tau(E)
            if tag=='leaf':assert not ch and lp2(E)>2*b
            elif tag=='exact':
                v=op[1];assert v in vertices(E);N=vertices(incident(E,{v}))-{v}
                assert ch=={('i',delete(E,{v}),b-1),('i',delete(E,N|{v}),b-len(N))}
            elif tag=='weak':
                assert len(ch)==1
                w=next(iter(ch));assert w[0]=='i' and w[1]<=E and w[2]==b
            elif tag=='compose':
                L=op[1];assert len(L)>=2 and ch==set(L)
                assert all(w[0]=='i' for w in L) and sum(w[2]+1 for w in L)==b+1
                assert frozenset().union(*(w[1] for w in L))==E
                assert sum(len(vertices(w[1])) for w in L)==len(vertices(E))
            elif tag=='enter':
                assert len(ch)==1;w=next(iter(ch));assert w[0]=='f' and w[1]==s and not w[2] and w[3]<=E and w[4]>=b
                owners.add(s)
            else:raise AssertionError(tag)
        elif s[0]=='d':
            _,owner,A,e=s;assert owner in owners and e in owner[1] and set(e)<=A
            assert A==frozenset(orders[owner][:len(A)]) and not ch and tag=='leaf'
        else:
            _,owner,A,D,c=s;V=vertices(owner[1]);j=len(A);g=owner[2]-c
            prefix=orders.get(owner,())
            assert owner in owners and A<=V and D<=owner[1] and not isdead(D,A)
            assert len(prefix)>=j and frozenset(prefix[:j])==A
            assert len(set(prefix))==len(prefix) and set(prefix)<=V
            assert owner[2]+1-len(V-A)<=g<=j
            # Independent completion enumeration: do not use the residual identity for safety.
            assert all(len(Q)>c for Q in subsets(V-A) if all(Q.intersection(e) for e in D))
            if tag=='leaf':assert j==len(V) and not D and c<0 and not ch
            elif tag=='close':assert j<len(V) and ch=={residual(s)}
            elif tag=='extend':
                _,v,a,z=op;assert j<len(V) and len(prefix)>j and prefix[j]==v and ch=={a,z}
                for k,w in enumerate((a,z)):
                    assert w[1]==owner and w[2]==A|{v}
                    D1=frozenset({w[3]}) if w[0]=='d' else w[3]
                    g1=-n if w[0]=='d' else owner[2]-w[4]
                    assert D1<=(delete(D,{v}) if k else D) and g1<=g+k
            else:raise AssertionError(tag)
        for w in ch:visit(w)
        visiting.remove(s);seen.add(s)
    visit(root);assert seen==set(proof)

def direct_targets(s,v,k):
    _,owner,A,D,c=s;B=A|{v};V=vertices(owner[1]);b=owner[2];D0=delete(D,{v}) if k else D
    out={dead(owner,B,e) for e in D0 if set(e)<=B}
    for D1 in subsets(D0):
        if isdead(D1,B):continue
        m=min(len(Q) for Q in subsets(V-B) if all(Q.intersection(e) for e in D1))
        for c1 in range(max(c-k,b-len(B)),m):out.add(fact(owner,B,D1,c1))
    return out

def convert_example(conflict):
    from lift import segment_example
    proof,root=segment_example(conflict);V=vertices(root[1]);out={};order={};mapping={}
    # Traverse layer by layer, enforcing one common next vertex BEFORE mapping children.
    f0=next(iter(proof[root][0]));layers={f0};A=frozenset();seq=[]
    while layers:
        choices={proof[s][1][1] for s in layers if proof[s][1][0]=='extend'}
        if len(choices)>1:return None
        for s in layers:
            if s==DEAD:continue
            mapping[s]=fact(root,A,s[1],s[3]);assert live(mapping[s])==s
        if not choices:break
        v=choices.pop();seq.append(v);nxt=set()
        for s in layers:
            if proof[s][1][0]!='extend':continue
            for k,w in enumerate(proof[s][1][2:]):
                if w==DEAD:
                    D0=delete(s[1],{v}) if k else s[1]
                    e=next(e for e in D0 if set(e)<=A|{v})
                    mapping[DEAD]=dead(root,A|{v},e)
                else:nxt.add(w)
        A=A|{v};layers=nxt
    for s in proof:
        ch,op=proof[s];w=mapping.get(s,s)
        if op[0]=='extend':op=('extend',op[1],mapping[op[2]],mapping[op[3]])
        out[w]=(frozenset(mapping.get(x,x) for x in ch),op)
    return out,{root:tuple(seq)}

if __name__=='__main__':
    rng=Random(3401);count=total=0
    for _ in range(180):
        G=complete_graph(4);owner=('i',G,2);V=vertices(G)
        A=frozenset(rng.sample(sorted(V),rng.randrange(4)))
        D=frozenset(e for e in G if rng.randrange(2))
        if isdead(D,A):continue
        m=min(len(Q) for Q in subsets(V-A) if all(Q.intersection(e) for e in D))
        if owner[2]-len(A)>=m:continue
        s=fact(owner,A,D,rng.randrange(owner[2]-len(A),m))
        for v in V-A:
            for k in (0,1):
                actual=ctx_targets(s,v,k);expected=direct_targets(s,v,k);assert actual==expected
                for w in actual:assert ctx_test(s,v,k,w)
                count+=1;total+=len(actual)
    print('direct source target comparisons',count,'legal targets',total)
    good=convert_example(False);assert good is not None;verify(*good,('i',complete_graph(4),2));assert convert_example(True) is None
    print('fixed-order positive control verified; conflict rejected during layer expansion')
    tri=frozenset().union(*(complete_graph(3,i*3) for i in range(3)))
    for name,G,k in [('K4',complete_graph(4),3),('3tri',tri,4),('2K4',complete_graph(4)|complete_graph(4,4),6),('chain',tri|{(2,3),(5,6)},5)]:
        m=ExactModel(G)
        for j in range(1,k+1):
            status,r,calls,dt=m.solve(j,10);print(name,j,status,calls,round(dt,3),flush=True)
            assert status==('yes' if j==k else 'no')
            if r:verify(*r,m.root)
    ports={(i,j):3*i+k for i in range(4) for k,j in enumerate(x for x in range(4) if x!=i)}
    G=frozenset().union(*(complete_graph(3,3*i) for i in range(4)))|frozenset(tuple(sorted((ports[i,j],ports[j,i]))) for i in range(4) for j in range(i+1,4))
    m=Model(G,False);assert tau(G)==8 and lp2(G)==12
    for k in range(1,7):
        status,pr,calls,dt=m.solve(k,20);print('triangle replacement instance-only',k,status,calls,round(dt,3),flush=True)
        assert status==('yes' if k==6 else 'no')
        if pr:verify(pr,{},m.root)
    print('short-segment exclusion theorem implies full minimum 6; no unrestricted large search claimed')
