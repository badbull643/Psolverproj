import sympy as s,time,json,statistics
from pathlib import Path
x,y=s.symbols('x y');data=json.loads(Path('results.json').read_text());
def pivot(F):
 p=s.Poly(F,x,y)
 if p.total_degree()==0:return {'status':'constant'}
 n=max(p.degree(x),p.degree(y));i=next((i for i in range(1,n+1) if p.coeff_monomial(x**i*y**i)!=0),None)
 if i is None:return {'status':'not_separable'}
 lam=p.coeff_monomial(x**i*y**i);h=s.expand(sum(p.coeff_monomial(x**j*y**i)*x**j/lam for j in range(n+1)));c=p.coeff_monomial(1)-lam*h.subs(x,0)**2
 if s.expand(F-c-lam*h*h.subs(x,y))!=0:return {'status':'not_separable'}
 d=s.Poly(s.diff(h,x),x);terms=d.terms();mon=d.as_expr()!=0 and all(m[0]%2==0 for m,v in terms) and (all(v>0 for m,v in terms) or all(v<0 for m,v in terms))
 return dict(status='period3' if mon else 'monotonicity_unresolved',h=str(h),c=str(c),lam=str(lam))
results=[]
for r in data['recurrences']:
 F=s.sympify(r['F']);t=[]
 for _ in range(3):
  start=time.perf_counter();p=pivot(F);t.append(time.perf_counter()-start)
 old=r['result']['status'];assert p['status']==(old if old in ('period3','monotonicity_unresolved','constant') else 'not_separable')
 if 'h'in p:assert s.expand(F-s.sympify(p['c'])-s.sympify(p['lam'])*s.sympify(p['h'])*s.sympify(p['h']).subs(x,y))==0
 results.append(dict(name=r['name'],result=p,seconds=t))
h=x**3+x**2+x;F=h*h.subs(x,y)+1;r=pivot(F);assert r['status']=='monotonicity_unresolved';assert s.expand(s.diff(h,x)-3*(x+s.Rational(1,3))**2-s.Rational(2,3))==0
print('matched cases',len(results),'pivot total median ms',sum(statistics.median(r['seconds']) for r in results)*1000,'extra derivative verified',s.diff(h,x))
Path('followup_results.json').write_text(json.dumps(dict(cases=results,extra_control={'F':str(F),'result':r,'derivative':'3*(x+1/3)^2+2/3'}),indent=2))
