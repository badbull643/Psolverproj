"""Literal held-out-by-author inputs, written after V187 source freeze."""
from pathlib import Path
import shutil
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v186_development'
jobs=[]
for j in E.read(OLD/'cases/jobs.json'):
 p=ROOT/j['input'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(OLD/j['input'],p)
 jobs.append(dict(j,modes=['compatibility'] if j['cohort']=='new_design' else ['plain','project','learned'],training_overlap=j['cohort']=='regression_exposed'))
new=[
('symbolic','Count x from 1 through 10^12 for which x squared plus 3x plus 2 is divisible by 101.','count(x,integers(1,1000000000000),(x*x+3*x+2)%101==0)'),
('symbolic','Count x from -10^10 through 10^10 with remainder 5 modulo 12 and square plus one remainder 10 modulo 25.','count(x,integers(-10000000000,10000000000),x%12==5 and (x*x+1)%25==10)'),
('symbolic','Count ordered pairs x,y each 1 through 250000 whose sum is divisible by 7 and product remainder 3 modulo 11.','count(q,tuples(integers(1,250000),integers(1,250000)),(q[0]+q[1])%7==0 and (q[0]*q[1])%11==3)'),
('symbolic','Find the smallest integer in [-10^12,10^12] whose remainders modulo 17 and 23 are 4 and 19 respectively.','minimum(x,integers(-1000000000000,1000000000000),x,x%17==4 and x%23==19)'),
('symbolic','Sum (x cubed+1) modulo 17 for x from -100000000 to 100000000 whenever x modulo 13 equals 2.','total(x,integers(-100000000,100000000),(x**3+1)%17,x%13==2)'),
('symbolic','Count distinct real roots of (x squared-3)(x squared-5)(x-1) in [-3,3].','count(x,reals(-3,3),(x*x-3)*(x*x-5)*(x-1)==0)'),
('symbolic','Maximise 9-(x squared-5) squared over real x in [-4,4] with x nonnegative.','maximum(x,reals(-4,4),9-(x*x-5)**2,x>=0)'),
('symbolic','Is it true for all real x,y in [-9,9] that x squared+y squared<=16 implies x+y<=6?','forall(q,tuples(reals(-9,9),reals(-9,9)),not(q[0]*q[0]+q[1]*q[1]<=16) or q[0]+q[1]<=6)'),
('breadth','Count ordered integer pairs x,y from 0 through 1500 with x+2y<=1200, 3x+y<=1600, and x+y divisible by 7.','count(q,tuples(integers(0,1500),integers(0,1500)),q[0]+2*q[1]<=1200 and 3*q[0]+q[1]<=1600 and (q[0]+q[1])%7==0)'),
('breadth','Count length-28 ternary strings with unequal neighbors and total digit sum 23.','count(q,sequences(integers(0,2),28),forall(i,integers(0,26),q[i]!=q[i+1]) and total(i,integers(0,27),q[i])==23)'),
('breadth','Maximise weight of a subset of 1..35, weight 1+i modulo 6, with no pair of selected elements at distance 2 or 6.','maximum(q,subsets(integers(1,35)),total(i,q,i%6+1),forall(i,q,forall(j,q,abs(i-j)!=2 and abs(i-j)!=6)))'),
('breadth','Count permutations of 0 through 9 with neighboring entries differing by at least 2.','count(q,permutations(integers(0,9)),forall(i,integers(0,8),abs(q[i]-q[i+1])>=2))'),
('breadth','Sum x*y for 1<=y<=x<=70 with x-y divisible by 9.','total(x,integers(1,70),total(y,integers(1,x),x*y,(x-y)%9==0))'),
('breadth','Minimise a squared + 2b squared + 3c squared for a,b,c in 0..80 with a+b+c=73.','minimum(q,tuples(integers(0,80),integers(0,80),integers(0,80)),q[0]**2+2*q[1]**2+3*q[2]**2,q[0]+q[1]+q[2]==73)'),
('breadth','Count 6-element subsets of a 6 by 6 board with no shared row or column.','count(q,subsets(cells(6,6),6),forall(i,q,forall(j,q,i==j or (i[0]!=j[0] and i[1]!=j[1]))))'),
('breadth','Do there exist real x,y,z in [-5,5] with x squared+y squared+z squared<=9 and x+y+z>5?','exists(q,tuples(reals(-5,5),reals(-5,5),reals(-5,5)),q[0]*q[0]+q[1]*q[1]+q[2]*q[2]<=9 and q[0]+q[1]+q[2]>5)')
]
for i,(cohort,statement,term) in enumerate(new,1):
 c='v187_'+cohort;key=f'{i:02}';p=ROOT/'cases'/c/(key+'.json');p.parent.mkdir(parents=True,exist_ok=True)
 d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term));E.dump(p,d)
 jobs.append(dict(id=key,cohort=c,input=str(p.relative_to(ROOT)),cap=300000,statement=statement,expected=None,modes=['plain','project','learned','v185','v186'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
