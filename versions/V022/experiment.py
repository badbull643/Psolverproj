import itertools as it, json, time, pathlib, random, statistics
from math import factorial
from sympy import Poly, symbols, prod, ZZ
from sympy.polys.rings import ring
from sympy.polys.numberfields.galois_resolvents import get_resolvent_by_lookup
from sympy.core.cache import clear_cache
P=pathlib.Path(__file__).parent
p=json.loads((P/'protocol.json').read_text())
def comp(a,b):return tuple(a[i] for i in b)
def closure(n,gens):
 e=tuple(range(n)); H={e}; todo=[e]
 while todo:
  a=todo.pop()
  for b in gens:
   q=comp(a,b)
   if q not in H:H.add(q);todo.append(q)
 return H
def act(g,e):
 r=[0]*len(e)
 for i,j in enumerate(g):r[j]=e[i]
 return tuple(r)
def parts(d,n,lo=0):
 if n==0:
  if d==0:yield ()
  return
 for a in range(lo,d//n+1):
  for b in parts(d-a,n-1,a):yield (a,)+b
def stab(O,groups,known):
 rep=min(O)
 return {g for g in groups if g in known or (act(g,rep) in O and all(act(g,e) in O for e in O))}
def discover(n,H):
 start=time.perf_counter(); G=set(it.permutations(range(n))); current=G.copy(); profiles=[]; selected=[]; single=None; first=None
 for d in range(n*(n-1)//2+1):
  if current==H:break
  before=len(current); num_H=num_G=0; splits=0; checks=0
  for pattern in parts(d,n):
   num_G+=1; rem=set(it.permutations(pattern)); orbits=[]
   while rem:
    e=min(rem); O={act(h,e) for h in H}; rem-=O; orbits.append(O)
   num_H+=len(orbits)
   if len(orbits)==1:continue
   splits+=1
   for O in orbits:
    if first is None:first=d
    new=stab(O,current,H); checks+=len(current)-len(H)
    if len(new)<len(current):
     selected.append(dict(degree=d,orbit=sorted(O),old=len(current),new=len(new)))
     current=new
    if single is None and current==H:
     if stab(O,G,H)==H:single=sorted(O)
  profiles.append(dict(degree=d,H_orbits=num_H,S_orbits=num_G,split_patterns=splits,before=before,after=len(current),candidate_permutation_checks=checks))
 assert current==H
 return dict(order=len(H),first_distinction=first,degree=profiles[-1]['degree'] if profiles else 0,profiles=profiles,selected=selected,single=single,ms=(time.perf_counter()-start)*1000)
def universal(orbit):
 n=len(orbit[0]); R,*X=ring(','.join('r'+str(i) for i in range(n)),ZZ)
 all_orbits=sorted({tuple(sorted(act(g,e) for e in orbit)) for g in it.permutations(range(n))})
 forms=[R.from_dict({e:1 for e in O}) for O in all_orbits]
 coeffs=[R.one]
 for f in forms:
  new=[R.zero]*(len(coeffs)+1)
  for i,c in enumerate(coeffs):new[i]+=c;new[i+1]-=c*f
  coeffs=new
 result=[]
 for c in coeffs:
  B,rem,_=c.symmetrize();assert not rem
  result.append([[list(e),int(a)] for e,a in sorted(B.items())])
 return result,all_orbits,[len(c) for c in coeffs]
def evaluate(univ,coeffs):
 e=[(-1)**i*c for i,c in enumerate(coeffs) if i>0]
 return [sum(a*int(prod(v**k for v,k in zip(e,powers))) for powers,a in c) for c in univ]
def resolve(coeffs,univ,method):
 start=time.perf_counter_ns(); x=symbols('x'); f=Poly.from_list(coeffs,x,domain=ZZ); assert f.degree()==5 and f.is_irreducible
 rec={}
 if method=='direct':
  g,_=f.galois_group(); answer=bool(g.is_solvable);rec['group_order']=int(g.order())
 else:
  co=evaluate(univ,coeffs) if method=='discovered' else list(map(int,get_resolvent_by_lookup(f,1)))
  R=Poly.from_list(co,x,domain=ZZ); sq=R.gcd(R.diff()).degree()==0
  roots=R.ground_roots();rec.update(resolvent=co,squarefree=sq,rational_roots=[str(z) for z in roots],fallback=not sq)
  if sq:answer=bool(roots)
  else:
   g,_=f.galois_group();answer=bool(g.is_solvable);rec['group_order']=int(g.order())
 rec.update(answer=answer,ms=(time.perf_counter_ns()-start)/1e6);return rec
def main():
 t=time.perf_counter(); groups=[]
 for item in p['groups']:
  n=item['n'];H=closure(n,item['generators']); rec=discover(n,H);groups.append(dict(id=item['id'],**rec));print(item['id'],rec['order'],rec['first_distinction'],rec['degree'],round(rec['ms'],2),flush=True)
 c=tuple((i+1)%5 for i in range(5)); C=closure(5,[c]); G=set(it.permutations(range(5)))
 H={g for g in G if any(comp(g,c)==comp(k,g) for k in C)}
 assert len(H)==20
 d=discover(5,H);O=d['single'];assert O is not None and d['degree']==4
 t0=time.perf_counter(); univ,orbits,expanded=universal(O);setup=(time.perf_counter()-t0)*1000
 print('universal setup ms',setup,'coeff counts',list(map(len,univ)),flush=True)
 rows=[]; rng=random.Random(p['seed']); methods=['direct','discovered','library']
 for r in range(p['repetitions']):
  tasks=list(it.product(p['quintics'],methods));rng.shuffle(tasks)
  for f,method in tasks:
   clear_cache(); rec=resolve(f['coeffs'],univ,method);rows.append(dict(rep=r,id=f['id'],method=method,**rec))
 out=dict(groups=groups,normalizer=dict(generators=[list(c)],members=sorted(H),discovery=d),universal_coefficients=univ,formal_orbits=orbits,expanded_counts=expanded,setup_ms=setup,rows=rows,elapsed_s=time.perf_counter()-t)
 (P/'results.json').write_text(json.dumps(out,indent=2)+'\n')
 for m in methods:
  rr=[z for z in rows if z['method']==m];print(m,'sum medians ms',sum(statistics.median(z['ms'] for z in rr if z['id']==f['id']) for f in p['quintics']), 'fallback',sum(z.get('fallback',False) for z in rr),flush=True)
 print('elapsed',out['elapsed_s'])
if __name__=='__main__':main()
