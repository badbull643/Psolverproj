"""Same-author inputs written after source and strategy library freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];co='v193_fresh'
specs=[
('Two affine congruences, clipping and seventh-degree weighted total','total(i,integers(-1000000000000,9000000000000),i**7+3*i**4-7*i,(7*i+3)%101==42 and (5*i-4)%97==13 and i<8000000000000)',{}),
('Overlapping residue classes with quintic weights','total(i,integers(-10000000,50000000),i**5+7,(i%23==5 or i%29==13) and i<=44000000)',{}),
('Count union of two residue classes excluding a point, and clipped interval','count(i,integers(-10000000000,20000000000),(i%11==3 or i%17==4) and i!=875 and i>=-8000000000)',{}),
('Nested independently guarded polynomial totals','total(u,integers(-9000000,7000000),total(v,integers(-6000000,5000000),(u+v)**4+2*u*v,v%13==7 and v<=4000000),u%17==2 and u>=-4000000)',{}),
('Nested sum with an inner union of residues','total(u,integers(1,1000000),total(v,integers(-300000,400000),u**2*v**2+u*v+1,v%7==3 or v%11==4),u%5==2)',{}),
('Conjunction of existence and universal range statements','exists(i,integers(-1000000000,1000000000),(3*i-1)%37==8 and i%41==6 and i>700000000) and forall(j,integers(-1000000000,1000000000),j>=-1000000000 and j<=1000000000)',{}),
('Universal coverage by three residue classes','forall(i,integers(-1000000000,1000000000),i%3==0 or i%3==1 or i%3==2)',{}),
('A single excluded witness in a huge interval','forall(i,integers(-10000000000,10000000000),i!=123456789)',{}),
('Incompatible non-coprime affine congruences','exists(i,integers(-1000000000000,1000000000000),i%12==5 and (3*i+2)%18==4)',{}),
('Negative coefficients, non-coprime residues and a point exclusion','total(i,integers(-2000000000,3000000000),i**4-3*i**2+5,(-6*i+5)%42==11 and (4*i+1)%20==13 and i!=-8)',{}),
('Parameterized affine congruence, interval and cubic total','total(i,integers(-N,N),i**3+2*i,(A*i+B)%M==R and i<=H)',{'N':900000000,'A':-7,'B':3,'M':53,'R':19,'H':800000000}),
('Affine equality and incompatible interval comparison','count(i,integers(-10000000000,10000000000),4*i-9==15 and -3*i<=-22)',{}),
('Count permutations of 0..8 avoiding adjacent differences 1 and 4','count(q,permutations(integers(0,8)),forall(i,integers(0,7),abs(q[i]-q[i+1])!=1 and abs(q[i]-q[i+1])!=4))',{}),
('Max weighted subset of 1..16 with no two at distance 2 or 5','maximum(q,subsets(integers(1,16)),total(i,q,1+i%7,True),forall(u,q,forall(v,q,abs(u-v)!=2 and abs(u-v)!=5)))',{}),
('Count integer pairs on an ellipse with an extra restriction','count(q,tuples(integers(-200,200),integers(-200,200)),q[0]**2+3*q[1]**2==1092 and q[0]+q[1]>=0)',{}),
('Linear objective over a disk','maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+2*q[1],q[0]**2+q[1]**2<=5)',{})
]
jobs=E.read(ROOT/'cases/jobs.json')
for j in jobs:j['modes']=['baseline','strategy_learned']
for k,(statement,term,params) in enumerate(specs,1):
 i=f'{k:02}';path=f'cases/{co}/{i}.json';(ROOT/path).parent.mkdir(parents=True,exist_ok=True)
 E.dump(ROOT/path,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term)))
 jobs.append(dict(cohort=co,id=i,input=path,statement=statement,expected=None,cap=300000,modes=['baseline','strategy_empty','strategy_learned'],training_overlap=False,control=k>=13))
E.dump(ROOT/'cases/jobs.json',jobs)
