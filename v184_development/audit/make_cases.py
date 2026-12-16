"""Authored after V184 source/protocol freeze; copy historical cohorts exactly."""
import json,shutil
from pathlib import Path
from psolve import terms as T,reasoning as R
ROOT=Path(__file__).resolve().parents[1]
def dump(p,x):p.write_text(json.dumps(x,indent=1)+'\n')
jobs=[];train=[]
for j in json.loads((ROOT.parent/'v182_development/cases/jobs.json').read_text()):
 if j['phase']=='negative':continue
 p=f"training/inputs/{j['id']}.json";shutil.copyfile(ROOT.parent/'v182_development'/j['input'],ROOT/p)
 train.append(dict(id=j['id'],input=p))
dump(ROOT/'training/jobs.json',train)
for j in json.loads((ROOT.parent/'v183_development/cases/jobs.json').read_text()):
 p=f"cases/regression/{j['id']}.json";shutil.copyfile(ROOT.parent/'v183_development'/j['input'],ROOT/p)
 jobs.append(dict(j,cohort='regression',input=p))
x,y,z,w=map(T.var,('x0','x1','x2','x3'))
D=[-5,-1,0,2,4];E=[-4,-2,0,1,3];F=[-2,0,3];H=[-1,0,2]
I=lambda v:dict(type='int',values=v)
P=lambda v:dict(type='pair',values=v)
Q=dict(type='bool',values=[False,True])
p=[[-4,1],[-2,-3],[0,4],[1,-2],[3,3],[4,-1]]
q=[[-3,2],[-1,0],[0,-2],[2,1],[4,3]]
def add(i,name,phase,inputs,a,b,c):
 t=dict(kind='auto_cut',inputs=inputs,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
 path='cases/fresh/'+i+'.json';(ROOT/path).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
 jobs.append(dict(id=i,cohort='fresh',description=name,phase=phase,input=path))
add('01','Mixed sign and guarded magnitude','direct',[I(D),I(E),I(F)],((x<0)&(y>0))&(z>=0),x==0,(x<=0)|(y<0))
add('02','Absolute sum threshold','nonlinear',[I(D),I(E)],abs(x+y)>=4,abs(x+y)==2,abs(x+y)>=2)
add('03','Pair endpoint cross comparison','pair',[P(p),P(q)],(x[0]>y[1])&(x[1]>=y[0])&(x[0]>0),(x[0]==y[1])&(x[1]>=y[0]),(x[0]>=y[1])&(x[1]>=y[0]))
add('04','Remainder with independent guard','unsupported',[I(D),I(E),I(F)],(((x+y)%3)==2)&(z>=0),((x+y)%3)==1,((x+y)%3)!=0)
add('05','Conditional choice between signed sums','conditional',[I(D),I(E),Q],T.if_(z,x+y,x-y)>1,T.if_(z,x+y,x-y)==0,T.if_(z,x+y,x-y)>=0)
add('06','Pair sum and independent Boolean selector','pair',[P(p),Q],(x[0]+x[1]>0)&y,x[0]+x[1]==0,x[0]+x[1]>=0)
add('07','Difference of squared terms','nonlinear',[I(D),I(E),I(F)],x*x-y*y>z+1,x*x-y*y==z+1,x*x-y*y>=z+1)
add('08','Boolean conditional with strict guard','boolean',[Q,Q,Q,Q],T.if_(x,y,z)&w,~x&z,T.if_(x,y,z))
add('09','Two pair product comparison','pair',[P(p),P(q)],(x[0]*x[1]>y[0]*y[1])&(x[0]>0),x[0]*x[1]==y[0]*y[1],x[0]*x[1]>=y[0]*y[1])
add('10','Cross product of shifted differences','interaction',[I(H)]*4,(x-z)*(y-w)>0,(x-z)*(y-w)==0,(x-z)*(y-w)>=0)
add('11','Repeated factor and shifted threshold','interaction',[I(D),I(E),I(F)],(x+y)*(x+y)>z+2,(x+y)*(x+y)==z+2,(x+y)*(x+y)>=z+2)
add('12','Absolute difference against independent value','unsupported',[I(D),I(E),I(F)],abs(x-y)>z+2,abs(x-y)==z+2,abs(x-y)>=z+2)
add('13','Boolean agreement and guard','boolean',[Q,Q,Q,Q],(x&y)&(z|w),~x&~y,(x&y)|(~x&~y))
add('14','Pair product with guarded comparison','pair',[P(p),I(E)],(x[0]*x[1]>y)&(x[0]>=0),x[0]*x[1]==y,x[0]*x[1]>=y)
add('15','Integer quotient threshold','unsupported',[I(D),I(E),I(F)],((x+y)//2>z)&(x>=0),(x+y)//2==z,(x+y)//2>=z)
add('16','Integer selector with two independent comparisons','conditional',[I(D),I(E),I(F),Q],(T.if_(w,x,y)>z)&(x>y),T.if_(w,x,y)==z,T.if_(w,x,y)>=z)
add('17','Nested nonlinear sum and product','interaction',[I(D),I(E),I(F)],(x-y)*z+x>1,(x-y)*z+x==0,(x-y)*z+x>=0)
add('18','Empty antecedent, composite conclusion','strict',[P(p),I(E)],T.wrap(False),(x[0]+x[1]==0)&(y>=0),(x[0]+x[1]>=0)|(y==0))
add('19','Universal conclusion, nested guard','strict',[I(D),Q,Q],(x>0)&y&~z,x==0,T.wrap(True))
add('20','Two middle points within pair domain','strict',[P(p),Q],x[0]==-4,x[0]==-2,(x[0]==-4)|(x[0]==-2))
add('21','Alternative outside conditional conclusion','negative',[I(D),I(E),Q],T.if_(z,x,y)>0,T.if_(z,x,y)<0,T.if_(z,x,y)>=0)
add('22','Antecedent violates pair-product conclusion','negative',[P(p),I(E)],x[0]*x[1]<y,x[0]*x[1]==y,x[0]*x[1]>=y)
add('23','Exactly one strict middle point','negative',[I([-3,0,4])],x==0,x==4,x>=0)
add('24','No strict middle on Boolean agreement','negative',[Q,Q,Q],x==y,x&y,x==y)
dump(ROOT/'cases/jobs.json',jobs)
