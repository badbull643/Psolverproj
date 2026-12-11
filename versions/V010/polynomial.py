"""Exact rational linear closure in sparse polynomial coordinates; SymPy is the algebra backend."""
import json,time,collections
from pathlib import Path
import sympy as sp
P=json.loads(Path('protocol.json').read_text());x,y=sp.symbols('x y');D=P['polynomial_degree_cap']
def poly(e):return sp.Poly(e,x,y,domain=sp.QQ)
def pull(p,m):return poly(p.as_expr().subs({x:m[0],y:m[1]},simultaneous=True))
def encode(p):return [[list(k),str(v)] for k,v in p.terms() if v]
def main():
 result=[]
 for c in P['polynomial_cases']:
  t=time.perf_counter_ns();maps=[list(map(sp.sympify,m)) for m in c['maps']];seeds=list(map(poly,c['queries']));basis={};queue=collections.deque();derived=[];stats={'pulls':0,'reductions':0,'term_visits':0};status='closed';cap_poly=None
  def insert(p,source):
   original=p; coeff={};stats['term_visits']+=len(p.terms())
   # preserve original derivation while echelon form may be a linear combination
   while not p.is_zero:
    k,v=p.terms()[0]
    if k not in basis:
     p=poly(p.as_expr()/v);basis[k]=p;queue.append(p);derived.append({'basis':encode(p),'source':source,'candidate':encode(original),'reductions':{str(i):str(a) for i,a in coeff.items()},'scale':str(v)});return
    coeff[k]=v;stats['reductions']+=1;stats['term_visits']+=len(basis[k].terms());p=p-basis[k].mul_ground(v)
  for j,q in enumerate(seeds):insert(q,['query',j])
  while queue and status=='closed':
   p=queue.popleft();idx=next(i for i,v in enumerate(derived) if v['basis']==encode(p))
   for j,m in enumerate(maps):
    z=pull(p,m);stats['pulls']+=1
    if z.total_degree()>D:status='degree_cap';cap_poly=encode(z);break
    insert(z,['pull',idx,j])
  wall=time.perf_counter_ns()-t
  rec={'name':c['name'],'status':status,'dimension':len(basis),'monomial_support':len(set(k for p in basis.values() for k,v in p.terms() if v)),'basis':[encode(p) for p in basis.values()],'derivations':derived,'first_over_cap':cap_poly,'stats':stats,'discovery_ns':wall,'max_coefficient_bits':max(max(abs(int(v.p)).bit_length(),int(v.q).bit_length()) for p in basis.values() for k,v in p.terms() if v)}
  # independent dense coefficient rank check, including all seeds and all pullbacks
  t=time.perf_counter_ns();B=list(basis.values());allp=B+seeds+[pull(p,m) for p in B for m in maps];mons=sorted(set(k for p in allp for k,v in p.terms() if v));rows=lambda ps:sp.Matrix([[p.coeff_monomial(k) for k in mons] for p in ps]);rankB=rows(B).rank();rankAll=rows(allp).rank();assert rankB==len(B);assert status!='closed' or rankB==rankAll;rec.update(audit_rank=rankB,audit_extended_rank=rankAll,audit_ns=time.perf_counter_ns()-t)
  print(c['name'],status,len(B),rec['monomial_support'],rankAll,flush=True);result.append(rec)
 Path('polynomial_results.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
