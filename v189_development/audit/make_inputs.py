"""V189 literal inputs authored after the source/test freeze."""
from pathlib import Path
import shutil
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v188_development';jobs=[]
for j in E.read(OLD/'cases/jobs.json'):
 p=ROOT/j['input'];p.parent.mkdir(parents=True,exist_ok=True)
 src=OLD/j['input']
 if not src.exists():src=ROOT.parent/'v187_development'/j['input']
 shutil.copy2(src,p);jobs.append(dict(j,modes=['compatibility'] if j['cohort']=='new_design' else ['baseline','empty','learned']))
new=[
('composition','Count x,y in 1..100000 and z in 1..10^10 with x+y divisible by 127, xy divisible by 19, z squared<=10^12 and z%23=5.','count(q,tuples(integers(1,100000),integers(1,100000),integers(1,10000000000)),(q[0]+q[1])%127==0 and q[0]*q[1]%19==0 and q[2]**2<=1000000000000 and q[2]%23==5)'),
('composition','Sum x^2+2y over x in 1..10^8 and y in -10^6..10^6, x%11=3, y^2<=10000 and y%7=1.','total(q,tuples(integers(1,100000000),integers(-1000000,1000000)),q[0]**2+2*q[1],q[0]%11==3 and q[1]**2<=10000 and q[1]%7==1)'),
('composition','Smallest m in 1..10 such that nine labelled jobs of weight 1+j%3 can be assigned to m machines, each load at most 7.','minimum(m,integers(1,10),m,exists(q,functions(integers(1,9),integers(1,m)),forall(i,integers(1,m),total(j,integers(1,9),1+j%3,q[j]==i)<=7)))'),
('composition','Count m in 1..8 admitting assignment of 11 labelled jobs to m machines with capacity 4 per machine.','count(m,integers(1,8),exists(q,functions(integers(1,11),integers(1,m)),forall(i,integers(1,m),count(j,integers(1,11),q[j]==i)<=4)))'),
('composition','Count x in 1..50 for which some y in 1..x satisfies y^2+y=x.','count(x,integers(1,50),exists(y,integers(1,x),y*y+y==x))'),
('composition','Count x in [-10^7,10^7], y in [-40,40] with x^2+3y^2<=10^10, x%37=4 and y!=2.','count(q,tuples(integers(-10000000,10000000),integers(-40,40)),q[0]**2+3*q[1]**2<=10000000000 and q[0]%37==4 and q[1]!=2)'),
('composition','Maximise -(x-1234567)^4+17(x-1234567) on [-10^9,10^9] with x%5=2.','maximum(x,integers(-1000000000,1000000000),-(x-1234567)**4+17*(x-1234567),x%5==2)'),
('composition','Count four coordinates a,b,c,d in [1,20000] with (a+b)%17=3, ab%5=0, (c+d)%13=2, cd%7=1.','count(q,tuples(integers(1,20000),integers(1,20000),integers(1,20000),integers(1,20000)),(q[0]+q[1])%17==3 and q[0]*q[1]%5==0 and (q[2]+q[3])%13==2 and q[2]*q[3]%7==1)'),
('breadth','Largest subset of 1..18 with no three distinct terms forming an arithmetic progression.','maximum(q,subsets(integers(1,18)),card(q),forall(u,q,forall(v,q,forall(w,q,u==v or v==w or u==w or u+w!=2*v))))'),
('breadth','Count length-28 strings on 0..3 with adjacent unequal digits, total digit sum 35, exactly five digits equal to 3.','count(q,sequences(integers(0,3),28),forall(i,integers(0,26),q[i]!=q[i+1]) and total(i,integers(0,27),q[i])==35 and count(i,integers(0,27),q[i]==3)==5)'),
('breadth','Count permutations of 0..11 with adjacent entries differing by at least 3.','count(q,permutations(integers(0,11)),forall(i,integers(0,10),abs(q[i]-q[i+1])>=3))'),
('breadth','Maximise x+y+z in [-5,5]^3 with x^2+y^2+z^2<=25, x<=1 and y<=1.','maximum(q,tuples(reals(-5,5),reals(-5,5),reals(-5,5)),q[0]+q[1]+q[2],q[0]**2+q[1]**2+q[2]**2<=25 and q[0]<=1 and q[1]<=1)'),
('breadth','Maximise x+2y+3z in [-5,5]^3 with x^2+y^2+z^2<=25, x=y and y<=1.','maximum(q,tuples(reals(-5,5),reals(-5,5),reals(-5,5)),q[0]+2*q[1]+3*q[2],q[0]**2+q[1]**2+q[2]**2<=25 and q[0]==q[1] and q[1]<=1)'),
('breadth','Maximise x+y in [-10,10]^2 subject to x^2+y^2<=25 and (x-4)^2+y^2<=9.','maximum(q,tuples(reals(-10,10),reals(-10,10)),q[0]+q[1],q[0]**2+q[1]**2<=25 and (q[0]-4)**2+q[1]**2<=9)'),
('breadth','Count m in 1..20 such that at least five x in 1..m satisfy x^2%7=2.','count(m,integers(1,20),count(x,integers(1,m),x*x%7==2)>=5)'),
('breadth','Maximise weight 1+i%5 on a subset of 1..90 with no pair at distances 2,5,7.','maximum(q,subsets(integers(1,90)),total(i,q,1+i%5),forall(i,q,forall(j,q,abs(i-j)!=2 and abs(i-j)!=5 and abs(i-j)!=7)))')
]
for i,(g,statement,t) in enumerate(new,1):
 c='v189_'+g;key=f'{i:02}';p=ROOT/'cases'/c/(key+'.json');p.parent.mkdir(parents=True,exist_ok=True)
 E.dump(p,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=t)))
 jobs.append(dict(id=key,cohort=c,input=str(p.relative_to(ROOT)),cap=300000,statement=statement,expected=None,modes=['baseline','empty','learned'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
