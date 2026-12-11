"""Independent certificate verification; no call to the experiment's decision routines."""
import json, pathlib, itertools, time, math
import sympy as s
from sympy.abc import x
from sympy.combinatorics.galois import S5TransitiveSubgroups,S6TransitiveSubgroups
P=json.load(open('protocol.json'));R=json.load(open('results.json'));refs=json.load(open('references.json'));start=time.perf_counter(); counts={}
def bump(k,n=1):counts[k]=counts.get(k,0)+n
# Independent rational-primitive ansatz: numerator over gcd(q,q') plus integrated polynomial part.
intrefs={}
for c in P['integrals']:
 f=s.sympify(c['expr'],locals={'x':x});p,q=map(lambda v:s.Poly(v,x,domain='QQ'),f.as_numer_denom());poly,p=p.div(q);g=q.gcd(q.diff());m=g.degree();v=s.symbols(f'c0:{m}');u=sum((v[i]*x**i for i in range(m)),s.S.Zero)
 expr=s.cancel(s.diff(u/g.as_expr(),x)-p.as_expr()/q.as_expr());num=expr.as_numer_denom()[0]
 eq=s.Poly(num,x).all_coeffs();sol=s.linsolve(eq,v) if v else (None if num else True);valid=(sol!=s.EmptySet) if v else bool(sol);intrefs[c['id']]=(f,valid);bump('independent_rational_status')
for r in R['rows']:
 if r['family']!='integrals':continue
 f,valid=intrefs[r['id']];F=s.sympify(r['primitive'],locals={'x':x});assert r['rational']==valid,(r,valid)
 assert s.cancel(s.diff(F,x)-f,extension=True)==0,(r,s.diff(F,x)-f);bump('primitive_derivatives')
 if 'remainder'in r:
  A=s.sympify(r['rational_part'],locals={'x':x});h=s.sympify(r['remainder'],locals={'x':x});a,b=map(lambda v:s.Poly(v,x,domain='QQ'),h.as_numer_denom());assert s.cancel(s.diff(A,x)+h-f)==0;assert b.gcd(b.diff()).degree()==0 and (h==0 or a.degree()<b.degree());assert (h==0)==valid;bump('hermite_certificates')
# Pure Python permutation closure and derived groups.
def mul(a,b):return tuple(a[b[i]] for i in range(len(a)))
def inv(a):return tuple(a.index(i) for i in range(len(a)))
def closure(gens,n):
 e=tuple(range(n));seen={e};stack=[e]
 while stack:
  a=stack.pop()
  for g in gens:
   z=mul(a,g)
   if z not in seen:seen.add(z);stack.append(z)
 return seen
def typ(a):
 unseen=set(range(len(a)));ls=[]
 while unseen:
  i=min(unseen);m=0
  while i in unseen:unseen.remove(i);m+=1;i=a[i]
  ls.append(m)
 return tuple(sorted(ls))
def solvable(group,n):
 e=tuple(range(n));steps=[len(group)]
 while len(group)>1:
  inverses={a:inv(a) for a in group};gens=[];H={e}
  for a in sorted(group):
   for b in sorted(group):
    c=mul(mul(mul(a,b),inverses[a]),inverses[b])
    if c not in H:gens.append(c);H=closure(gens,n)
    if len(H)==len(group):return False,steps+[len(H)]
  group=H;steps.append(len(H))
 return True,steps
catalog={};derived={}
for n,Enum in [(5,S5TransitiveSubgroups),(6,S6TransitiveSubgroups)]:
 catalog[n]={}
 for name in Enum:
  g=name.get_perm_group();gens=[tuple(v(i) for i in range(n)) for v in g.generators];G=closure(gens,n);types={typ(a) for a in G};ev=all((n-len(t))%2==0 for t in types);sl,steps=solvable(G,n);C=R['catalogue'][str(n)][name.name];assert len(G)==C['order'] and types==set(map(tuple,C['types'])) and ev==C['even'] and sl==C['solvable'];catalog[n][name.name]=(types,ev,sl);derived[f'{n}:{name.name}']=steps;bump('group_catalogue_entries');bump('group_elements',len(G))
# Independent finite-field arithmetic, polynomial lists low degree first.
def trim(a,p):
 a=[v%p for v in a]
 while a and a[-1]==0:a.pop()
 return a
