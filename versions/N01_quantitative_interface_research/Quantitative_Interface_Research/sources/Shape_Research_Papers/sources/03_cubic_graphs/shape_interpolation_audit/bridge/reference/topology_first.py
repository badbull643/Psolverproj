"""Exact fixed-order, LP-closed segment optimization, FACT-NODE objective.
Full certificate cost includes distinct LP instance leaves; not optimized here.
All facts can be normalized for this restricted objective. No arbitrary closures.
"""
from canonical_segments import *
from functools import lru_cache
from itertools import combinations

def fractional_close(D,A,g,b):
    if isdead(D,A):return True
    Phi=vertices(incident(D,A))-A
    return 2*(g+len(Phi))+lp2(delete(D,A|Phi))>2*b

def group_label(group):
    return frozenset.intersection(*(D for D,g in group)),min(g for D,g in group)

def group_partitions(items):
    if not items:
        yield ();return
    x,*rest=items
    for part in group_partitions(rest):
        yield ((x,),)+part
        for i in range(len(part)):
            yield part[:i]+((x,)+part[i],)+part[i+1:]

def solve(E,b,order,limit):
    # bounded decision, memoized by full incoming obligation set and remaining facts.
    calls=0; order=tuple(order)
    @lru_cache(None)
    def rec(j,inc,room):
        nonlocal calls;calls+=1
        if not inc:return ()
        if room<=0:return None
        A=frozenset(order[:j]);items=sorted(inc,key=repr)
        for part in group_partitions(items):
            if len(part)>room:continue
            groups=[];new=set();ok=True
            for grp in part:
                D,g=group_label(grp)
                if not safe(E,b,order,j,D,g):ok=False;break
                close=fractional_close(D,A,g,b)
                if j==len(order):assert close
                if not close:
                    v=order[j];new.update(((D,g),(delete(D,{v}),g+1)))
                groups.append((tuple(grp),D,g,close))
            if not ok:continue
            ans=rec(j+1,frozenset(new),room-len(part))
            if ans is not None:return (tuple(groups),)+ans
        return None
    ans=rec(0,frozenset({(E,0)}),limit)
    return ans,calls

def verify_topology(E,b,order,layers):
    inc={(E,0)};n=0; leaves=set(); nodes={};lookup={}
    for j,groups in enumerate(layers):
        A=frozenset(order[:j]);next_inc=set();seen=set()
        for grp,D,g,close in groups:
            assert not seen.intersection(grp);seen.update(grp)
            assert (D,g)==group_label(grp)
            assert safe(E,b,order,j,D,g)
            u=len(nodes);nodes[u]=(j,D,g,None)
            for q in grp:lookup[j,q]=u
            n+=1
            if close:
                if not isdead(D,A):
                    Phi=vertices(incident(D,A))-A;R=delete(D,A|Phi);c=b-g-len(Phi)
                    assert lp2(R)>2*c
                    if j<len(order):leaves.add((R,c))
            else:
                assert j<len(order);v=order[j];next_inc.update(((D,g),(delete(D,{v}),g+1)))
        assert seen==inc;inc=next_inc
    assert not inc
    for j,groups in enumerate(layers):
        for grp,D,g,close in groups:
            u=lookup[j,grp[0]]
            if not close:
                v=order[j];nodes[u]=(j,D,g,(lookup[j+1,(D,g)],lookup[j+1,(delete(D,{v}),g+1)]))
    # In an optimum duplicate labels cannot be needed. verify_segment independently checks.
    verify_segment(E,b,order,nodes,lookup[0,(E,0)])
    # Build and independently check a full certificate, including distinct LP children.
    if lp2(E)>2*b:
        # Local segment test only: immediate closure would reuse the owner and form a cycle.
        # Such an instance is certified directly by one LP leaf.
        return n,len(leaves),nodes,lookup[0,(E,0)]
    from verify_context import verify
    owner=('i',E,b);mapping={};proof={}
    for u,(j,D,g,ch) in nodes.items():
        A=frozenset(order[:j])
        mapping[u]=dead(owner,A,min(e for e in D if set(e)<=A)) if isdead(D,A) else fact(owner,A,D,b-g)
    r=lookup[0,(E,0)];proof[owner]=(frozenset({mapping[r]}),('enter',))
    for u,(j,D,g,ch) in nodes.items():
        z=mapping[u]
        if z[0]=='d' or j==len(order):proof[z]=(frozenset(),('leaf',))
        elif ch is None:
            w=residual(z);proof[z]=(frozenset({w}),('close',));proof[w]=(frozenset(),('leaf',))
        else:
            a,t=map(mapping.get,ch);proof[z]=(frozenset({a,t}),('extend',order[j],a,t))
    verify(proof,{owner:tuple(order)},owner)
    assert len(proof)==1+n+len(leaves)
    return n,len(leaves),nodes,r

def direct_solve(E,b,order,limit):
    """Independent small control: enumerate arbitrary safe dominating labels.
    Use direct completion enumeration for integer safety, LP closure test as above.
    Budget range -n <= g <= j; only sufficient for normalized optimum (see note).
    """
    @lru_cache(None)
    def rec(j,inc,room):
        if not inc:return True
        if room<=0:return False
        A=frozenset(order[:j]);items=sorted(inc,key=repr)
        # choose arbitrary label for each group rather than canonical label.
        for part in group_partitions(items):
            if len(part)>room:continue
            choices=[]
            for grp in part:
                D0,g0=group_label(grp);opts=set()
                for D in subsets(D0):
                    for g in range(-len(order),g0+1):
                        if not safe(E,b,order,j,D,g):continue
                        if fractional_close(D,A,g,b):opts.add(frozenset())
                        elif j<len(order):
                            v=order[j];opts.add(frozenset({(D,g),(delete(D,{v}),g+1)}))
                if not opts:break
                # Closing now is at least as good for the fact-count objective.
                if frozenset() in opts:opts={frozenset()}
                choices.append(opts)
            else:
                for z in product(*choices):
                    if rec(j+1,frozenset().union(*z),room-len(part)):return True
        return False
    return rec(0,frozenset({(E,0)}),limit)

if __name__=='__main__':
    graphs=[('K4',complete_graph(4)),('triangle',complete_graph(3)),('C4',frozenset({(0,1),(1,2),(2,3),(0,3)})),('prism',frozenset({(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)}))]
    for name,E in graphs:
        b=tau(E)-1;order=tuple(sorted(vertices(E)))
        for k in range(1,13):
            ans,calls=solve(E,b,order,k)
            if len(order)<=4:assert (ans is not None)==direct_solve(E,b,order,k)
            if ans is not None:
                f,l,nodes,r=verify_topology(E,b,order,ans);assert f==k
                print(name,'fixed order fact optimum',f,'distinct LP children',l,'witness total',1+f+l if lp2(E)<=2*b else 'oracle only; direct LP root','calls at optimum',calls,flush=True);break
        else:print(name,'no proof <=12 facts',flush=True)
