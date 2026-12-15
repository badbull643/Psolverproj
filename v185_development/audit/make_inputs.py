"""Post-source-freeze literal authorship. No reference results read here."""
import shutil,json
from pathlib import Path
from psolve import mission as M,mission_engine as E,reasoning as R
from psolve.spec import Spec
ROOT=Path(__file__).resolve().parents[1];jobs=[];train=[]
def dump(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n')
def add(co,i,d,statement,modes,cap,expected=None):
 p=ROOT/'cases'/co/(i+'.json');dump(p,M.normalize(d));jobs.append(dict(cohort=co,id=i,input=str(p.relative_to(ROOT)),statement=statement,modes=modes,cap=cap,expected=expected));return p
def evaluation(p,term):return dict(schema=M.SCHEMA,kind='evaluate',parameters=p,term=term)
def construction(p,inputs,output,condition):return dict(schema=M.SCHEMA,kind='construct',parameters=p,inputs=inputs,output=output,condition=condition)
def oldcut(x):return dict(schema=M.SCHEMA,kind='construct',parameters={},inputs=x['inputs'],**{k:x[k] for k in ('antecedent','alternative','conclusion')})
for co in ('exposed','fresh'):
 base=ROOT.parent/'v178/regression/inputs'/co
 index={x['id']:x for x in E.read(base/'index.json')}
 for idx,p in enumerate(sorted(base.glob('*.py'))):
  s=Spec(p);dest=ROOT/'cases/original'/co/p.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  d=evaluation(s.params,R.encode(s.term));r=add('regression_'+co,p.stem,d,index[p.stem]['statement'],['inherited','integrated'],300000)
  if co=='exposed' and idx%4==0:
   z=ROOT/'training/evaluate'/p.with_suffix('.json').name;dump(z,M.normalize(d));train.append(dict(id='eval-'+p.stem,input=str(z.relative_to(ROOT))))
for j in E.read(ROOT.parent/'v184_development/cases/jobs.json'):
 d=oldcut(E.read(ROOT.parent/'v184_development'/j['input']))
 add('cut_'+j['cohort'],j['id'],d,j['description'],['v184','integrated'],30000,'obstruction' if j['phase']=='negative' else 'construction')
for i in range(1,13):
 p=ROOT.parent/'v184_development/training/inputs'/f'{i:02}.json';z=ROOT/'training/construct'/p.name
 dump(z,M.normalize(oldcut(E.read(p))));train.append(dict(id='cut-'+p.stem,input=str(z.relative_to(ROOT))))
fresh=[
("Count integers from -150 through 220 whose squared value leaves remainder 4 modulo 13.",dict(lo=-150,hi=220,power=2,m=13,r=4),'count(x,integers(lo,hi),x**power%m==r)'),
("Find the smallest integer from 40 through 1000 leaving remainders 5 modulo 17 and 9 modulo 19.",dict(lo=40,hi=1000,m=17,r=5,k=19,s=9),'minimum(x,integers(lo,hi),x,x%m==r and x%k==s)'),
("Count ordered triples of integers from -3 to 5 with sum 4 and sum of squares at most 30.",dict(lo=-3,hi=5,z=0,one=1,two=2,target=4,limit=30,power=2),'count(q,tuples(integers(lo,hi),integers(lo,hi),integers(lo,hi)),q[z]+q[one]+q[two]==target and q[z]**power+q[one]**power+q[two]**power<=limit)'),
("Sum x*y over all integers x from 1 to 14 and all integers y from 1 to x.",dict(lo=1,hi=14),'total(x,integers(lo,hi),total(y,integers(lo,x),x*y))'),
("Count binary sequences of length 22 with no three consecutive ones and no two consecutive zeros.",dict(zero=0,one=1,two=2,three=3,n=22),'count(q,sequences(integers(zero,one),n),forall(i,integers(zero,n-three),not(q[i]==one and q[i+one]==one and q[i+two]==one)) and forall(i,integers(zero,n-two),not(q[i]==zero and q[i+one]==zero)))'),
("Count functions from the integers 1 through 7 to 0 through 2 for which each output is used at least once and at most three times.",dict(a=1,b=7,lo=0,hi=2,m=3),'count(q,functions(integers(a,b),integers(lo,hi)),forall(v,integers(lo,hi),count(i,integers(a,b),q[i]==v)>=a and count(i,integers(a,b),q[i]==v)<=m))'),
("Count permutations of integers 1 through 7 whose neighboring entries differ by at least 3.",dict(lo=1,hi=7,z=0,d=3),'count(q,permutations(integers(lo,hi)),forall(i,integers(z,hi-lo-lo),abs(q[i]-q[i+lo])>=d))'),
("Choose a subset of integers 1 through 16 with total at most 36; maximize the sum of their squares.",dict(lo=1,hi=16,cap=36,power=2),'maximum(q,subsets(integers(lo,hi)),total(i,q,i**power),total(i,q,i)<=cap)'),
("How many 4-element subsets of 1 through 14 have sum 29?",dict(lo=1,hi=14,k=4,target=29),'count(q,subsets(integers(lo,hi),k),total(i,q,i)==target)'),
("Choose as many integers from 1 through 18 as possible so no distinct chosen numbers differ by 2 or 5.",dict(lo=1,hi=18,a=2,b=5),'maximum(q,subsets(integers(lo,hi)),card(q),forall(i,q,forall(j,q,i==j or (abs(i-j)!=a and abs(i-j)!=b))))'),
("How many ways can the vertices numbered 0 through 8 of a 9-cycle be colored with three colors, with adjacent vertices distinct?",dict(lo=0,hi=8,k=3,d=1),'count(q,colourings(integers(lo,hi),k),forall(i,integers(lo,hi),forall(j,integers(lo,hi),not(abs(i-j)==d or abs(i-j)==hi-lo) or q[i]!=q[j])))'),
("On a 4 by 4 board, maximize the number of selected cells with no two sharing a side.",dict(n=4,z=0,one=1),'maximum(q,subsets(cells(n,n)),card(q),forall(i,q,forall(j,q,i==j or abs(i[z]-j[z])+abs(i[one]-j[one])!=one)))'),
("Compute the exact sum of reciprocals of integers from 1 through 8.",dict(lo=1,hi=8),'total(x,integers(lo,hi),lo/x)'),
("Is there an integer from 2 through 20 whose square is 1 more than 3 times the integer?",dict(lo=2,hi=20,power=2,a=3,b=1),'exists(x,integers(lo,hi),x**power==a*x+b)'),
("For all real x between -3 and 3, does x squared exceed or equal x+2?",dict(lo=-3,hi=3,power=2,a=2),'forall(x,reals(lo,hi),x**power>=x+a)'),
("Find the minimum of x to the fourth power minus 6 times x squared plus 11 on the real interval [-5,5].",dict(lo=-5,hi=5,p4=4,p2=2,a=6,b=11),'minimum(x,reals(lo,hi),x**p4-a*x**p2+b)')
]
for i,(s,p,t) in enumerate(fresh,1):add('new_evaluate',f'{i:02}',evaluation(p,t),s,['inherited','integrated'],300000)
integer=dict(type='int',values=[-3,-1,0,2,4]);boolean=dict(type='bool',values=[False,True]);pair=dict(type='pair',values=[[-2,1],[0,0],[2,-1],[3,2]])
designs=[
('Construct an integer between the two supplied integers, equal to the lower one whenever they differ.',{},[integer,integer],'int','result<=x0 and result<=x1 and (result==x0 or result==x1)'),
('Construct an integer whose square equals the square of the input, and which is nonnegative.',dict(z=0,p=2),[integer],'int','result>=z and result**p==x0**p'),
('Construct an integer equal to the first input squared plus the second input.',dict(p=2),[integer,integer],'int','result==x0**p+x1'),
('Construct the middle value of three supplied integers, allowing equality.',{},[integer]*3,'int','(result==x0 or result==x1 or result==x2) and not(result<x0 and result<x1) and not(result<x0 and result<x2) and not(result<x1 and result<x2) and not(result>x0 and result>x1) and not(result>x0 and result>x2) and not(result>x1 and result>x2)'),
('Construct a Boolean indicating whether the two supplied integers have different strict signs (positive versus negative).',dict(z=0),[integer,integer],'bool','result==((x0<z and x1>z) or (x1<z and x0>z))'),
('Construct a Boolean that is true exactly when the supplied pair has equal components or their sum is positive.',dict(z=0,o=1),[pair],'bool','result==(x0[z]==x0[o] or x0[z]+x0[o]>z)'),
('Construct a Boolean agreeing with the first flag if the second flag is false, and with its negation if the second is true.',{},[boolean,boolean],'bool','(not x1 and result==x0) or (x1 and result!=x0)'),
('Construct a pair whose first component is the sum of two integers and whose second is their difference.',dict(z=0,o=1),[integer,integer],'pair','result[z]==x0+x1 and result[o]==x0-x1'),
('Construct a pair with the same two components as the given pair in reverse order.',dict(z=0,o=1),[pair],'pair','result[z]==x0[o] and result[o]==x0[z]'),
('Construct an ordered pair containing both input integers in nondescending order.',dict(z=0,o=1),[integer,integer],'pair','result[z]<=result[o] and ((result[z]==x0 and result[o]==x1) or (result[z]==x1 and result[o]==x0))'),
('Construct an integer that is 1 when the input is odd and 0 when it is even.',dict(z=0,o=1,t=2),[integer],'int','result==x0%t and (result==z or result==o)'),
('Construct an integer equal to the absolute difference of two integers.',dict(z=0,p=2),[integer,integer],'int','result>=z and result**p==(x0-x1)**p')
]
for i,(s,p,ins,o,cond) in enumerate(designs,1):add('new_design',f'{i:02}',construction(p,ins,o,cond),s,['construct-empty','integrated'],30000,'construction')
dump(ROOT/'cases/jobs.json',jobs);dump(ROOT/'training/jobs.json',train)
print('Primary',len(jobs),'jobs',sum(len(x['modes']) for x in jobs),'runs; training',len(train))
