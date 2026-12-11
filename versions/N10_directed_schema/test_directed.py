import random,json,time
from collections import Counter,deque
from itertools import product
from scipy.optimize import milp,Bounds,LinearConstraint,linprog
import numpy as np
from directed import *
rng=random.Random(20261211)
positive={'counts','buffered','explicit'}
negative={'integer','modular','potential','hole','deadlock','guard_cut'}
results={'seed':20261211,'counts':{},'examples':[]}
counts=Counter()

def check(D,s,t,g=False):
    c=D.query(s,t,g)
    if c['kind']!='unknown': assert verify(D.A,s,t,c,g),(D.A,s,t,c)
    counts[c['kind']]+=1
    return c

def brute(cols,s,t,guard,w):
    # Independent concrete BFS, bound via known grading (strict, or positive coords).
    Q=deque([s]); seen={s}; K=dot(w,t)
    while Q:
        x=Q.popleft()
        if x==t: return True
        for a in cols:
            y=add(x,a)
            if dot(w,y)<=K and (not guard or min(y)>=0) and y not in seen: seen.add(y);Q.append(y)
    return False

# Known strictly increasing grading: arbitrary transverse motion.
for _ in range(100):
    m=rng.randint(2,5); A=[[rng.randint(1,4) for i in range(m)],[rng.randint(-4,4) for i in range(m)]]; D=Directed(A)
    for __ in range(6):
        s=(rng.randrange(4),rng.randrange(4)); t=(rng.randrange(9),rng.randrange(9))
        for guard in [False,True]:
            c=check(D,s,t,guard); assert c['kind']!='unknown'
            assert (c['kind'] in positive)==brute(D.cols,s,t,guard,(1,0)),(A,s,t,guard,c)
            counts['strict_reference']+=1
# Conserved total, including cycles: finite guarded state space.
for _ in range(60):
    m=rng.randint(2,5); A0=[rng.randint(-3,3) for i in range(m)]; A=[A0,[-x for x in A0]]; D=Directed(A)
    for __ in range(5):
        K=rng.randrange(10); x=rng.randrange(K+1); y=rng.randrange(K+1); s=(x,K-x); t=(y,K-y)
        c=check(D,s,t,True); assert c['kind']!='unknown'
        assert (c['kind'] in positive)==brute(D.cols,s,t,True,(1,1)),(A,s,t,c)
        counts['bounded_guard_reference']+=1
# General systems: compare with SciPy MILP, which is numerical and only a cross-check.
for _ in range(90):
    n=rng.randint(1,3);m=rng.randint(2,5);A=[[rng.randint(-3,3) for _ in range(m)] for _ in range(n)]; D=Directed(A)
    mat=np.array(A,dtype=float)
    for i in range(m):
        q=linprog(np.zeros(m),A_eq=mat,b_eq=-mat[:,i],bounds=(0,None),method='highs')
        if q.status in (0,2): assert (i in D.R)==(q.status==0);counts['cone_reference']+=1
    for __ in range(5):
        s=(0,)*n; t=tuple(rng.randint(-6,6) for i in range(n)); c=check(D,s,t)
        q=milp(np.ones(m),integrality=np.ones(m),bounds=Bounds(0,np.inf),constraints=LinearConstraint(mat,t,t),options={'time_limit':1.0})
        if q.status in (0,2):
            assert c['kind']!='unknown' and (c['kind'] in positive)==(q.status==0),(A,t,c,q.message)
            counts['milp_reference']+=1
        else: counts['milp_unresolved']+=1
        z=[rng.randrange(5) for i in range(m)]; t=vec(D.A*Matrix(z)); c=check(D,s,t); assert c['kind'] in positive; counts['planted_counts']+=1
# One-dimensional residue libraries against independent dynamic programming.
for _ in range(120):
    moves=[rng.randint(2,20) for i in range(rng.randint(2,5))]; L=ResidueLibrary(moves); reachable={0}
    for t in range(101):
        if any(t-a in reachable for a in moves): reachable.add(t)
        c=L.query(t); assert verify_residue(moves,t,c); assert (c['kind']=='counts')==(t in reachable)
        counts['residue_reference']+=1
    t=10**30+7; c=L.query(t); assert verify_residue(moves,t,c); counts['huge_residue']+=1
# Cases covering failures; same inputs tested on successive relaxations in report.
examples=[('integer',[[1],[0]],(0,0),(0,1),False),('modular',[[4]],(0,),(2,),False),('potential',[[2,3]],(0,),(-1,),False),('hole',[[2,3]],(0,),(1,),False),('mixed quotient hole',[[2,-2,0,1],[0,0,2,3]],(0,0),(1,1),False),('inverse',[[2,-4,3]],(0,),(1,),False),('deadlock',[[2,-1],[-1,2]],(0,0),(1,1),True),('guarded ordering',[[2,-1],[-1,2]],(0,1),(1,2),True),('guard cut',[[2,-3],[-2,3]],(0,2),(1,1),True),('guard unresolved',[[2,-2,0],[-2,2,-1]],(0,3),(2,0),True),('buffer',[[2,-1],[-1,2]],(2,2),(7,7),True)]
for name,A,s,t,g in examples:
    D=Directed(A);c=check(D,s,t,g);results['examples'].append(dict(name=name,A=A,s=s,t=t,guarded=g,reversible=D.R,grade=D.w,cert=c))
# Negative cert tampering
A=[[2,3]];D=Directed(A);c=D.query([0],[1]);assert c['kind']=='hole'; c['states']=[]; assert not verify(A,[0],[1],c)
L=ResidueLibrary([4,7]); c=L.query(5);assert c['kind']=='residue_cut'; c={'kind':'residue_cut','dist':[0,None,None,None]};assert not verify_residue([4,7],5,c)
# Resource limit never treated as impossibility.
D=Directed([[2,3]]); c=D.query([0],[7],cap=1); assert c['kind']=='unknown'; print('cap example',c)
assert results['examples'][-3]['cert']['kind']=='guard_cut'
assert results['examples'][-2]['cert']['kind']=='unknown'
assert verify([[2,-2,0],[-2,2,-1]],[0,3],[2,0],dict(kind='explicit',moves=[0,2]),True)
# Published reference example: MathWorld Frobenius number {6,9,20}=43.
L=ResidueLibrary([6,9,20]); assert max(L.dist)-L.a==43
for t in [43,*range(44,50),10**30+7]: assert verify_residue(L.moves,t,L.query(t))
results['published_example']={'moves':L.moves,'residue_thresholds':L.dist,'frobenius':max(L.dist)-L.a,'queries':{str(t):L.query(t) for t in [43,44,10**30+7]}}
results['counts']=dict(counts); print(json.dumps(results,indent=2));open('results.json','w').write(json.dumps(results,indent=2)+'\n')
