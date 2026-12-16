"""Fresh literal tasks authored after V183 remote source freeze."""
import json
from pathlib import Path
from psolve import terms as T,reasoning as R
ROOT=Path(__file__).resolve().parents[1]
x,y,z,w=map(T.var,('x0','x1','x2','x3'))
D=[-4,-2,0,1,5];E=[-5,-1,0,2,3];F=[-3,0,2];H=[-2,0,1]
I=lambda v:dict(type='int',values=v)
P=lambda v:dict(type='pair',values=v)
Q=dict(type='bool',values=[False,True])
p=[[-3,2],[-2,-1],[0,4],[1,-2],[2,2],[5,-3]]
q=[[-4,1],[-1,-2],[0,1],[2,0],[4,3]]
jobs=[]
def add(i,name,phase,inputs,a,b,c):
 t=dict(kind='auto_cut',inputs=inputs,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
 path='cases/'+i+'.json';(ROOT/path).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
 jobs.append(dict(id=i,description=name,phase=phase,input=path))
add('01','Direct negative threshold with unrelated guard','direct',[I(D),I(E),I(F)],(x<-1)&(y>0)&(z!=0),x==0,x<=0)
add('02','Asymmetric interval with independent guard','direct',[I(D),I(E)],(x==-2)&(y>0),x==1,(x>=-2)&(x<=1))
add('03','Shifted difference under Boolean guard','linear',[I(D),I(E),Q],(x-y>=2)&z,x-y==-1,x-y>=-1)
add('04','Squared total with shifted boundary','nonlinear',[I(D),I(E)],(x+y)*(x+y)>=9,(x+y)*(x+y)==1,(x+y)*(x+y)>=1)
add('05','Sign of shifted product with guard','nonlinear',[I(D),I(E),I(F)],((x-1)*(y+1)>0)&(z>=0),(x-1)*(y+1)==0,(x-1)*(y+1)>=0)
add('06','Squared distance against shifted independent coordinate','nonlinear',[I(D),I(E),I(F)],(x-y)*(x-y)>z+2,(x-y)*(x-y)==z+2,(x-y)*(x-y)>=z+2)
add('07','Difference of product and independent threshold','interaction',[I(D),I(E),I(F)],x*y-z>=2,x*y-z==0,x*y-z>=0)
add('08','Four-input difference cross multiplication','interaction',[I(H)]*4,(x-y)*(z-w)>0,(x-y)*(z-w)==0,(x-y)*(z-w)>=0)
add('09','Three-input signed sum with repeated variable','interaction',[I(D),I(E),I(F)],x+x+y-z>=3,x+x+y-z==0,x+x+y-z>=0)
add('10','Product of difference with independent coordinate','interaction',[I(D),I(E),I(F)],(x-y)*z>0,(x-y)*z==0,(x-y)*z>=0)
add('11','Nested comparison and alternative equality','interaction',[I(D),I(E),I(F)],(x>y)&(y>=z),(x==y)&(y>=z),(x>=y)&(y>=z))
add('12','Comparison of pair-product and signed sum','interaction',[I(H)]*4,x*y>z-w,x*y==z-w,x*y>=z-w)
add('13','Boolean disequality implication','boolean',[Q,Q,Q,Q],(x&~y)&z,~x&y,(x&~y)|(~x&y))
add('14','Boolean agreement on guard','boolean',[Q,Q,Q,Q],(~x&~y)&z&~w,x&y,(~x&~y)|(x&y))
add('15','Pair sum compared to shifted threshold','pair',[P(p),I(E)],x[0]+x[1]>y+1,x[0]+x[1]==y+1,x[0]+x[1]>=y+1)
add('16','Pair product with cross coordinate guard','pair',[P(p),P(q)],(x[0]*x[1]>y[0])&(x[1]>=y[1]),x[0]*x[1]==y[0],x[0]*x[1]>=y[0])
add('17','Two pairs opposing coordinate inequalities','pair',[P(p),P(q)],(x[0]>y[1])&(x[1]<y[0]),(x[0]==y[1])&(x[1]<=y[0]),(x[0]>=y[1])&(x[1]<=y[0]))
add('18','Strict middle within two pair values','strict',[P(p),Q],x[0]==-3,x[0]==-2,(x[0]==-3)|(x[0]==-2))
add('19','Empty antecedent and bounded conclusion','strict',[I(D),I(E)],T.wrap(False),(x==0)&(y<0),(x<=0)|(y>0))
add('20','Universal conclusion with masked integer guard','strict',[I(D),Q],(x>0)&~y,x==0,T.wrap(True))
add('21','Alternative violates comparison','negative',[I(D),I(E)],x+y>0,x+y<0,x+y>=0)
add('22','Antecedent violates pair threshold','negative',[P(p),I(F)],x[1]<y,x[1]==y,x[1]>=y)
add('23','Only one middle row','negative',[I([-4,0,5])],x==0,x==5,x>=0)
add('24','Empty strict gap on Boolean','negative',[Q,Q,Q],~x|y,~x,~x|y)
(ROOT/'cases/jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
