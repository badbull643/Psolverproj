"""Bounded exact AND-DAG search in Stage 32 permissive live model."""
from live_routes import *
from proof_quotient import DEAD,branch_targets
from reference_stage31 import partitions
from itertools import product,chain
import time
def intparts(d,lo=1):
    if not d:yield ();return
    for a in range(lo,d+1):
        for rest in intparts(d-a,a):yield (a,)+rest

@lru_cache(None)
def safe_downsets(E,b):
    # Safe subgraphs form an upward-closed family. Walk only safe deletions.
    seen={E};stack=[E];out=[]
    while stack:
        D=stack.pop();td=tau(D)
        if td<=b:continue
        out.append((D,td))
        for e in sorted(D):
            Z=D-{e}
            if Z not in seen:seen.add(Z);stack.append(Z)
    return tuple(out)

def targets_fast(s,v,take):
    _,D,J,c,h=s;T=vertices(D)-J
    A=J|({v} if v is not None else set())
    D0=delete(D,{v}) if take and v is not None else D
    seen={D0};stack=[D0];out=set();floor=c-int(take)
    while stack:
        D1=stack.pop()
        if any(set(e)<=A for e in D1):out.add(DEAD)
        else:
            J1=A&vertices(D1);T1=vertices(D1)-J1
            Phi=vertices(incident(D1,J1))-J1
            H=delete(D1,J1|Phi);upper=len(Phi)+tau(H)-1
            if upper<floor:continue
            h1=h+len(T)-len(T1)-1
            for c1 in range(floor,upper+1):out.add(('f',D1,J1,c1,h1))
        for e in D1:
            Z=D1-{e}
            if Z not in seen:seen.add(Z);stack.append(Z)
    return out

def target_test(s,v,take,w):
    _,D,J,c,h=s;T=vertices(D)-J
    A=J|({v} if v is not None else set())
    D0=delete(D,{v}) if take and v is not None else D
    if w==DEAD:return any(set(e)<=A for e in D0)
    if w[0]!='f':return False
    _,D1,J1,c1,h1=w
    if not D1<=D0 or any(set(e)<=A for e in D1):return False
    if J1!=A&vertices(D1) or h1!=h+len(T)-len(vertices(D1)-J1)-1:return False
    Phi=vertices(incident(D1,J1))-J1
    return c-int(take)<=c1<len(Phi)+tau(delete(D1,J1|Phi))

