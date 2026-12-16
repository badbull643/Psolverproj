"""Literal evaluation tasks authored after source/training library freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];co='v191_fresh'
specs=[
('Count permutations of 0..17 with every adjacent difference at least three.','count(q,permutations(integers(0,17)),forall(i,integers(0,16),abs(q[i]-q[i+1])>=3))'),
('Count permutations of 0..16 avoiding adjacent absolute differences one and four.','count(q,permutations(integers(0,16)),forall(i,integers(0,15),abs(q[i]-q[i+1])!=1 and abs(q[i]-q[i+1])!=4))'),
('Count permutations of 0..15 avoiding adjacent absolute differences two and five.','count(q,permutations(integers(0,15)),forall(i,integers(0,14),abs(q[i]-q[i+1])!=2 and abs(q[i]-q[i+1])!=5))'),
('Count labeled cyclic permutations of 0..11 with separation at least three, including the closing edge.','count(q,permutations(integers(0,11)),forall(i,integers(0,10),abs(q[i]-q[i+1])>=3) and abs(q[0]-q[11])>=3)'),
('Count permutations of 0..13 with adjacent separation at least three, first value even and last at least eight.','count(q,permutations(integers(0,13)),q[0]%2==0 and q[13]>=8 and forall(i,integers(0,12),abs(q[i]-q[i+1])>=3))'),
('Maximum weighted subset of 1..95 avoiding pair gap four and triple offsets 0,2,5.','maximum(q,subsets(integers(1,95)),total(i,q,1+i%5,True),forall(u,q,forall(v,q,forall(w,q,abs(u-v)!=4 and not (u+2==v and v+3==w)))))'),
('Maximise weight 1+i%9 on 0..76, with at most one per residue modulo eleven and no pair at distance thirteen.','maximum(q,subsets(integers(0,76)),total(i,q,1+i%9,True),forall(u,q,forall(v,q,u==v or (u-v)%11!=0 and abs(u-v)!=13)))'),
('Maximise x+2y over two unequal convex quadratics.','maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+2*q[1],q[0]**2+q[1]**2<=13 and (q[0]-1)**2+3*q[1]**2<=28)'),
('Three-dimensional affine objective over two unequal ellipsoids.','maximum(q,tuples(reals(-8,8),reals(-8,8),reals(-8,8)),2*q[0]+12*q[1]+24*q[2],q[0]**2+q[1]**2+q[2]**2<=14 and (q[0]-1)**2+2*q[1]**2+3*q[2]**2<=35)'),
('Sum x squared plus twice y cubed over independent modular and quartic constraints.','total(q,tuples(integers(1,10000000),integers(-200,200)),q[0]**2+2*q[1]**3,q[0]%37==11 and q[1]**4<=100000000 and q[1]%9==4)'),
]
jobs=E.read(ROOT.parent/'v190_development/cases/jobs.json')
for j in jobs:j['modes']=['compatibility'] if j['cohort']=='new_design' else ['baseline','empty','learned']
for k,(statement,term) in enumerate(specs,1):
 i=f'{k:02}';path=f'cases/{co}/{i}.json';(ROOT/path).parent.mkdir(parents=True,exist_ok=True)
 E.dump(ROOT/path,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term)))
 jobs.append(dict(cohort=co,id=i,input=path,statement=statement,expected=None,cap=300000,modes=['baseline','empty','learned'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
