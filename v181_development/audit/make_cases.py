"""Literal designed V181 tasks authored after frozen source, no cut or feature hints."""
import json
from pathlib import Path
from psolve import terms as T,reasoning as R
ROOT=Path(__file__).resolve().parents[1]
x,y,z,w=map(T.var,('x0','x1','x2','x3'))
D=[-4,-1,0,1,3]; E=[-3,-1,0,2,5]; F=[-1,0,2]
I=lambda v:dict(type='int',values=v)
P=lambda v:dict(type='pair',values=v)
Q=dict(type='bool',values=[False,True])
p=[[-3,1],[-2,-2],[0,3],[1,-1],[2,2],[4,-2]]
q=[[-3,0],[-1,3],[0,0],[2,-1],[3,2]]
jobs=[]
def add(i,name,phase,inputs,a,b,c):
    t=dict(kind='auto_cut',inputs=inputs,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
    path='cases/'+i+'.json';(ROOT/path).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
    jobs.append(dict(id=i,description=name,phase=phase,input=path))
add('01','One coordinate and independent guard','direct',[I(D),I(E),I(F)],(x>0)&(y<0),x==0,x>=0)
add('02','Two-sided interval and guard','direct',[I(D),I(E)],(x==0)&(y>=0),x==1,(x>=-1)&(x<=1))
add('03','Difference compared at shifted boundary','linear',[I(D),I(E),I(F)],(x-y>=1)&(z<2),x-y==-1,x-y>=-1)
add('04','Shifted total with excluded sign','linear',[I(D),I(E),I(F)],(x+y>1)&(z!=0),x+y==-1,x+y>=-1)
add('05','Squared signed difference','nonlinear',[I(D),I(E)],(x-y)*(x-y)>=9,(x-y)*(x-y)==1,(x-y)*(x-y)>=1)
add('06','Product with negative threshold','nonlinear',[I(D),I(E),I(F)],(x*y>0)&(z==2),x*y==-1,x*y>=-1)
add('07','Squared norm compared to independent threshold','nonlinear',[I(D),I(E),I(F)],x*x+y*y>z+2,x*x+y*y==z,x*x+y*y>=z)
add('08','Two products compared','interaction',[I(F)]*4,x*y>z*w,x*y==z*w,x*y>=z*w)
add('09','Three-term shifted sum','interaction',[I(D),I(E),I(F)],x+y-z>=2,x+y-z==-1,x+y-z>=-1)
add('10','Sum and product interaction','interaction',[I(D),I(E),I(F)],x*y+z>=3,x*y+z==0,x*y+z>=0)
add('11','Comparative chain','interaction',[I(D),I(E),I(F)],(x>y)&(y>z),(x==y)&(y>=z),(x>=y)&(y>=z))
add('12','Four-input cross comparison','interaction',[I(F)]*4,x+z>y+w,x+z==y+w,x+z>=y+w)
add('13','Disjunctive signs and Boolean guard','boolean',[Q,Q,Q,Q],(x|y)&(z&~w),x&~y,x|y)
add('14','Two conditional alternatives','boolean',[Q,Q,Q,Q],x&y&z,(~x&~y), (x&y)|(~x&~y))
add('15','Pair difference guard','pair',[P(p),I(E)],(x[0]-x[1]>0)&(y<0),x[0]==x[1],x[0]>=x[1])
add('16','Pair endpoints across two variables','pair',[P(p),P(q)],(x[0]>y[1])&(x[1]>=y[0]),(x[0]==y[1])&(x[1]>=y[0]),(x[0]>=y[1])&(x[1]>=y[0]))
add('17','Pair product over integer threshold','pair',[P(p),I(E)],x[0]*x[1]>y,x[0]*x[1]==y,x[0]*x[1]>=y)
add('18','Strict middle within one coordinate','strict',[I([-2,-1,1,3]),I([-1,0,2])],x==-2,x==-1,(x==-2)|(x==-1))
add('19','Empty antecedent, guarded disjunction','strict',[I(D),I(E)],T.wrap(False),(x==0)&(y>=0),(x>=0)|(y==0))
add('20','Universal conclusion with Boolean selector','strict',[I(D),Q],(x<0)&y,x==0,T.wrap(True))
add('21','Alternative outside shifted conclusion','negative',[I(D),I(E)],x+y>2,x+y<0,x+y>=0)
add('22','Antecedent outside comparison','negative',[I(D),I(E)],x<y,x==y,x>=y)
add('23','Exactly one strict middle point','negative',[I([-2,0,3])],x==0,x==3,x>=0)
add('24','No strict middle points','negative',[P(p),I(F)],x[0]>=x[1],x[0]==x[1],x[0]>=x[1])
(ROOT/'cases/jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