def sub(a,b,p):return trim([(a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0) for i in range(max(len(a),len(b)))],p)
def pmul(a,b,p):
 if not a or not b:return []
 v=[0]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):v[i+j]=(v[i+j]+x*y)%p
 return trim(v,p)
def rem(a,b,p):
 a=trim(a,p);b=trim(b,p);assert b
 while len(a)>=len(b):
  d=len(a)-len(b);k=a[-1]*pow(b[-1],-1,p)%p;a=sub(a,[0]*d+[k*t for t in b],p)
 return a
def gcd(a,b,p):
 while b:a,b=b,rem(a,b,p)
 return [v*pow(a[-1],-1,p)%p for v in a] if a else []
def power(a,e,b,p):
 v=[1]
 while e:
  if e&1:v=rem(pmul(v,a,p),b,p)
  a=rem(pmul(a,a,p),b,p);e//=2
 return v
def irreducible(a,p):
 d=len(a)-1;xx=rem([0,1],a,p);z=xx
 for k in range(1,d+1):
  z=power(z,p,a,p)
  if k<=d//2 and len(gcd(a,sub(z,xx,p),p))!=1:return False
 return z==xx
cases={c['id']:c for c in P['galois']}
for r in R['rows']:
 if r['family']!='galois':continue
 ref=refs[r['id']];assert r['solvable']==ref['solvable'];bump('radical_decisions')
 if 'group'in r:assert r['group']==ref['group'];bump('published_group_label_matches')
 if r['method']=='direct':continue
 coeff=cases[r['id']]['coeffs'];n=len(coeff)-1;C=catalog[n];cand=set(C)
 if r['even'] is not None:
  assert r['even']==ref['even'];cand={g for g in cand if C[g][1]==r['even']};bump('discriminant_checks')
 for t in r['trace']:
  p=t['p'];a=trim(coeff[::-1],p);d=trim([i*a[i] for i in range(1,len(a))],p);good=len(gcd(a,d,p))==1
  assert good!=t.get('bad',False);bump('prime_checks')
  if not good:continue
  prod=[t['unit']%p];degrees=[]
  for f,m in t['factors']:
   b=trim(f[::-1],p);assert m==1 and irreducible(b,p);prod=pmul(prod,b,p);degrees.append(len(b)-1);bump('irreducible_modular_factors')
  assert prod==a and tuple(sorted(degrees))==tuple(t['type']);cand={g for g in cand if tuple(t['type']) in C[g][0]};assert cand==set(t['candidates']) and ref['group'] in cand;bump('candidate_updates')
 assert cand==set(r['candidates']);labels={C[g][2] for g in cand}
 if r['path']=='diagnostic':assert labels=={r['solvable']};bump('diagnostic_certificates')
 else:assert len(labels)>1;bump('inconclusive_certificates')
# Exploratory: minimal cycle-type positive certificates in full catalogue and in recorded traces.
# No probabilities or costs; use subset enumeration only over at most 11 distinct types.
mins=[];full=[]
def min_cert(types,C,ev=None):
 types=sorted(set(types));bad=[v[0] for v in C.values() if v[2] and (ev is None or v[1]==ev)]
 for k in range(len(types)+1):
  for S in itertools.combinations(types,k):
   if all(not set(S)<=b for b in bad):return S
 return None
for n,C in catalog.items():
 for g,(types,ev,sl) in C.items():
  for flag in (None,ev):
   cert=min_cert(types,C,flag);assert (cert is None)==sl;full.append({'degree':n,'group':g,'even_filter':flag,'minimal_types':cert});bump('full_catalogue_minimum_checks')
for r in R['rows']:
 if r['family']=='galois' and r['path']=='diagnostic' and r['rep']==0:
  n=len(cases[r['id']]['coeffs'])-1;S=min_cert([tuple(t['type']) for t in r['trace'] if 'type'in t],catalog[n],r['even']);assert S is not None;mins.append({'id':r['id'],'method':r['method'],'tested_primes':len(r['trace']),'minimum_types':S})
result={'counts':counts,'derived_series_sizes':derived,'minimal_observed_certificates':mins,'full_catalogue_minima':full,'seconds':time.perf_counter()-start};pathlib.Path('audit_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
