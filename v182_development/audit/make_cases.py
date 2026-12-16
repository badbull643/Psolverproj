"""Authored after local source/protocol checksum freeze. Literal contracts only."""
import json
from pathlib import Path
from psolve import terms as T,reasoning as R
ROOT=Path(__file__).resolve().parents[1]
x,y,z,w=map(T.var,('x0','x1','x2','x3'))
D=[-5,-2,0,2,3];E=[-4,-1,0,1,4];F=[-2,1,3];H=[-1,0,2]
I=lambda v:dict(type='int',values=v)
P=lambda v:dict(type='pair',values=v)
Q=dict(type='bool',values=[False,True])
p=[[-4,1],[-1,-3],[0,2],[1,-1],[3,3],[4,-2]]
q=[[-3,1],[-1,2],[0,-2],[1,0],[3,1]]
jobs=[]
def add(i,name,phase,inputs,a,b,c):
 t=dict(kind='auto_cut',inputs=inputs,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
 path='cases/'+i+'.json';(ROOT/path).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
 jobs.append(dict(id=i,description=name,phase=phase,input=path))
add('01','Direct signed threshold with two guards','direct',[I(D),I(E),I(F)],(x>=2)&(y<0)&(z>0),x==0,x>=0)
add('02','One coordinate bounded above and below','direct',[I(D),I(E)],(x==0)&(y>=1),x==2,(x>=-2)&(x<=2))
add('03','Shifted sum under independent condition','linear',[I(D),I(E),I(F)],(x+y>=3)&(z>0),x+y==1,x+y>=1)
add('04','Difference with guarded antecedent','linear',[I(D),I(E),I(F)],(x-y>1)&(z<2),x-y==0,x-y>=0)
add('05','Squared signed sum','nonlinear',[I(D),I(E)],(x+y)*(x+y)>=16,(x+y)*(x+y)==4,(x+y)*(x+y)>=4)
add('06','Difference of squares threshold','nonlinear',[I(D),I(E)],x*x-y*y>=4,x*x-y*y==0,x*x-y*y>=0)
add('07','Guarded product of shifted inputs','nonlinear',[I(D),I(E),I(F)],((x+1)*y>1)&(z<2),(x+1)*y==0,(x+1)*y>=0)
add('08','Product versus sum on four inputs','interaction',[I(H)]*4,x*y>z+w,x*y==z+w,x*y>=z+w)
add('09','Shifted mixed signed three-input total','interaction',[I(D),I(E),I(F)],x-y+z>=3,x-y+z==1,x-y+z>=1)
add('10','Product of sum versus independent coordinate','interaction',[I(D),I(E),I(F)],(x+y)*z>1,(x+y)*z==0,(x+y)*z>=0)
add('11','Simultaneous upper and lower comparisons','interaction',[I(D),I(E),I(F)],(x>y)&(z>y),(x==y)&(z>=y),(x>=y)&(z>=y))
add('12','Four independent cross sums','interaction',[I(H)]*4,x+w>y+z,x+w==y+z,x+w>=y+z)
add('13','Boolean implication with guarded antecedent','boolean',[Q,Q,Q,Q],(~x&y)&z,x&y,~x|y)
add('14','Boolean disjunction with two guards','boolean',[Q,Q,Q,Q],x&~y&z&~w,~x&y,(x&~y)|(~x&y))
add('15','Pair sum against integer shift','pair',[P(p),I(E)],x[0]+x[1]>y,x[0]+x[1]==y,x[0]+x[1]>=y)
add('16','Coupled pair cross-coordinate comparisons','pair',[P(p),P(q)],(x[0]>y[1])&(x[1]<y[0]),(x[0]==y[1])&(x[1]<=y[0]),(x[0]>=y[1])&(x[1]<=y[0]))
add('17','Pair difference of squares against integer','pair',[P(p),I(E)],x[0]*x[0]-x[1]*x[1]>y,x[0]*x[0]-x[1]*x[1]==y,x[0]*x[0]-x[1]*x[1]>=y)
add('18','Strict extension within fixed pair domain','strict',[P(p),Q],x[0]==-4,x[0]==-1,(x[0]==-4)|(x[0]==-1))
add('19','Empty antecedent with nontrivial pair conclusion','strict',[P(p),I(E)],T.wrap(False),(x[0]==0)&(y>=0),(x[0]>=0)|(y==0))
add('20','Universal conclusion with guarded pair antecedent','strict',[P(p),Q],(x[0]<0)&y,x[0]==0,T.wrap(True))
add('21','Alternative contradicts shifted inequality','negative',[I(D),I(E)],x+y>1,x+y<0,x+y>=0)
add('22','Antecedent contradicts pair comparison','negative',[P(p),I(F)],x[0]<y,x[0]==y,x[0]>=y)
add('23','Single row strict gap','negative',[I([-3,1,4])],x==1,x==4,x>0)
add('24','Zero gap under Boolean contract','negative',[Q,Q,Q],x|y,x&y,x|y)
(ROOT/'cases/jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
