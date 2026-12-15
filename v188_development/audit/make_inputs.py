"""Frozen new inputs authored after V188 source/test freeze."""
from pathlib import Path
import shutil
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v187_development'
jobs=[]
for j in E.read(OLD/'cases/jobs.json'):
 p=ROOT/j['input'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(OLD/j['input'],p)
 jobs.append(dict(j,modes=['compatibility'] if j['cohort']=='new_design' else ['baseline','empty','learned']))
new=[
('representation','Sum x cubed minus 4x plus 9 for x in [-10^9,10^9], with x%13=4 and x%9=2 and x>=-1234567.','total(x,integers(-1000000000,1000000000),x**3-4*x+9,x%13==4 and x%9==2 and x>=-1234567)'),
('representation','Count x from -10^9 to 10^9 and y from -20 to 20 with (x*y+3)%17=4 and 2x+y<=123456.','count(q,tuples(integers(-1000000000,1000000000),integers(-20,20)),(q[0]*q[1]+3)%17==4 and 2*q[0]+q[1]<=123456)'),
('representation','Count x in [1,10^9], y in [-500,500], 3x-2y<120000003 and (x+2y)%11=7 and x>=2y.','count(q,tuples(integers(1,1000000000),integers(-500,500)),3*q[0]-2*q[1]<120000003 and (q[0]+2*q[1])%11==7 and q[0]>=2*q[1])'),
('representation','Minimise 7x-4y for x in [-10^10,10^10] and y in [1,80] with x+2y>=-12345, x%19=3 and (x-y)%8=1.','minimum(q,tuples(integers(-10000000000,10000000000),integers(1,80)),7*q[0]-4*q[1],q[0]+2*q[1]>=-12345 and q[0]%19==3 and (q[0]-q[1])%8==1)'),
('representation','Count triples x in [1,10^8], y,z in [1,15] with x*y+z<=10000007 and (x+y*z)%23=7.','count(q,tuples(integers(1,100000000),integers(1,15),integers(1,15)),q[0]*q[1]+q[2]<=10000007 and (q[0]+q[1]*q[2])%23==7)'),
('representation','Count length 36 strings over 0,1,2,3 with successive digits different, digit sum 42 and exactly eight occurrences of 3.','count(q,sequences(integers(0,3),36),forall(i,integers(0,34),q[i]!=q[i+1]) and total(i,integers(0,35),q[i])==42 and count(i,integers(0,35),q[i]==3)==8)'),
('representation','Count length 23 ternary strings, each digit differs from the one two places later, and weighted digit sum sum((1+i%2)*q[i]) equals 30.','count(q,sequences(integers(0,2),23),forall(i,integers(0,20),q[i]!=q[i+2]) and total(i,integers(0,22),(1+i%2)*q[i])==30)'),
('representation','Count permutations of 0 through 10 with adjacent entries differing by 3 or more.','count(q,permutations(integers(0,10)),forall(i,integers(0,9),abs(q[i]-q[i+1])>=3))'),
('breadth','Maximise weight 1+i%7 of a subset of 1..55 with no pair at distance 2,5,9.','maximum(q,subsets(integers(1,55)),total(i,q,1+i%7),forall(i,q,forall(j,q,abs(i-j)!=2 and abs(i-j)!=5 and abs(i-j)!=9)))'),
('breadth','Maximise weighted sum (i%5+1)*q[i] of a length 30 binary string with no three consecutive ones and no pair of ones at distance 4.','maximum(q,sequences(integers(0,1),30),total(i,integers(0,29),(i%5+1)*q[i]),forall(i,integers(0,27),q[i]+q[i+1]+q[i+2]<=2) and forall(i,integers(0,25),q[i]+q[i+4]<=1))'),
('breadth','Count 11-element subsets of 0..33 with no adjacent elements and exactly four selected multiples of 3.','count(q,subsets(integers(0,33),11),forall(i,q,forall(j,q,abs(i-j)!=1)) and count(i,q,i%3==0)==4)'),
('breadth','Maximise 3x-2y on [-12,12]^2 with 2(x-1)^2+(x-1)(y+2)+3(y+2)^2<=16.','maximum(q,tuples(reals(-12,12),reals(-12,12)),3*q[0]-2*q[1],2*(q[0]-1)**2+(q[0]-1)*(q[1]+2)+3*(q[1]+2)**2<=16)'),
('breadth','Minimise x+2y-3z on [-10,10]^3 where 3x^2+2xy+3y^2+2z^2<=25.','minimum(q,tuples(reals(-10,10),reals(-10,10),reals(-10,10)),q[0]+2*q[1]-3*q[2],3*q[0]**2+2*q[0]*q[1]+3*q[1]**2+2*q[2]**2<=25)'),
('breadth','Maximise x+y on [-5,5]^2 subject to x^2+y^2<=25 and x<=1.','maximum(q,tuples(reals(-5,5),reals(-5,5)),q[0]+q[1],q[0]**2+q[1]**2<=25 and q[0]<=1)'),
('breadth','Smallest m from 1 through 12 such that 12 labelled jobs can be assigned to m labelled machines, each receiving at most 5 jobs.','minimum(m,integers(1,12),m,exists(q,functions(integers(1,12),integers(1,m)),forall(i,integers(1,m),count(j,integers(1,12),q[j]==i)<=5)))'),
('breadth','Count ordered pairs x,y from -300 to 300 with x^2+y^2<=40000, xy divisible by 13 and x-y divisible by 5.','count(q,tuples(integers(-300,300),integers(-300,300)),q[0]**2+q[1]**2<=40000 and q[0]*q[1]%13==0 and (q[0]-q[1])%5==0)')
]
for i,(g,statement,t) in enumerate(new,1):
 c='v188_'+g;key=f'{i:02}';p=ROOT/'cases'/c/(key+'.json');p.parent.mkdir(parents=True,exist_ok=True)
 d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=t));E.dump(p,d)
 jobs.append(dict(id=key,cohort=c,input=str(p.relative_to(ROOT)),cap=300000,statement=statement,expected=None,modes=['baseline','empty','learned'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
