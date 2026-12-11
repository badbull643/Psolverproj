import itertools as it, math, time, random, json, pathlib, statistics
from sympy import Matrix, ZZ
from sympy.polys.matrices import DomainMatrix
P=pathlib.Path(__file__).parent
def sign(perm):return (-1)**sum(perm[i]>perm[j] for i in range(len(perm)) for j in range(i+1,len(perm)))
def discover(d,p):
 t=time.perf_counter_ns();n=d+1; candidates=0; rejected=0; surviving=set(); degrees=[]
 for k in range(d+1):
  ss=set();ct=0;rej=0
  for inds in it.combinations_with_replacement(range(n*p),k):
   e=[0]*(n*p)
   for i in inds:e[i]+=1
   rows=tuple(tuple(e[i*p:(i+1)*p]) for i in range(n));ct+=1
   if len(set(rows))<n:rej+=1;continue
   ss.add(tuple(sorted(rows)))
  degrees.append(dict(degree=k,monomials=ct,rejected=rej,orbits=len(ss)));candidates+=ct;rejected+=rej;surviving|=ss
 fs=[]
 for rows in sorted(surviving):
  terms=[]
  for perm in it.permutations(range(n)):
   v=tuple(j for row in perm for j,e in enumerate(rows[row],start=perm.index(row)*p) for _ in range(e))
   terms.append([list(v),sign(perm)])
  # coordinate support as a label for audit only
  cols=[j for j in range(p) if any(row[j] for row in rows)]
  fs.append(dict(columns=cols,terms=terms))
 return dict(d=d,p=p,degrees=degrees,features=fs,monomials=candidates,rejected=rejected,setup_ms=(time.perf_counter_ns()-t)/1e6)
def features(fs,pts):
 flat=list(it.chain.from_iterable(pts));return [sum(s*math.prod(flat[i] for i in v) for v,s in f['terms']) for f in fs]
def direct(pts):
 A=[[a-b for a,b in zip(x,pts[0])] for x in pts[1:]]
 return DomainMatrix.from_list(A,ZZ).rank()==len(A)
def main():
 rng=random.Random(220220);records=[];start=time.perf_counter()
 for d in range(1,5):
  for p in range(d,d+3):
   z=discover(d,p); pts=[]
   for k in range(40):
    a=[[rng.randint(-4,4) for _ in range(p)] for _ in range(d+1)]
    if k>=20:a[-1]=a[0][:] if d==1 else [2*x-y for x,y in zip(a[0],a[1])]
    pts.append(a)
   runs=[];values=[features(z['features'],a) for a in pts]
   for rep in range(3):
    order=['features','rank'] if rep%2==0 else ['rank','features']
    for m in order:
     t=time.perf_counter_ns();ans=[any(features(z['features'],a)) if m=='features' else direct(a) for a in pts];ms=(time.perf_counter_ns()-t)/1e6
     runs.append(dict(rep=rep,method=m,answers=ans,ms=ms))
   z.update(points=pts,values=values,runs=runs);records.append(z)
   print(d,p,len(z['features']),z['monomials'],round(z['setup_ms'],3),flush=True)
 out=dict(records=records,elapsed_s=time.perf_counter()-start)
 (P/'geometry_results.json').write_text(json.dumps(out,indent=2)+'\n')
 for m in ['features','rank']:print(m,'sum medians ms',sum(statistics.median(r['ms'] for r in z['runs'] if r['method']==m) for z in records))
 print('setup',sum(z['setup_ms'] for z in records),'total',out['elapsed_s'])
if __name__=='__main__':main()