class Model:
    def __init__(self,G,live=True,empty=True):
        self.G=G;self.n=len(vertices(G));self.live=live;self.empty=empty
        self.root=('i',G,tau(G)-1)
    def leaf(self,s):return s==DEAD or leaf(s)
    @lru_cache(None)
    def instance_rules(self,s):
        _,E,b=s; V=vertices(E);out={}
        def put(ch,op):
            ch=frozenset(ch)
            if s not in ch:out.setdefault(ch,op)
        for v in sorted(V):
            N=vertices(incident(E,{v}))-{v}
            put((('i',delete(E,{v}),b-1),('i',delete(E,N|{v}),b-len(N))),('exact',v))
        for blocks in partitions(comps(E)):
            for vals in product(*(range(-self.n,tau(B)) for B in blocks)):
                ch=tuple(('i',B,c) for B,c in zip(blocks,vals)); eb=b-sum(c+1 for c in vals)
                if len(blocks)>=2 and eb==-1:put(ch,('compose',ch))
                if self.empty and -self.n<=eb<0:
                    d=-eb-1
                    for parts in intparts(d):
                        empty=tuple(('i',frozenset(),-a-1) for a in (parts or (0,)))
                        allch=ch+empty;put(allch,('compose',allch))
        for D,td in safe_downsets(E,b):
            if D!=E:put((('i',D,b),),('weak',))
            if self.live:
                for c in range(b,td):put((('f',D,frozenset(),c,len(V-vertices(D))),),('enter',))
        return tuple(out.items())
    def rules(self,s,selected,room):
        if self.leaf(s):yield frozenset(),('leaf',);return
        if s[0]=='i':
            yield from ((a,b) for a,b in self.instance_rules(s) if len(a-selected)<=room);return
        _,D,J,c,h=s; T,K,_,W,b,_,Phi=info(s)
        ch=frozenset({('i',delete(D,J|Phi),b)})
        if len(ch-selected)<=room:yield ch,('close',)
        seen=set()
        for v in list(sorted(T))+([None] if h else []):
            if room==0:
                skip={w for w in selected if target_test(s,v,False,w)}
                take={w for w in selected if target_test(s,v,True,w)}
            else:
                skip=targets_fast(s,v,False);take=targets_fast(s,v,True)
            if room==1:
                pairs=chain(((a,a) for a in skip&take),product(skip&selected,take),product(skip,take&selected))
            else:pairs=product(skip,take)
            for a,b in pairs:
                ch=frozenset({a,b})
                if ch in seen or len(ch-selected)>room:continue
                seen.add(ch);yield ch,('extend',v,a,b)
    @lru_cache(None)
    def tree(self,s,k):
        if k<1:return False
        if self.leaf(s):return True
        if k==1:return False
        for ch,op in self.rules(s,frozenset({s}),k-1):
            if s in ch or len(ch)>k-1:continue
            rem=k-1
            for a in sorted(ch,key=repr):
                # minimum child tree size up to remaining allowance
                z=next((j for j in range(1,rem+1) if self.tree(a,j)),None)
                if z is None:break
                rem-=z
            else:return True
        return False
    def solve(self,k,seconds=8):
        start=time.monotonic();calls=0;memo=set()
        def rec(selected,chosen):
            nonlocal calls
            calls+=1
            if calls%64==0 and time.monotonic()-start>seconds:raise TimeoutError
            pending=selected-chosen.keys()
            if not pending:return chosen
            leaves={s:(frozenset(),('leaf',)) for s in pending if self.leaf(s)}
            if leaves:return rec(selected,chosen|leaves)
            key=(selected,frozenset((s,ch) for s,(ch,op) in chosen.items()))
            if key in memo:return None
            s=min(pending,key=lambda s:(len(s[1]),repr(s)))
            room=k-len(selected)
            def cycle(ch):
                stack=list(ch);seen=set()
                while stack:
                    a=stack.pop()
                    if a==s:return True
                    if a not in seen and a in chosen:seen.add(a);stack.extend(chosen[a][0])
                return False
            for ch,op in self.rules(s,selected,room):
                if cycle(ch):continue
                r=rec(selected|ch,chosen|{s:(ch,op)})
                if r is not None:return r
            memo.add(key);return None
        try:r=rec(frozenset({self.root}),{});status='yes' if r is not None else 'no'
        except TimeoutError:r=None;status='timeout'
        return status,r,calls,time.monotonic()-start

def complete_graph(n,offset=0):return frozenset(combinations(range(offset,offset+n),2))
if __name__=='__main__':
    tri=frozenset().union(*(complete_graph(3,i*3) for i in range(3)))
    for name,G,maxk in [('K4',complete_graph(4),3),('3triangles',tri,4),('2K4',complete_graph(4)|complete_graph(4,4),7),('triangle_chain',tri|{(2,3),(5,6)},6)]:
        print(name,'tau',tau(G),'lp2',lp2(G),flush=True)
        for mode in [False,True]:
            m=Model(G,mode)
            for k in range(1,maxk+1):
                status,r,calls,dt=m.solve(k,8)
                print('live',mode,'k',k,status,calls,round(dt,3),flush=True)
                if status=='yes':
                    assert len(r)<=k
                    print('witness',repr(r),flush=True);break
                if status=='timeout':break
            if not mode:
                print('instance-only tree min',next((k for k in range(1,2*maxk+1) if m.tree(m.root,k)),None),flush=True)
