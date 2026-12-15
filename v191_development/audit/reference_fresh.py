"""Independent reference methods. No Psolver proof modules imported."""
import json,subprocess,collections,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];refs=json.loads((ROOT.parent/'v190_development/cases/references.json').read_text());out={}
def save(k,v,method):out[f'{k:02}']=dict(answer=v,method=method);print(k,v,method,flush=True)
exe=ROOT/'audit/permutation_ref.bin'
subprocess.run(['g++','-O3','-std=c++17',str(ROOT/'audit/permutation_reference.cpp'),'-o',str(exe)],check=True)
for i,v in enumerate(subprocess.check_output([str(exe)],text=True).splitlines(),1):save(i,int(v),'independent Held-Karp prefix DP in C++; fixed-start rotation for cyclic count, endpoint guards when applicable')
exe.unlink()
# Independent bounded window DP: a new selected vertex completes a
# forbidden pair at distance 4, or a triple with predecessors at 3,5.
d={0:0}
for i in range(1,96):
 z={}
 for old,v in d.items():
  for b in (0,1):
   if b and (old>>3&1 or (old>>2&1 and old>>4&1)):continue
   new=((old<<1)|b)&31
   z[new]=max(z.get(new,-1),v+b*(1+i%5))
 d=z
save(6,max(d.values()),'independent five-position weighted window recurrence')
# At most one from each residue; gap13 connects residue classes differing
# by 2 mod 11. Arrange classes in that cycle and solve a small choice DP.
groups=[[None]+list(range(r,77,11)) for r in [(2*i)%11 for i in range(11)]]
def allowed(a,b):return a is None or b is None or abs(a-b)!=13
def w(a):return 0 if a is None else 1+a%9
best=0
for first in groups[0]:
 d={first:w(first)}
 for group in groups[1:]:
  d={b:max((val+w(b) for a,val in d.items() if allowed(a,b)),default=-10**9) for b in group}
 best=max(best,max(v for a,v in d.items() if allowed(a,first)))
save(7,best,'residue-class cycle DP with exact one-member choice and closing compatibility')
save(8,8,'witness (2,3); positive multipliers 7/30 and 1/30 for gradients (4,6) and (2,18), giving objective gradient (1,2)')
# For (2,3), g1 gradient (4,6), g2 (2,18): lambda=7/30, mu=1/30 -> (1,2).
# Positive convex support certificate is exact with both equations active.
save(9,98,'witness (1,2,3); sum of both convex quadratic gradients equals objective gradient (2,12,24)')
xs=range(11,10000001,37);ys=[y for y in range(-100,101) if y%9==4]
save(10,sum(x*x for x in xs)*len(ys)+2*len(xs)*sum(y**3 for y in ys),'independent direct arithmetic progression and bounded quartic sums')
refs['v191_fresh']=out
(ROOT/'cases/references.json').write_text(json.dumps(refs,indent=1,sort_keys=True)+'\n')
