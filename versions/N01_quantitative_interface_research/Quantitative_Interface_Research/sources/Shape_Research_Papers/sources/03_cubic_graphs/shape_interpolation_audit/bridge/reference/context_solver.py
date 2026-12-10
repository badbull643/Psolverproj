"""Exact normalized source proof search, contextual facts and incremental fixed prefixes.
Uses Stage33 instance rule enumeration. Distinct segment owners are selected instance labels.
"""
from shared_solver import *
from collections import defaultdict

def fact(owner,A,D,c): return ('f',owner,A,D,c)
def dead(owner,A,e): return ('d',owner,A,e)
def residual(s):
    _,owner,A,D,c=s
    J=A&vertices(D);Phi=vertices(incident(D,J))-J
    return ('i',delete(D,A|Phi),c-len(Phi))
def isdead(D,A):return any(set(e)<=A for e in D)
def live(s):
    _,owner,A,D,c=s
    return ('f',D,A&vertices(D),c,len(vertices(owner[1])-A-vertices(D)))
def ctx_targets(s,v,k):
    _,owner,A,D,c=s; B=A|{v}; b=owner[2]
    D0=delete(D,{v}) if k else D
    out={dead(owner,B,e) for e in D0 if set(e)<=B}
    for z in targets_fast(live(s),v if v in vertices(D) else None,k):
        if z==DEAD:continue
        D1,c1=z[1],z[3]
        if c1>=b-len(B):out.add(fact(owner,B,D1,c1))
    return out

def ctx_test(s,v,k,w):
    _,owner,A,D,c=s;B=A|{v};D0=delete(D,{v}) if k else D
    if w[0]=='d':return w[1]==owner and w[2]==B and w[3] in D0 and set(w[3])<=B
    if w[0]!='f' or w[1]!=owner or w[2]!=B:return False
    _,_,_,D1,c1=w
    return c1>=owner[2]-len(B) and target_test(live(s),v if v in vertices(D) else None,k,live(w))

class ExactModel:
    def __init__(self,G):self.base=Model(G,True);self.root=self.base.root;self.n=self.base.n
    def leaf(self,s):
        if s[0]=='d':return True
        if s[0]=='i':return leaf(s)
        return s[2]==vertices(s[1][1]) and not s[3] and s[4]<0
    def rules(self,s,selected,room,orders):
        if self.leaf(s):yield frozenset(),('leaf',),orders;return
        if s[0]=='i':
            for ch,op in self.base.instance_rules(s):
                if op[0]=='enter':
                    a=next(iter(ch));ch=frozenset({fact(s,frozenset(),a[1],a[3])})
                if len(ch-selected)<=room:yield ch,op,orders
            return
        _,owner,A,D,c=s;V=vertices(owner[1]); j=len(A)
        assert j<len(V)
        ch=frozenset({residual(s)})
        if len(ch-selected)<=room:yield ch,('close',),orders
        prefix=orders.get(owner,())
        assert frozenset(prefix[:j])==A and len(prefix)>=j
        for v in ([prefix[j]] if len(prefix)>j else sorted(V-A)):
            neworders=orders if len(prefix)>j else orders|{owner:prefix+(v,)}
            if room==0:
                skip={w for w in selected if ctx_test(s,v,0,w)}
                take={w for w in selected if ctx_test(s,v,1,w)}
            else:
                skip=ctx_targets(s,v,0);take=ctx_targets(s,v,1)
            if room==1:
                pairs=chain(((a,a) for a in skip&take),product(skip&selected,take),product(skip,take&selected))
            else:pairs=product(skip,take)
            seen=set()
            for a,z in pairs:
                ch=frozenset({a,z})
                if ch in seen or len(ch-selected)>room:continue
                # Within the same v, ordered branches may be swapped only if each is legal;
                # both have the same future obligations. Keep one legal assignment.
                seen.add(ch);yield ch,('extend',v,a,z),neworders
    def solve(self,k,seconds=10):
        start=time.monotonic();calls=0;memo=set()
        def rec(selected,chosen,orders):
            nonlocal calls
            calls+=1
            if time.monotonic()-start>seconds:raise TimeoutError
            pending=selected-chosen.keys()
            if not pending:return chosen,orders
            leaves={s:(frozenset(),('leaf',)) for s in pending if self.leaf(s)}
            if leaves:return rec(selected,chosen|leaves,orders)
            key=(selected,frozenset((s,ch) for s,(ch,op) in chosen.items()),frozenset(orders.items()))
            if key in memo:return None
            s=min(pending,key=lambda s:(len(s[1]) if s[0]=='i' else len(s[3]),repr(s)))
            room=k-len(selected)
            def cycle(ch):
                stack=list(ch);seen=set()
                while stack:
                    a=stack.pop()
                    if a==s:return True
                    if a not in seen and a in chosen:seen.add(a);stack.extend(chosen[a][0])
                return False
            for ch,op,no in self.rules(s,selected,room,orders):
                if time.monotonic()-start>seconds:raise TimeoutError
                if cycle(ch):continue
                r=rec(selected|ch,chosen|{s:(ch,op)},no)
                if r is not None:return r
            memo.add(key);return None
        try:r=rec(frozenset({self.root}),{},{});status='yes' if r is not None else 'no'
        except TimeoutError:r=None;status='timeout'
        return status,r,calls,time.monotonic()-start
