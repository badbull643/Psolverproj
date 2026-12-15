"""Post-source-freeze literal definitions; no solver outputs consulted."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
co='v190_fresh'
specs=[
('Repeated large modular subquery under a root conjunction.',
 '(count(x,integers(1,1000000000),x%17==3)==58823530) and (count(x,integers(1,1000000000),x%17==3)>50000000)'),
('Count ordered triples with two coupled residue demands and a separate quartic congruence fibre.',
 'count(q,tuples(integers(1,50000),integers(1,50000),integers(-100000000,100000000)),(q[0]+q[1])%31==0 and q[0]*q[1]%7==0 and q[2]**4<=10000000000000000 and q[2]%11==2)'),
('Sum x squared plus y cubed on independent modular and quartic-constrained integer carriers.',
 'total(q,tuples(integers(1,1000000),integers(-10000,10000)),q[0]**2+q[1]**3,q[0]%29==4 and q[1]**4<=100000000 and q[1]%7==3)'),
('Maximum nonnegative weight on a 140-vertex forbidden-distance set.',
 'maximum(q,subsets(integers(0,139)),total(i,q,1+i%7,True),forall(u,q,forall(v,q,u==v or abs(u-v)!=1 and abs(u-v)!=4 and abs(u-v)!=6)))'),
('Maximum weight of a subset with pair and three-way local forbidden relations.',
 'maximum(q,subsets(integers(1,66)),total(i,q,1+i%4,True),forall(u,q,forall(v,q,forall(w,q,abs(u-v)!=4 and not (u+1==v and v+2==w)))))'),
('Count permutations with position-specific endpoint guards and adjacent difference at least three.',
 'count(q,permutations(integers(0,11)),q[0]%2==0 and q[11]>=6 and forall(i,integers(0,10),abs(q[i]-q[i+1])>=3))'),
('Maximum twice the vertical coordinate over two radius-five disks separated by six.',
 'maximum(q,tuples(reals(-10,10),reals(-10,10)),2*q[1],q[0]**2+q[1]**2<=25 and (q[0]-6)**2+q[1]**2<=25)'),
('Maximum x+y over intersecting convex quadratics with unequal Hessians.',
 'maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+q[1],q[0]**2+q[1]**2<=25 and (q[0]-4)**2+2*q[1]**2<=20)'),
('Find minimum number of bins of capacity four for fifteen distinguishable items.',
 'minimum(m,integers(1,14),m,exists(q,functions(integers(1,15),integers(1,m)),forall(i,integers(1,m),count(j,integers(1,15),q[j]==i)<=4)))'),
('Count labeled cyclic permutations satisfying adjacent separation.',
 'count(q,permutations(integers(0,9)),forall(i,integers(0,8),abs(q[i]-q[i+1])>=3) and abs(q[0]-q[9])>=3)'),
]
# Prespecified nine V189-unresolved inherited general cases.
ablate={('regression_exposed','C5'),('regression_exposed','D5'),('regression_fresh','C4'),('regression_fresh','D3'),('regression_fresh','H2'),('regression_fresh','S3'),('v189_breadth','11'),('v189_breadth','14'),('v189_breadth','16')}
jobs=E.read(ROOT.parent/'v189_development/cases/jobs.json')
for j in jobs:
 j['modes']=['compatibility'] if j['cohort']=='new_design' else ['baseline','agenda']+(['no_reuse'] if (j['cohort'],j['id']) in ablate else [])
for k,(statement,term) in enumerate(specs,1):
 i=f'{k:02}';path=f'cases/{co}/{i}.json';(ROOT/path).parent.mkdir(parents=True,exist_ok=True)
 E.dump(ROOT/path,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term)))
 jobs.append(dict(cohort=co,id=i,input=path,statement=statement,expected=None,cap=300000,modes=['baseline','agenda','no_reuse'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
