import itertools as it, math, json, pathlib, time
from fractions import Fraction
from sympy import ZZ
from sympy.polys.rings import ring
P=pathlib.Path(__file__).parent;rs=json.loads((P/'geometry_results.json').read_text())
start=time.perf_counter();counts=dict(families=0,exact_polynomial_identities=0,decisions=0,feature_values=0,indispensability_witnesses=0)
def det(A):
 if len(A)==1:return A[0][0]
 return sum((-1)**j*x*det([r[:j]+r[j+1:] for r in A[1:]]) for j,x in enumerate(A[0]))
def rank(A):
 a=[[Fraction(x) for x in row] for row in A];r=0
 for j in range(len(a[0])):
  piv=next((k for k in range(r,len(a)) if a[k][j]),None)
  if piv is None:continue
  a[r],a[piv]=a[piv],a[r];q=a[r][j];a[r]=[x/q for x in a[r]]
  for k in range(r+1,len(a)):
   q=a[k][j];a[k]=[x-q*y for x,y in zip(a[k],a[r])]
  r+=1
  if r==len(a):break
 return r
def diff(pts):return [[a-b for a,b in zip(x,pts[0])] for x in pts[1:]]
for z in rs['records']:
 d,p=z['d'],z['p'];counts['families']+=1
 R,*v=ring(','.join(f'x{i}' for i in range((d+1)*p)),ZZ);pts=[v[i*p:(i+1)*p] for i in range(d+1)];A=diff(pts)
 assert len(z['features'])==math.comb(p,d);assert {tuple(f['columns']) for f in z['features']}==set(it.combinations(range(p),d))
 assert z['monomials']==math.comb((d+1)*p+d,d)
 assert z['rejected']==z['monomials']-math.comb(p,d)*math.factorial(d+1)
 assert all(pf['orbits']==0 for pf in z['degrees'][:-1]); signs=[]
 for f in z['features']:
  e=sum((s*math.prod(v[i] for i in inds) for inds,s in f['terms']),R.zero)
  q=det([[r[j] for j in f['columns']] for r in A]);assert e==q or e==-q;signs.append(1 if e==q else -1);counts['exact_polynomial_identities']+=1
  a=[[0]*p for _ in range(d+1)]
  for i,j in enumerate(f['columns']):a[i+1][j]=1
  vals=[det([[r[j] for j in g['columns']] for r in diff(a)]) for g in z['features']]
  assert sum(x!=0 for x in vals)==1 and vals[z['features'].index(f)]!=0;counts['indispensability_witnesses']+=1
 for i,a in enumerate(z['points']):
  A=diff(a);truth=rank(A)==d
  vals=[s*det([[r[j] for j in f['columns']] for r in A]) for s,f in zip(signs,z['features'])]
  assert vals==z['values'][i];counts['feature_values']+=len(vals)
  for run in z['runs']:assert run['answers'][i]==truth;counts['decisions']+=1
counts['elapsed_s']=time.perf_counter()-start
(P/'geometry_audit_results.json').write_text(json.dumps(counts,indent=2)+'\n');print(counts)
