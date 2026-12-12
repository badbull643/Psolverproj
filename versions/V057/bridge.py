"""Structural depth challenges under a positive rooted pattern promise."""
from core import *
from language import check,nv
from itertools import product
from collections import Counter
def chain(word):
    return tuple((j,b,j+1) for j,b in enumerate(word))
def level(d):
    return tuple((j,b,j+1) for j in range(d) for b in [0,1])
def accepts(P,g):
    M=[[0]*nv(g) for _ in range(2)]
    for i,a,j in g:M[a][i]|=1<<j
    return check(P,M) is not None
def discover(ask,bound):
    if ask(level(bound)):return 'unresolved',None
    lo,hi=bound,2*bound
    if not ask(level(hi)):return 'unresolved',None
    while hi-lo>1:
        mid=(lo+hi)//2
        if ask(level(mid)):hi=mid
        else:lo=mid
    letters=[int(ask(tuple(e for e in level(hi) if e!=(j,0,j+1)))) for j in range(hi)]
    P=chain(letters)
    if ask(P):return 'proved',P
    return 'insufficient_depth_only',None
def run():
    R=load('v56_reps.json');T=load('v56_six.json');out=[]
    ctrl=chain((0,0,0,0,0))+((0,1,1),)
    for tag,P in [('old',p) for p in R]+[('path',chain(w)) for w in product([0,1],repeat=5)]+[('branch',ctrl)]:
        seen=[];j=0;before=[]
        while j>=0:
            g,y,n=T[j];a=accepts(P,g);before.append([j,a]);j=y if a else n
        def ask(g):
            a=accepts(P,g);seen.append((g,a));return a
        state,H=discover(ask,4)
        if tag=='old':assert state=='unresolved' and -j-1==len(out)
        if tag=='path':
            assert state=='proved' and H==P and accepts(P,H) and accepts(H,P)
            assert not (accepts(P,R[-j-1]) and accepts(R[-j-1],P))
        if tag=='branch':assert state=='insufficient_depth_only'
        out.append(dict(tag=tag,oracle=P,old_leaf=-j-1,old_trace=before,questions=seen,result=state,recovered=H))
    save('bridge.json',out)
    for tag in ['old','path','branch']:
        s=[a for a in out if a['tag']==tag]
        print(tag,len(s),Counter((a['result'],len(a['questions']),sum(len(g) for g,b in a['questions'])) for a in s))
    # Same depth-five benchmark, restricted to 6 arrows, using only final binary tree of V56 plus
    # a conventional catalogue of 899 old rules and 32 explicitly enumerated paths.
    C=R+[chain(w) for w in product([0,1],repeat=5)]
    @lru_cache(None)
    def gbs(ids):
        if len(ids)==1:return {ids[0]:[0,0]}
        choices=[]
        for i,g in enumerate(C):
            Y=tuple(h for h in ids if accepts(C[h],g))
            if Y and len(Y)<len(ids):choices.append((abs(len(ids)-2*len(Y)),len(g),i,Y))
        diff,e,i,y=min(choices)
        return {h:[a+1,b+e] for side in [y,tuple(h for h in ids if h not in y)] for h,(a,b) in gbs(side).items()}
    paths_by_leaf={}
    for i,v in enumerate(out[:-1]):paths_by_leaf.setdefault(v['old_leaf'],[]).append(i)
    costs={}
    for u in paths_by_leaf.values():costs.update(gbs(tuple(u)))
    save('bridge_gbs.json',costs)
    for group in [range(899),range(899,931)]:
        print('GBS extra labels, arrows',Counter(tuple(costs[h]) for h in group))
if __name__=='__main__':
    t=now();run();save('bridge_ns.json',now()-t)
