import sympy as s, json, time,itertools,math
from pathlib import Path
start=time.perf_counter(); a,r,u=s.symbols('a r u',positive=True)
S=a*r; H=a/r; S1=S+u; H1=H+1/u; residual=s.factor(S1*H1-(a+1)**2)
assert s.cancel(residual-a*(u-r)**2/(r*u))==0
assert s.cancel((S1-r**2*H1).subs(u,r))==0
# Symbolic identity for conventional direct two-step CS using positive variables (human-supplied inequality).
v=s.Symbol('v',positive=True); assert s.cancel((u+v)*(1/u+1/v)-4-(u-v)**2/(u*v))==0
# Exact min-plus automaton on permitted increments; state records previous increment was 1.
# Deliberately relax first-step condition (may be 1); still sufficient for lower bound.
dp=(0,math.inf); vals=[0]
for j in range(1,2023):
 dp=(min(dp)+2,dp[0]+1); vals.append(min(dp));assert vals[-1]==j+j//2
assert 1+vals[-1]==3034
p4={'residual':str(residual),'equality_ratio_identity':'S1-r^2*H1=0 if u=r','automaton_steps':2022,'min_total':1+vals[-1],'seconds':time.perf_counter()-start,'note':'manually supplied recoding, signs and no-consecutive-ones argument; symbolic identities exact, DP finite implementation check; proof general by pairing increments'}
# Given row i (zero based), red coordinate (r_i,i-r_i).
def chain(red):
 h=[];checks=0
 for i,c in enumerate(red):
  best=0
  for j,b in enumerate(red[:i]):
   checks+=1
   if b<=c and j-b<=i-c:best=max(best,h[j])
  h.append(1+best)
 return max(h),checks,h

def grid(red):
 prev=[1];work=1
 for i,c in enumerate(red[1:],1):
  cur=[]
  for j in range(i+1):
   cur.append(max(prev[j-1] if j else -1,prev[j] if j<i else -1)+(j==c));work+=1
  prev=cur
 return max(prev),work

def construct(n):
 red=[]
 for i in range(n):
  block=1<<((i+1).bit_length()-1);j=i+1-block;red.append(block-1-j)
 return tuple(red)
rows=[]
for n in range(1,9):
 t0=time.perf_counter();redlist=list(itertools.product(*map(range,range(1,n+1))));prep=time.perf_counter()-t0
 t0=time.perf_counter();c=[chain(red) for red in redlist];ct=time.perf_counter()-t0
 t0=time.perf_counter();g=[grid(red) for red in redlist];gt=time.perf_counter()-t0
 assert all(a[0]==b[0] for a,b in zip(c,g));
 for red,(_,_,ranks) in zip(redlist,c):
  # Verify rank antichains' bound and doubling argument on every finite configuration.
  groups={h:[i for i,h2 in enumerate(ranks) if h2==h] for h in set(ranks)}; total=0
  for group in sorted(groups.values(),key=min):
   assert len(group)<=min(group)+1 and min(group)<=total;total+=len(group)
  assert total==n and n<=2**max(ranks)-1
 val=min(a[0] for a in c);expected=n.bit_length();w=construct(n);assert val==expected==chain(w)[0]
 rows.append(dict(n=n,configs=len(redlist),minimum=val,construct=w,chain_pairs=sum(a[1] for a in c),grid_cells=sum(b[1] for b in g),generation_seconds=prep,chain_seconds=ct,grid_seconds=gt))
 print(n,len(redlist),val,round(ct,4),round(gt,4),flush=True)
Path('transfer_results.json').write_text(json.dumps({'p4':p4,'p5':rows},indent=2)+'\n');print('p4',p4);print('p5 configs',sum(r['configs'] for r in rows));print('all checks passed')
