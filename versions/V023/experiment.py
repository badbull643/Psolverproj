import sympy as s,itertools as it,json,time,math
from fractions import Fraction as Q
from pathlib import Path
x,y=s.symbols('x y'); c=s.Symbol('c')
h4=s.interpolate([(1,1),(2,6),(6,s.Rational(1,2)),(3,2)],x)
items=[]
for name,h,k,b in [('product',x,1,1),('negative_scale',x,-2,3),('zero_shift',x,1,0),('shifted_anchor',x+2,2,-3),('cubic',x**3+x,1,2),('decreasing',-x**3-2*x,1,0),('flat_derivative',x**3,1,1),('monotone_shift',x**3+2*x+4,3,5),('square',x**2,1,0),('interpolated_four_cycle',h4,1,0),('mixed_derivative',x**3-3*x,1,1)]:
 items.append((name,s.expand(k*h*h.subs(x,y)+b)))
items += [('nonseparable',x*y+x**2+y**2+1),('nonsymmetric',x*y+x+1),('linear_rotation',-x-y),('period_four',-x),('constant',s.Integer(2)),('shift',x+1),('square_second',y**2)]
def extract(F):
 p=s.Poly(F,x,y);n=max(p.degree(x),p.degree(y),1)+1
 M=s.Matrix(n,n,lambda i,j:p.coeff_monomial(x**i*y**j));M[0,0]-=c
 if p.total_degree()==0:return {'status':'constant','value':str(F)}
 if M!=M.T:return {'status':'nonsymmetric'}
 minors=[s.expand(M[i,k]*M[j,l]-M[i,l]*M[j,k]) for i,j in it.combinations(range(n),2) for k,l in it.combinations(range(n),2)]
 bad=next((m for m in minors if m!=0 and not m.has(c)),None)
 if bad is not None:return {'status':'rank_obstruction','minor':str(bad)}
 sol=s.solve([m for m in minors if m!=0],[c],dict=True)
 if not sol or c not in sol[0]:return {'status':'rank_unresolved'}
 cc=sol[0][c];N=M.subs(c,cc);idx=next((i for i in range(n) if N[i,i]!=0),None)
 if idx is None:return {'status':'rank_unresolved'}
 h=s.expand(sum(N[j,idx]/N[idx,idx]*x**j for j in range(n)));lam=N[idx,idx]
 assert s.expand(F-cc-lam*h*h.subs(x,y))==0
 dp=s.Poly(s.diff(h,x),x);terms=dp.terms();monotone=dp.as_expr()!=0 and all(i[0]%2==0 for i,v in terms) and (all(v>0 for i,v in terms) or all(v<0 for i,v in terms))
 return {'status':'period3' if monotone else 'monotonicity_unresolved','h':str(h),'c':str(cc),'lambda':str(lam),'derivative':str(dp.as_expr())}
def direct(F):
 a,b=x,y;out=[]
 for k in range(1,5):
  if s.expand(b-x)==0:out.append(k)
  if k==4:break
  if max(s.Poly(a,x,y).total_degree(),s.Poly(b,x,y).total_degree())*s.Poly(F,x,y).total_degree()>32:return {'found':out,'cap_after':k}
  a,b=b,s.expand(F.subs({x:a,y:b},simultaneous=True))
 return {'found':out}
res=[]
for name,F in items:
 times=[[],[]]
 for _ in range(3):
  t=time.perf_counter();r=extract(F);times[0].append(time.perf_counter()-t)
  t=time.perf_counter();d=direct(F);times[1].append(time.perf_counter()-t)
 res.append(dict(name=name,F=str(F),result=r,direct=d,seconds=times));print(name,r['status'],d,flush=True)
rows=[];valid=[]
for n in range(1,6):
 N=n*(n+1)//2;count=0;t=time.perf_counter()
 for bottom in it.permutations(range(1,N+1),n):
  a=bottom;seen=set(a);ok=True
  while len(a)>1:
   a=tuple(abs(u-v) for u,v in zip(a,a[1:]));ss=set(a)
   if 0 in ss or len(ss)!=len(a) or seen&ss:ok=False;break
   seen.update(ss)
  if ok:valid.append([n,list(bottom)]);count+=1
 rows.append(dict(n=n,total=math.perm(N,n),valid=count,seconds=time.perf_counter()-t));print('triangle',rows[-1],flush=True)
geom=[];t0=time.perf_counter()
for t in [Q(1,4),Q(1,3),Q(1,2),Q(2,3),Q(3,4)]:
 C=(1-t*t)/(1+t*t);S=2*t/(1+t*t)
 for b,c0 in it.product(range(2,10),repeat=2):
  if b<=c0*C or c0<=b*C:continue
  O=(Q(b,2),(Q(c0,2)-C*Q(b,2))/S)
  for d in [Q(1,3),Q(2,3),Q(1)]:
   assert O[0]==Q(b,2) and C*O[0]+S*O[1]==Q(c0,2)
   assert Q(b+d,2)-O[0]==Q(d,2) and Q(c0+d,2)-(C*O[0]+S*O[1])==Q(d,2)
   geom.append([str(v) for v in (t,b,c0,d,*O)])
print('geometry',len(geom),time.perf_counter()-t0,flush=True)
Path('results.json').write_text(json.dumps(dict(recurrences=res,triangles=rows,valid_bottoms=valid,geometry=geom,geometry_seconds=time.perf_counter()-t0),indent=2))
