"""Fresh literal inputs authored after source freeze. No answer oracle."""
from pathlib import Path
import json,shutil
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent/'v185_development'
jobs=[]
for j in E.read(OLD/'cases/jobs.json'):
 if j['cohort'] not in ('regression_exposed','regression_fresh','new_evaluate','new_design'):continue
 p=ROOT/j['input'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(OLD/j['input'],p)
 mode=['compatibility'] if j['cohort']=='new_design' else ['empty','learned','v185']
 jobs.append(dict(j,modes=mode,training_overlap=j['cohort']=='regression_exposed'))
new=[
('transfer','Count ternary sequences of length 45 with neighboring values differing in absolute value by exactly 1.',
 'count(q,sequences(integers(0,2),45),forall(i,integers(0,43),abs(q[i]-q[i+1])==1))'),
('transfer','Count binary sequences of length 40 in which two ones are never separated by a distance of 1 or 3 positions.',
 'count(q,sequences(integers(0,1),40),forall(i,integers(0,38),q[i]*q[i+1]==0) and forall(i,integers(0,36),q[i]*q[i+3]==0))'),
('transfer','Sum the sum of squared symbols across all length-24 ternary sequences with unequal neighbors.',
 'total(q,sequences(integers(0,2),24),total(i,integers(0,23),q[i]*q[i]),forall(i,integers(0,22),q[i]!=q[i+1]))'),
('transfer','Maximise weighted ones in a length-38 binary sequence, weight at i equal to 1+i modulo 7, no two ones at distance 1 or 4.',
 'maximum(q,sequences(integers(0,1),38),total(i,integers(0,37),(i%7+1)*q[i]),forall(i,integers(0,36),q[i]*q[i+1]==0) and forall(i,integers(0,33),q[i]*q[i+4]==0))'),
('transfer','Count length-16 ternary sequences with sum 16 and unequal adjacent values.',
 'count(q,sequences(integers(0,2),16),total(i,integers(0,15),q[i])==16 and forall(i,integers(0,14),q[i]!=q[i+1]))'),
('transfer','Count length-30 ternary sequences with 8 zeros, 10 ones, and 12 twos.',
 'count(q,sequences(integers(0,2),30),count(i,integers(0,29),q[i]==0)==8 and count(i,integers(0,29),q[i]==1)==10 and count(i,integers(0,29),q[i]==2)==12)'),
('transfer','Count length-24 ternary sequences where each of 12 consecutive nonoverlapping pairs has product at most 1.',
 'count(q,sequences(integers(0,2),24),forall(i,integers(0,11),q[2*i]*q[2*i+1]<=1))'),
('transfer','Count length-45 binary sequences where each of 15 successive nonoverlapping triples contains exactly two ones.',
 'count(q,sequences(integers(0,1),45),forall(i,integers(0,14),q[3*i]+q[3*i+1]+q[3*i+2]==2))'),
('transfer','Count proper three-colourings of a ladder with 14 rungs (28 vertices), horizontal edges on both rails and each rung.',
 'count(q,sequences(integers(0,2),28),forall(i,integers(0,13),q[2*i]!=q[2*i+1]) and forall(i,integers(0,25),q[i]!=q[i+2]))'),
('transfer','Maximise weight sum of a subset of 1 through 28 (weight i modulo 5 plus one), no chosen pair differs by 3 or 7.',
 'maximum(q,subsets(integers(1,28)),total(i,q,i%5+1),forall(i,q,forall(j,q,abs(i-j)!=3 and abs(i-j)!=7)))'),
('breadth','Sum x*y over 1<=y<=x<=35 with (x+y) modulo 4 equal to 1.',
 'total(x,integers(1,35),total(y,integers(1,x),x*y,(x+y)%4==1))'),
('breadth','Compute the exact sum of (x+1)/(x squared+1) for x=1 through 15.',
 'total(x,integers(1,15),(x+1)/(x*x+1))'),
('breadth','Count ordered integer pairs from -70 through 70 with x squared+2y squared=162 and (x-y) modulo 3 equal to 1.',
 'count(q,tuples(integers(-70,70),integers(-70,70)),q[0]*q[0]+2*q[1]*q[1]==162 and (q[0]-q[1])%3==1)'),
('breadth','Count permutations of 0 through 6 such that every neighboring sum is not divisible by 3.',
 'count(q,permutations(integers(0,6)),forall(i,integers(0,5),(q[i]+q[i+1])%3!=0))'),
('breadth','How many 5-element subsets of a 5x5 board share no row or column?',
 'count(q,subsets(cells(5,5),5),forall(i,q,forall(j,q,i==j or (i[0]!=j[0] and i[1]!=j[1]))))'),
('breadth','Minimise (a-b)^2+(c-d)^2+a^2+d^2 for a,b,c,d in 0 through 13 with a+b+c+d=25.',
 'minimum(q,tuples(integers(0,13),integers(0,13),integers(0,13),integers(0,13)),(q[0]-q[1])**2+(q[2]-q[3])**2+q[0]**2+q[3]**2,total(i,integers(0,3),q[i])==25)'),
('breadth','Count 11-element subsets of 1 through 24 whose sum equals 130.',
 'count(q,subsets(integers(1,24),11),total(i,q,i)==130)'),
('breadth','Find the minimum of (x squared-7) squared+4 over real x in [-5,5].',
 'minimum(x,reals(-5,5),(x*x-7)**2+4)'),
('breadth','Count the distinct real roots of x to the fourth minus 5x squared plus 4 in [-5,5].',
 'count(x,reals(-5,5),x**4-5*x*x+4==0)'),
('breadth','Count integers from 1 to 2,000,000 for which x squared+x is divisible by 37.',
 'count(x,integers(1,2000000),(x*x+x)%37==0)')]
for i,(cohort,statement,term) in enumerate(new,1):
 c='fresh_'+cohort;key=f'{i:02}';p=ROOT/'cases'/c/(key+'.json');p.parent.mkdir(parents=True,exist_ok=True)
 d=dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term);d=M.normalize(d);E.dump(p,d)
 jobs.append(dict(id=key,cohort=c,input=str(p.relative_to(ROOT)),cap=300000,statement=statement,expected=None,modes=['empty','learned','v185'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
