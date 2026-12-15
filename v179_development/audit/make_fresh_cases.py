"""Authored after V179 source/protocol freeze; literal contracts only."""
import json
from pathlib import Path
from psolve import terms as T, reasoning as R, obligations as O, synthesis as Y
ROOT=Path(__file__).resolve().parents[1]
x,y,z,w,r=map(T.var,('x0','x1','x2','x3','result'))
A=[-5,-2,0,1,4];B=[-4,-1,0,2,6];C=[-3,0,3]
I=lambda values:dict(type='int',values=values)
P=lambda values:dict(type='pair',values=values)
BOOL=dict(type='bool',values=[False,True])
pairs=[[-5,2],[3,-2],[0,0],[1,4],[-4,-1],[2,2]]
D=lambda ins,out,condition:dict(kind='design',inputs=ins,output=out,condition=R.encode(condition))
def cut(ins,ant,alt,con,allowed):
    return dict(kind='cut',inputs=ins,output='bool',allowed_inputs=allowed,
                antecedent=R.encode(ant),alternative=R.encode(alt),conclusion=R.encode(con))
def eqv(p):return (r&p)|(~r&~p)
def proof(facts,target):return dict(kind='proof',goal=Y.Goal(O.FactContext(tuple(facts)),'fact',target).to_data(),max_depth=2,max_states=4096)
jobs=[]
def add(i,desc,phase,t):
    path='cases/'+i+'.json'
    (ROOT/path).write_text(json.dumps(t,indent=1,sort_keys=True)+'\n')
    jobs.append(dict(id=i,description=desc,phase=phase,input=path))
add('01','Nonnegative part of a signed number','acquisition',D([I(A)],'int',(r>=0)&(r>=x)&((r==0)|(r==x))))
add('02','Nonpositive part of a signed number','acquisition',D([I(B)],'int',(r<=0)&(r<=x)&((r==0)|(r==x))))
add('03','Exactly one of two truth values holds','acquisition',D([BOOL,BOOL],'bool',eqv((x&~y)|(~x&y))))
add('04','Pair consists of total and signed difference','acquisition',D([I(A),I(B)],'pair',(r[0]==x+y)&(r[1]==x-y)))
add('05','Nonnegative part of a signed difference','transfer',D([I(B),I(A)],'int',(r>=0)&(r>=x-y)&((r==0)|(r==x-y))))
add('06','Decompose signed value into two one-sided summands, one zero','transfer',D([I(B)],'pair',(r[0]>=0)&(r[1]<=0)&(r[0]+r[1]==x)&((r[0]==0)|(r[1]==0))))
add('07','A nonnegative value dominating x but not exceeding its square plus one','relational',D([I(A)],'int',(r>=0)&(r>=x)&(r<=x*x+1)))
add('08','Nonnegative square root of the input square','transfer',D([I(B)],'int',(r>=0)&(r*r==x*x)))
add('09','Two signed inputs belong to the same nonnegative/negative side','transfer',D([I(A),I(B)],'bool',eqv(((x>=0)&(y>=0))|((x<0)&(y<0)))))
add('10','Conditional pair reversal when first coordinate is negative','transfer',D([P(pairs)],'pair',((x[0]<0)&(r[0]==x[1])&(r[1]==x[0]))|((x[0]>=0)&(r[0]==x[0])&(r[1]==x[1]))))
add('11','Odd number of three Boolean inputs are true','transfer',D([BOOL,BOOL,BOOL],'bool',eqv((x&~y&~z)|(~x&y&~z)|(~x&~y&z)|(x&y&z))))
add('12','Pair of total and signed difference of two coordinates','transfer',D([P(pairs)],'pair',(r[0]==x[0]+x[1])&(r[1]==x[0]-x[1])))
add('13','Independent multiplication','control',D([I(A),I(B)],'int',r==x*y))
add('14','Cut through only first of two signed inputs','transfer',cut([I(A),I(B)],(x>1)&(y>=0),x==0,x>=0,[0]))
add('15','Cut through only pair-valued input','transfer',cut([P(pairs),I(C)],(x[0]>0)&(y>0),x[0]==0,x[0]>=0,[0]))
add('16','Select endpoint of no larger squared magnitude','relational',D([I(A),I(B)],'int',((r==x)|(r==y))&(r*r<=x*x)&(r*r<=y*y)))
add('17','Coordinate total exceeds independent threshold','transfer',D([P(pairs),I(B)],'bool',eqv(x[0]+x[1]>y)))
add('18','Nonnegative sum of magnitudes of two signed inputs','transfer',D([I(A),I(B)],'int',(r>=x+y)&(r>=x-y)&(r>=y-x)&(r>=-x-y)&T.Or(r==x+y,r==x-y,r==y-x,r==-x-y)))
add('19','Two independent pairs of integers have equal total','transfer',D([I(C)]*4,'bool',eqv(x+y==z+w)))
a,b,c,d=map(T.var,'abcd')
add('20','Extract membership from named conjunction','acquisition',proof([T.named('supplied fact',T.member(a,T.integers(0,None))&(b<=c))],T.member(a,T.integers(0,None))))
target=a!=d
q=T.named('inner',target&(b==c));q=T.named('middle',q&(a<=b));q=T.named('outer',q&T.wrap(True))
add('21','Extract inequality through nested records','transfer',proof([q],target))
add('22','Contradictory integer relation','negative',D([I(A)],'int',(r>x)&(r<=x)))
add('23','Cut whose alternative violates conclusion','negative',cut([I(A),I(B)],(x>0)&(y>0),x<0,x>=0,[0]))
add('24','Unrelated symbolic target','negative',proof([T.named('given',a<=b)],c==d))
(ROOT/'cases/jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
