"""Independent replay: SymPy permutation groups, Burnside orbit counts, direct orbit partitions,
formal polynomial expansion rather than symmetric reduction, exact factorisation checks."""
import itertools as it, json, pathlib, time, math
from sympy import Poly, ZZ, symbols
from sympy.polys.rings import ring
from sympy.combinatorics import Permutation, PermutationGroup
from sympy.polys.numberfields.galois_resolvents import define_resolvents
P=pathlib.Path(__file__).parent
p=json.loads((P/'protocol.json').read_text());r=json.loads((P/'results.json').read_text());ref=json.loads((P/'references.json').read_text())
t=time.perf_counter()
def vectors(n,d):
 if n==1:
  yield (d,);return
 for i in range(d+1):
  for v in vectors(n-1,d-i):yield (i,)+v
def permute(v,g):return tuple(v[i] for i in g) # inverse convention; all group elements present
def cyclelens(g):
 seen=set();lens=[]
 for i in range(len(g)):
  if i in seen:continue
  j=i;k=0
  while j not in seen:seen.add(j);k+=1;j=g[j]
  lens.append(k)
 return lens
def fixed(d,lens):
 a=[1]+[0]*d
 for k in lens:
  for j in range(k,d+1):a[j]+=a[j-k]
 return a[d]
def burnside(d,G):
 a=sum(fixed(d,cyclelens(g)) for g in G);assert a%len(G)==0;return a//len(G)
def group(item):
 return {tuple(g.array_form) for g in PermutationGroup([Permutation(x) for x in item['generators']]).generate_schreier_sims()}
checks=dict(groups=0,degree_profiles=0,burnside_counts=0,selected_orbits=0,formal_coefficients=0,decisions=0,resolvent_factorizations=0,complement_checks=0)
for item,rec in zip(p['groups'],r['groups']):
 n=item['n'];G=set(it.permutations(range(n)));H=group(item);assert len(H)==rec['order'];current=G.copy();first=None
 for pf in rec['profiles']:
  d=pf['degree']; assert pf['before']==len(current)
  h,s=burnside(d,H),burnside(d,G);checks['burnside_counts']+=2
  assert h==pf['H_orbits'] and s==pf['S_orbits']
  if h>s:
   if first is None:first=d
   # independent partition by lexicographic canonical representative; only nonsymmetric orbits need tests
   rem=set(vectors(n,d)); splits=set()
   while rem:
    v=next(iter(rem)); O={permute(v,g) for g in H};rem-=O
    if len(O)==math.factorial(n)//math.prod(math.factorial(v.count(i)) for i in set(v)):continue
    splits.add(tuple(sorted(v)))
    current={g for g in current if g in H or all(permute(w,g) in O for w in O)}
   assert len(splits)==pf['split_patterns']
  assert len(current)==pf['after'];checks['degree_profiles']+=1
 assert current==H and first==rec['first_distinction'];assert rec['degree']==(rec['profiles'][-1]['degree'] if rec['profiles'] else 0)
 if rec['profiles']:assert rec['profiles'][-1]['before']>len(H)
 current=G.copy()
 for sel in rec['selected']:
  O=set(map(tuple,sel['orbit']));assert O=={permute(next(iter(O)),g) for g in H};assert len(current)==sel['old']
  current={g for g in current if all(permute(v,g) in O for v in O)};assert len(current)==sel['new'];checks['selected_orbits']+=1
 assert current==H;checks['groups']+=1
# Independent construction of affine normalizer and complement of established resolvent form
H={tuple((a*i+b)%5 for i in range(5)) for a in range(1,5) for b in range(5)}
assert H==set(map(tuple,r['normalizer']['members']))
O=set(map(tuple,r['normalizer']['discovery']['single'])); G=set(it.permutations(range(5)))
assert {g for g in G if all(permute(v,g) in O for v in O)}==H
assert all(burnside(d,H)==burnside(d,G) for d in range(4));assert burnside(4,H)==burnside(4,G)+1
# independent polynomial ring product in six variables, compared by expanding each symmetric coefficient
R,*X=ring('r0,r1,r2,r3,r4,T',ZZ);T=X.pop();es=[sum((math.prod(comb) for comb in it.combinations(X,k)),R.zero) for k in range(1,6)]
formal={tuple(sorted(permute(v,g) for v in O)) for g in G};assert formal=={tuple(map(tuple,o)) for o in r['formal_orbits']};assert len(formal)==6
forms=[R.from_dict({v+(0,):1 for v in o}) for o in formal]
actual=math.prod(T-f for f in forms)
recovered=R.zero
# Cache elementary-symmetric powers. Each coefficient is exactly expanded, no numerical sampling.
maxp=[max(powers[i] for c in r['universal_coefficients'] for powers,a in c) for i in range(5)]
ps=[[v**i for i in range(m+1)] for v,m in zip(es,maxp)]
for k,c in enumerate(r['universal_coefficients']):
 B=sum((a*math.prod(ps[i][j] for i,j in enumerate(powers)) for powers,a in c),R.zero)
 expected=R.from_dict({v[:-1]+(0,):a for v,a in actual.items() if v[-1]==6-k})
 assert B==expected;assert len(expected)==r['expanded_counts'][k];checks['formal_coefficients']+=1
 recovered+=B*T**(6-k)
assert actual==recovered
std,_,_=define_resolvents()[(5,1)]; stdO=set(std.keys());allmon=set(it.permutations((0,0,1,1,2)))
assert O.isdisjoint(stdO) and O|stdO==allmon
# exact specialised evaluation, factorisation and complement equivalence
x=symbols('x');rows=r['rows'];polys={f['id']:f['coeffs'] for f in p['quintics']}
for z in rows:
 assert z['answer']==ref[z['id']]['solvable'];checks['decisions']+=1
 if z['method']=='direct':continue
 pol=Poly.from_list(z['resolvent'],x,domain=ZZ); factors=pol.factor_list()[1]
 linear=[str(-f.nth(0)/f.nth(1)) for f,m in factors if f.degree()==1]
 assert set(linear)==set(z['rational_roots']);assert (all(m==1 for f,m in factors))==z['squarefree'];checks['resolvent_factorizations']+=1
 if not z['fallback']:assert bool(linear)==z['answer']
for f in p['quintics']:
 for rep in range(p['repetitions']):
  d=next(z for z in rows if z['id']==f['id'] and z['rep']==rep and z['method']=='discovered');s=next(z for z in rows if z['id']==f['id'] and z['rep']==rep and z['method']=='library')
  # sum of all 30 monomials symmetric, equals half sum of all six standard orbit forms (10 terms each => each appears twice).
  shift=-s['resolvent'][1]//2;assert -s['resolvent'][1]%2==0
  assert Poly.from_list(d['resolvent'],x)==Poly.from_list(s['resolvent'],x).compose(Poly(shift-x,x));checks['complement_checks']+=1
checks['elapsed_s']=time.perf_counter()-t
(P/'audit_results.json').write_text(json.dumps(checks,indent=2)+'\n');print(checks)
