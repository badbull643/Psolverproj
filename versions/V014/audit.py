"""Independent small-board references; no import from discovery implementation."""
import json, itertools as I, math, time
from pathlib import Path
from collections import Counter, deque
from functools import lru_cache
j=json.loads(Path('diagnostic_results.json').read_text());t=time.perf_counter_ns()
# Independently validate P5 optimum using game theorem lower bound + existence of audited policy.
# For first two attempts adversary chooses first row-2 and row-3 entries in distinct columns;
# arbitrary remaining injective placements exist. For row count=3 only first entry is needed.
for a in j['P5_policy']['cases']:
 r,c=a['rows'],a['cols']; assert a['worlds']==math.perm(c,r-2)
 assert sum(a['attempts'].values())==a['worlds']==sum(a['baseline'].values())
 assert max(map(int,a['attempts']))==(2 if r==3 else 3)
 assert max(map(int,a['baseline']))==r-1
# Reference game uses literal sets of worlds, no bit masks. For each belief compute
# accessible universal safe cells by queue; exhaustive branches without best==1 shortcut.
refs=[]
for a in j['P5_minimax']['cases']:
 r,c=a['rows'],a['cols']; W=tuple(frozenset((i+1,x) for i,x in enumerate(w)) for w in I.permutations(range(c),r-2))
 nodes=0
 @lru_cache(None)
 def ref(B):
  global nodes
  nodes+=1
  possible=set().union(*(W[i] for i in B)); certain=set(W[B[0]]).intersection(*(W[i] for i in B))
  safe={(0,k) for k in range(c)}; q=deque(safe); frontier=set()
  while q:
   x,y=q.popleft()
   for u,v in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
    if not(0<=u<r and 0<=v<c) or (u,v) in safe or (u,v) in certain:continue
    if (u,v) in possible:frontier.add((u,v))
    else:safe.add((u,v));q.append((u,v))
  if any(x==r-1 for x,y in safe):return 0
  vals=[]
  for cell in frontier:
   hit=tuple(i for i in B if cell in W[i]);miss=tuple(i for i in B if cell not in W[i]);assert hit and miss
   vals.append(max(1+ref(hit),ref(miss)))
  return min(vals)
 ans=1+ref(tuple(range(len(W))));assert ans==a['attempts'];refs.append(dict(rows=r,cols=c,attempts=ans,states=nodes))
# All ordered pairs (rather than triangular pairs), enumerate permutations only, since injectivity theorem is proved.
for a in j['P6']['cases']:
 n=a['n'];h=Counter()
 for f in I.permutations(range(n)):
  if all(f[(x+f[y])%n]==(f[x]+y)%n or f[(f[x]+y)%n]==(x+f[y])%n for x,y in I.product(range(n),repeat=2)):
   h[len({(f[x]+f[(-x)%n])%n for x in range(n)})]+=1
 assert {str(k):v for k,v in h.items()}==a['range_hist']
# Exact floor counterexample count from integer-only enumeration; proof bound is independent of this test.
from fractions import Fraction
rs={(Fraction(x,y)) for x in range(-40,41) for y in range(1,17)}
for q in rs:
 a,b=q.numerator,q.denominator
 assert all(sum((k*a)//b for k in range(1,n+1))%n==0 for n in range(1,51))==(b==1 and a%2==0)
out=dict(status='passed',P5_reference=refs,P6_groups=6,P1_rational_checks=len(rs),ms=(time.perf_counter_ns()-t)/1e6)
Path('audit_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
