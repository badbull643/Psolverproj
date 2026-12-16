"""Authored after V180 source freeze; no target interface or separator."""
import json
from pathlib import Path
from psolve import terms as T,reasoning as R
ROOT=Path(__file__).resolve().parents[1]
x,y,z,w=map(T.var,('x0','x1','x2','x3'))
D=[-3,-1,0,2,4];E=[-4,-2,0,1,3];F=[-2,0,2]
I=lambda v:dict(type='int',values=v)
P=lambda v:dict(type='pair',values=v)
Q=dict(type='bool',values=[False,True])
pairs=[[-4,-2],[-3,2],[0,0],[1,4],[3,-1],[2,2]]
pairs2=[[-2,3],[0,-1],[1,0],[2,2],[-1,-2]]
jobs=[]
def add(i,name,phase,inputs,a,b,c):
    t=dict(kind='auto_cut',inputs=inputs,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
    p='cases/'+i+'.json';(ROOT/p).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
    jobs.append(dict(id=i,description=name,phase=phase,input=p))
add('01','Signed total with independent restriction','linear',[I(D),I(E),I(F)],(x+y>=2)&(z>0),x+y==0,x+y>=0)
add('02','Signed difference with independent restriction','linear',[I(D),I(E),I(F)],(x-y>=2)&(z==0),x-y==0,x-y>=0)
add('03','Product sign with independent restriction','nonlinear',[I(D),I(E),I(F)],(x*y>=2)&(z>0),x*y==0,x*y>=0)
add('04','Product magnitude threshold','nonlinear',[I(D),I(E)],x*y>=4,x*y==0,x*y>=-1)
add('05','Squared distance with independent restriction','nonlinear',[I(D),I(E),I(F)],(x*x+y*y>=9)&(z>0),x*x+y*y==4,x*x+y*y>=4)
add('06','Nested interval and independent input','linear',[I([-3,-2,-1,0,1,2,3]),I(E)],(x>=-1)&(x<=1)&(y>0),x==2,(x>=-2)&(x<=2))
add('07','Exclusive Boolean alternatives','boolean',[Q,Q,Q],x&~y&z,~x&y,(x&~y)|(~x&y))
add('08','Implication truth region','boolean',[Q,Q,Q],x&y&z,~x&y,~x|y)
add('09','Pair coordinate total and restriction','pair',[P(pairs),I(E)],(x[0]+x[1]>=2)&(y>0),x[0]+x[1]==0,x[0]+x[1]>=0)
add('10','Two pair endpoints compared with threshold','pair',[P(pairs),I(E)],(x[0]>y)&(x[1]>y),(x[0]==y)&(x[1]>=y),(x[0]>=y)|(x[1]>=y))
add('11','Pair product with restriction','pair',[P(pairs),I(E)],(x[0]*x[1]>3)&(y>0),x[0]*x[1]==0,x[0]*x[1]>=0)
add('12','Two pair inputs, first-coordinate totals','pair',[P(pairs),P(pairs2)],(x[0]+y[0]>=2)&(x[1]>=0),x[0]+y[0]==0,x[0]+y[0]>=0)
add('13','Three-way sum','interaction',[I(D),I(E),I(F)],x+y+z>=3,x+y+z==0,x+y+z>=0)
add('14','Four-input total comparison','interaction',[I(F)]*4,x+y>=z+w+2,x+y==z+w,x+y>=z+w)
add('15','Product against independent threshold','interaction',[I(D),I(E),I(F)],x*y>=z+2,x*y==z,x*y>=z)
add('16','Coupled signs and independent restriction','interaction',[I(D),I(E),I(F)],(((x>0)&(y>0))|((x<0)&(y<0)))&(z>=0),x*y==0,x*y>=0)
add('17','Strictness requires splitting a middle fiber','strict',[I([-1,0,1,2]),I([-1,0,1])],x==0,x==1,(x==0)|(x==1))
add('18','Strictness with universal conclusion','strict',[I([0,1,2]),I([-1,0,1])],x!=0,x==0,T.wrap(True))
add('19','Empty antecedent with nonempty proper conclusion','strict',[I(D),I(E)],T.wrap(False),x==2,x>0)
add('20','Universal conclusion with joint antecedent','strict',[I(D),I(E)],(x<0)&(y<0),x==0,T.wrap(True))
add('21','Alternative violates conclusion','negative',[I(D),I(E)],x>1,x<0,x>=0)
add('22','Antecedent violates conclusion','negative',[I(D),I(E)],x*y<0,x*y==0,x*y>=0)
add('23','Only one middle row, strict cut impossible','negative',[I([-1,0,1])],x==0,x==1,x>=0)
add('24','Antecedent equals conclusion','negative',[I(D),I(E)],x==0,x==0,x==0)
(ROOT/'cases/jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
