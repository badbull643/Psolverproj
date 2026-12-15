"""Post-freeze explicit diagnostic compositions. Not measured solver routes.
Manual structure hints; literal encodings unchanged. No reference reads until
after computing values. Algebraic identities checked using existing Poly.
"""
import json,time,math,collections
from fractions import Fraction as Q
from pathlib import Path
from psolve.spec import Spec
from psolve import terms as T
from psolve.unbounded import Poly
ROOT=Path(__file__).resolve().parents[1]
def spec(c):return Spec(ROOT/'cases'/(c+'.py'))
def sequence(c):
 s=spec(c);p=s.params;n=p['n'];m=max(p['a'],p['b']);states={():1};largest=1
 for i in range(n):
  z=collections.defaultdict(int)
  for old,v in states.items():
   for take in (0,1):
    if take and any(len(old)>=j and old[-j] for j in (p['a'],p['b'])):continue
    z[(*old,take)[-m:]]+=v
  states=z;largest=max(largest,len(z))
 return sum(states.values()),dict(method='manually supplied last-m interface; restrict/group/collect/repeat',max_states=largest)
def permutation(c):
 s=spec(c);p=s.params;xs=list(range(p['lo'],p['hi']+1));n=len(xs)
 states={(0,-1):1};largest=1
 for i in range(n):
  z=collections.defaultdict(int)
  for (mask,j),v in states.items():
   for k,x in enumerate(xs):
    if mask>>k&1 or j>=0 and abs(x-xs[j])<p['d']:continue
    z[(mask|1<<k,k)]+=v
  states=z;largest=max(largest,len(z))
 return sum(states.values()),dict(method='manually supplied used set and last value; restrict/group/count/repeat',max_states=largest)
def functions(c):
 s=spec(c);p=s.params;keys=list(range(p['lo'],p['hi']+1));n=p['n'];limits=p['cap'];states={(0,)*len(keys):1}
 for _ in range(n):
  z=collections.defaultdict(int)
  for st,v in states.items():
   for a in range(len(keys)):
    if st[a]>=limits:continue
    x=list(st);x[a]+=1;z[tuple(x)]+=v
  states=z
 return sum(states.values()),dict(method='manually supplied counts per assigned value; collect/group/repeat')
def weighted(c):
 s=spec(c);p=s.params;g=list(s.space(p).ground);dp={0:0}
 for x in g:
  cost=x%p['wm']+p['one'];value=x**p['pow']%p['vm']+p['one'];z=dict(dp)
  for w,v in dp.items():
   if w+cost<=p['cap']:z[w+cost]=max(z.get(w+cost,0),v+value)
  dp=z
 return max(dp.values()),dict(method='manually supplied additive weight interface; compare/group/combine/repeat')
def quartic(c):
 s=spec(c);p=s.params;x=Poly.var(0,1);f=T.fast(s.score_term)(dict(p,**{s.var_name:x}))
 half=Q(p['a'],2);low=Q(p['b'])-half**2
 assert f.c==((x*x-half)**2+low).c and 0<=half<=min(abs(p['lo']),p['hi'])**2 and p['lo']<=0<=p['hi']
 return int(low) if low.denominator==1 else str(low),dict(method='manual completion of square, coefficient identity replay',real_axiom='nonnegative squares; nonnegative real has a real square root',witness_squared=str(half),not_engine_certificate=True)
def roots(c):
 s=spec(c);p=s.params;x=Poly.var(0,1);a,b=s.cond_term.args;f=T.fast(a)(dict(p,**{s.var_name:x}))-T.fast(b)(dict(p,**{s.var_name:x}))
 # Derive roots of the monic quadratic in x^2 by bounded integer factor search.
 rs=[k for k in range(1,abs(p['b'])+1) if k*(p['a']-k)==p['b']]
 assert len(rs)==2 and max(rs)<=min(abs(p['lo']),p['hi'])**2 and p['lo']<=0<=p['hi']
 power=2 if f.degree()==6 else 1
 assert f.c==((x**power)*(x*x-rs[0])*(x*x-rs[1])).c
 return 5,dict(method='manual structural substitution t=x^2; coefficient identity replay and factor enumeration',positive_squared_roots=rs,real_axiom='zero product; positive real square roots exist and ± roots are distinct',not_engine_certificate=True)
def disk(c):
 s=spec(c);p=s.params;a,b=p.get('a',1),p.get('b',1);x,y=Poly.var(0,2),Poly.var(1,2)
 assert ((a*a+b*b)*(x*x+y*y)-(a*x+b*y)**2).c==(b*x-a*y).__pow__(2).c
 r=math.isqrt(p['r2']);assert r*r==p['r2'] and p['lo']<=-r<=r<=p['hi']
 return f'{r}*sqrt({a*a+b*b})',dict(method='manual sum-of-squares identity and attainable proportional vector',real_axiom='square root existence; equality at scaled vector',not_engine_certificate=True)
def residue1(c):
 s=spec(c);p=s.params;m=p['m'];lo,hi=p['lo'],p['hi']
 cnt=lambda r:(hi-r)//m-(lo-1-r)//m
 v=sum(cnt(r) for r in range(m) if s.holds(r,p))
 return v,dict(method='explicit residue partition; binomial congruence preserves polynomial predicate; count and combine',period=m)
def residue2(c):
 s=spec(c);p=s.params;m,k=p['m'],p['k'];z=math.lcm(m,k)
 # Direct all residue pairs; aggregate multiplicities; congruence
 # compatibility follows from z divisible by both moduli.
 lo,hi=p['lo'],p['hi'];cnt=[(hi-r)//z-(lo-1-r)//z for r in range(z)]
 val=sum(cnt[a]*cnt[b] for a in range(z) for b in range(z) if (a+b)%m==0 and a*b%k==0)
 return val,dict(method='manually supplied complete joint residue partition, periodic polynomial congruence; group/collect/combine',period=z,residue_pairs=z*z)
def main():
 cases=[('fresh/L3',sequence),('exposed/L5',sequence),('fresh/C4',permutation),('exposed/C5',permutation),('fresh/S4',functions),('exposed/S6',functions),('fresh/D4',weighted),('exposed/D6',weighted),('fresh/A3',quartic),('exposed/A5',quartic),('fresh/A4',roots),('exposed/A6',roots),('fresh/G4',disk),('exposed/G5',disk),('fresh/N3',residue1),('fresh/N4',residue2)]
 out=[]
 for c,fn in cases:
  t=time.monotonic()
  try:v,details=fn(c);r=dict(case=c,value=v,details=details,seconds=time.monotonic()-t)
  except Exception as e:r=dict(case=c,error=repr(e),seconds=time.monotonic()-t)
  out.append(r);print(r,flush=True)
 (ROOT/'explicit_compositions.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
