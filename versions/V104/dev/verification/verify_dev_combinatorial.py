"""Exact checks of the V104 combinatorial development answers with CP-SAT (dev infrastructure only)."""
import itertools, math
from ortools.sat.python import cp_model
def maxset(N, bad, k_forbid_all=True, t=60):
    m=cp_model.CpModel(); x=[m.NewBoolVar('') for _ in range(N)]
    for c in bad: m.Add(sum(x[i] for i in c)<=len(c)-1)
    m.Maximize(sum(x)); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=t; s.parameters.num_workers=2
    st=s.Solve(m); return int(s.ObjectiveValue()), s.StatusName(st)
R={}
# C01 no three in line 8x8
n=8; pts=[(i,j) for i in range(n) for j in range(n)]
bad=[c for c in itertools.combinations(range(n*n),3) if (pts[c[1]][0]-pts[c[0]][0])*(pts[c[2]][1]-pts[c[0]][1])==(pts[c[2]][0]-pts[c[0]][0])*(pts[c[1]][1]-pts[c[0]][1])]
R['C01']=maxset(n*n,bad)
# C02 Golomb ruler with 8 marks: minimum length
m=cp_model.CpModel(); L=40; a=[m.NewIntVar(0,L,'') for _ in range(8)]; m.Add(a[0]==0)
for i in range(7): m.Add(a[i]<a[i+1])
d=[a[j]-a[i] for i,j in itertools.combinations(range(8),2)]; dv=[m.NewIntVar(1,L,'') for _ in d]
for v,e in zip(dv,d): m.Add(v==e)
m.AddAllDifferent(dv); m.Add(a[1]-a[0]<a[7]-a[6]); m.Minimize(a[7]); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=120; s.parameters.num_workers=2
st=s.Solve(m); R['C02']=(int(s.ObjectiveValue()), s.StatusName(st))
# C03 Costas array of order 12 exists: Welch construction with p=13, primitive root 2
p=13; perm=[pow(2,i,p) for i in range(1,p)]
ok=all(len({(j-i,perm[j]-perm[i]) for i,j in itertools.combinations(range(12),2)})==66 for _ in [0])
R['C03']=(ok, sorted(perm)==list(range(1,13)))
# C04 cap set in F_3^4
V=list(itertools.product(range(3),repeat=4)); idx={v:i for i,v in enumerate(V)}
lines={tuple(sorted((idx[a],idx[b],idx[tuple((-x-y)%3 for x,y in zip(a,b))]))) for a,b in itertools.combinations(V,2)}
R['C04']=maxset(81,lines)
# C05 corner-free 7x7, corners {(x,y),(x+d,y),(x,y+d)} with d>0
n=7; I=lambda x,y:x*n+y
R['C05']=maxset(n*n,[(I(x,y),I(x+d,y),I(x,y+d)) for x in range(n) for y in range(n) for d in range(1,n) if x+d<n and y+d<n])
# C06 7x7 grid, no four chosen cells forming corners of an axis-parallel rectangle
R['C06']=maxset(49,[(I(r1,c1),I(r1,c2),I(r2,c1),I(r2,c2)) for r1,r2 in itertools.combinations(range(7),2) for c1,c2 in itertools.combinations(range(7),2)])
# C07 largest Sidon subset of 1..30 (all pairwise sums a+b, a<=b, distinct)
N=30; bad=[]
for a,b,c,d in itertools.product(range(1,N+1),repeat=4):
    if a<=b and c<=d and (a,b)<(c,d) and a+b==c+d: bad.append(tuple(sorted({a-1,b-1,c-1,d-1})))
R['C07']=maxset(N,set(bad))
# C08 number of ways to place 8 non-attacking queens on 8x8
def queens(n,row=0,cols=(),):
    if row==n: return 1
    return sum(queens(n,row+1,cols+(c,)) for c in range(n) if all(c!=cc and abs(c-cc)!=row-r for r,cc in enumerate(cols)))
R['C08']=queens(8)
# C09 minimum number of queens attacking or occupying every square of 8x8
m=cp_model.CpModel(); q=[m.NewBoolVar('') for _ in range(64)]
att=lambda a,b: a==b or a[0]==b[0] or a[1]==b[1] or abs(a[0]-b[0])==abs(a[1]-b[1])
P=[(i,j) for i in range(8) for j in range(8)]
for s_ in P: m.AddBoolOr([q[k] for k,t in enumerate(P) if att(s_,t)])
m.Minimize(sum(q)); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=60; st=s.Solve(m); R['C09']=(int(s.ObjectiveValue()), s.StatusName(st))
# C10 chromatic number of the Groetzsch graph (Mycielskian of the 5-cycle)
E=[(i,(i+1)%5) for i in range(5)]+[(5+i,(i+1)%5) for i in range(5)]+[(5+i,(i-1)%5) for i in range(5)]+[(5+i,10) for i in range(5)]
def colourable(k): return any(all(c[a]!=c[b] for a,b in E) for c in itertools.product(range(k),repeat=11))
R['C10']=next(k for k in range(1,6) if colourable(k))
# C11 minimum binary code of length 6 covering every word within Hamming distance 1
W=list(range(64)); m=cp_model.CpModel(); x=[m.NewBoolVar('') for _ in W]
for w in W: m.AddBoolOr([x[w]]+[x[w^(1<<b)] for b in range(6)])
m.Minimize(sum(x)); s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=60; s.parameters.num_workers=2; st=s.Solve(m); R['C11']=(int(s.ObjectiveValue()), s.StatusName(st))
for k,v in R.items(): print(k,v)
