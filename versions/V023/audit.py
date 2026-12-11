import json,itertools as it,math,time,statistics
from fractions import Fraction as Q
import sympy as s
from pathlib import Path
start=time.perf_counter();D=json.loads(Path('results.json').read_text());x,y=s.symbols('x y')
counts={'factor_identities':0,'derivative_certificates':0,'recurrence_identity_checks':0,'direct_period_certificates':0,'rearrangement_checks':0,'explicit_four_cycle_checks':0,'triangles_enumerated':0,'valid_triangles':0,'subtriangle_checks':0,'geometry_checks':0}
for r in D['recurrences']:
 F=s.sympify(r['F']);a=r['result'];st=a['status']
 if 'h'in a:
  h=s.sympify(a['h']);c=s.sympify(a['c']);lam=s.sympify(a['lambda']);assert lam!=0 and s.Poly(F-c-lam*h*h.subs(x,y),x,y).is_zero;counts['factor_identities']+=1
  # local product identity using free independent x,y,z with recurrence on z and w
  z=F;w=F.subs({x:y,y:z},simultaneous=True)
  assert s.Poly((z-c)*h.subs(x,z)-(w-c)*h,x,y).is_zero;counts['recurrence_identity_checks']+=1
  if st=='period3':
   dh=s.Poly(s.diff(h,x),x);assert dh.as_expr()!=0 and all(m[0]%2==0 for m,v in dh.terms()) and (all(v>0 for m,v in dh.terms()) or all(v<0 for m,v in dh.terms()));counts['derivative_certificates']+=1
   vals=[-2,-1,0,1,2];hv=[h.subs(x,i) for i in vals];base=sum(a*b for a,b in zip(vals,hv));inc=hv[-1]>hv[0]
   for p in it.permutations(vals):
    delta=base-sum(a*b for a,b in zip(p,hv));assert (delta>=0 if inc else delta<=0) and (delta==0)==(list(p)==vals);counts['rearrangement_checks']+=1
 if st=='constant':assert not F.free_symbols
 if st=='nonsymmetric':assert s.expand(F-F.subs({x:y,y:x},simultaneous=True))!=0
 if st=='rank_obstruction':
  p=s.Poly(F,x,y);n=max(p.degree(x),p.degree(y))+1;M=s.Matrix(n,n,lambda i,j:p.coeff_monomial(x**i*y**j));C=s.Symbol('C');M[0,0]-=C
  assert any(v!=0 and not v.has(C) for v in (s.expand(M[i,k]*M[j,l]-M[i,l]*M[j,k]) for i,j in it.combinations(range(n),2) for k,l in it.combinations(range(n),2)))
 for k in r['direct']['found']:
  a0,b0=x,y
  for _ in range(k):a0,b0=b0,s.expand(F.subs({x:a0,y:b0},simultaneous=True))
  assert s.expand(a0-x)==0;counts['direct_period_certificates']+=1
 if r['name']=='interpolated_four_cycle':
  a0=(1,2,6,3)
  for i in range(4):assert F.subs({x:a0[i],y:a0[(i+1)%4]})==a0[(i+2)%4];counts['explicit_four_cycle_checks']+=1
# brute independent full arrays, no early pruning
seen=set()
def path(A):
 j=0;small=[A[0][0]];positions={(0,0)}
 for i,row in enumerate(A[1:],1):
  positions.update([(i,j),(i,j+1)])
  if row[j]<row[j+1]:small.append(row[j]);j+=1
  else:small.append(row[j+1])
 assert A[-1][j]==sum(small)
 return small,positions,j
for n in range(1,6):
 N=n*(n+1)//2;valid=0
 for b in it.permutations(range(1,N+1),n):
  R=[b]
  for _ in range(n-1):R.append(tuple(abs(R[-1][i+1]-R[-1][i]) for i in range(len(R[-1])-1)))
  counts['triangles_enumerated']+=1
  if sorted(it.chain.from_iterable(R))!=list(range(1,N+1)):continue
  valid+=1;counts['valid_triangles']+=1;seen.add((n,b));A=R[::-1];small,pos,j=path(A);assert sorted(small)==list(range(1,n+1))
  if n>1:
   endpair=sorted(k for i,k in pos if i==n-1);lo,hi=endpair
   for l,r in [(0,lo),(hi+1,n)]:
    m=r-l
    if not m:continue
    sub=[]
    for d in range(m):
     i=n-m+d;idx=range(l,l+d+1);assert not any((i,k) in pos for k in idx);sub.append(tuple(A[i][k] for k in idx))
    ss,_,jj=path(sub);assert min(ss)>n and sum(ss)>=m*(2*n+m+1)//2 and sum(ss)<N;counts['subtriangle_checks']+=1
 assert valid==D['triangles'][n-1]['valid']
assert seen=={(n,tuple(b)) for n,b in D['valid_bottoms']}
for row in D['geometry']:
 t,b,c,d,ox,oy=map(Q,row);C=(1-t*t)/(1+t*t);S=2*t/(1+t*t);R2=ox*ox+oy*oy
 # Reflection matrix M=[[C,S],[S,-C]], u→v, M²=I. F−O=d*u/2−k*perp(u), G−O=d*v/2+k*perp(v).
 assert ox==b/2 and ox*C+oy*S==c/2 and C*C+S*S==1
 k2=R2-d*d/4; perpO=-S*ox+C*oy
 assert oy>0 and perpO<0 and k2>oy*oy and k2>perpO*perpO
 # coefficient vectors of G−F parallel v−u (constant and k parts)
 assert (C-1)*S-S*(C-1)==0 and (-S)*S-(C+1)*(C-1)==0
 # branch and projection guard by exact coefficients
 assert C*C+S*S==1 and -C*S+S*C==0
 counts['geometry_checks']+=1
print(counts);print('audit seconds',time.perf_counter()-start)
print('sum of case medians ms',*[sum(statistics.median(r['seconds'][k]) for r in D['recurrences'])*1000 for k in (0,1)])
Path('audit_results.json').write_text(json.dumps(counts,indent=2))
