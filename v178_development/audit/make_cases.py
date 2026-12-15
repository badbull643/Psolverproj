"""Primary curriculum authored after engine and protocol freeze."""
from pathlib import Path
import json
from psolve import terms as T, reasoning as R, obligations as O, synthesis as Y
ROOT=Path(__file__).resolve().parents[1]
x,y,z,r=map(T.var,('x0','x1','x2','result'))
jobs=[]
V=[-3,-1,0,2,4]
W=[-4,-2,0,1,3]
def I(vals):return dict(type='int',values=vals)
def P(vals):return dict(type='pair',values=vals)
def D(ins,prop,out='int'):return dict(kind='design',inputs=ins,output=out,condition=R.encode(prop))
def C(ins,a,b,c,allowed):
    return dict(kind='cut',inputs=ins,output='bool',allowed_inputs=allowed,antecedent=R.encode(a),alternative=R.encode(b),conclusion=R.encode(c))
def add(id,description,task,phase):
    p=ROOT/'cases'/(id+'.json');p.write_text(json.dumps(task,indent=1,sort_keys=True)+'\n')
    jobs.append(dict(id=id,description=description,phase=phase,input=str(p.relative_to(ROOT))))
def lo(values):return T.And(*(r<=v for v in values),T.Or(*(r==v for v in values)))
def hi(values):return T.And(*(r>=v for v in values),T.Or(*(r==v for v in values)))
def eqv(p):return (r&p)|(~r&~p)
def proof(facts,target):return dict(kind='proof',goal=Y.Goal(O.FactContext(tuple(facts)),'fact',target).to_data(),max_depth=2,max_states=4096)
def nested(t,distractors,labels):
    for q,label in zip(distractors,labels):t=T.named(label,t&q)
    return t
a,b,c,d=map(T.var,'abcd')
add('01','Construct lower of two values',D([I(V),I(W)],lo([x,y])),'acquisition')
add('02','Construct upper of two values',D([I(W),I(V)],hi([x,y])),'acquisition')
add('03','Nonnegative absolute displacement',D([I(V)],(r>=0)&((r==x)|(r==-x))),'acquisition')
add('04','Construct a cut eliminating the third argument',C([I([-2,-1,0,1,2])]*3,(x>=1)&(y>=1)&(z>=1),x+y==0,x+y>=0,[0,1]),'cut')
add('05','Find lower of three independently varying values',D([I(W),I(V),I([-5,-1,0,1])],lo([x,y,z])),'transfer')
add('06','Find upper of three independently varying values',D([I([-6,-1,0,3]),I(W),I(V)],hi([x,y,z])),'transfer')
add('07','Decide whether combined signed quantity is positive',D([I([-6,-1,0,2,5]),I([-3,0,1,4])],eqv(x+y>0),'bool'),'transfer')
add('08','Largest magnitude among two signed values',D([I(V),I(W)],(r>=0)&(r>=x)&(r>=-x)&(r>=y)&(r>=-y)&T.Or(r==x,r==-x,r==y,r==-y)),'transfer')
add('09','Lower component of a pair',D([P([[-3,4],[2,-1],[0,0],[5,-2],[-1,-4]])],lo([x[0],x[1]])),'transfer')
add('10','Design an ordering algorithm on a two-element finite input',D([I(V),I(W)],(r[0]<=r[1])&(((r[0]==x)&(r[1]==y))|((r[0]==y)&(r[1]==x))),'pair'),'transfer')
add('11','Bound a quantity between two independently varying endpoints',D([I([-4,-1,0,2,5]),I([-3,-1,0]),I([1,3,4])],T.And(~(x<y)|(r==y),~(x>z)|(r==z),(x<y)|(x>z)|(r==x))),'transfer')
add('12','An independent easily expressible construction',D([I(V),I(W)],r==x+y),'control')
add('13','Extract a symbolic fact from a named conjunction',proof([T.named('input witness',(a<=b)&(b<=c))],a<=b),'acquisition')
# Transfer beyond the syntax of the source fact to equality, membership and quantification.
q=T.var('q'); target=a==d
add('14','Derive equality across two nested named conjunctions',proof([T.wrap(True),nested(target,[b!=c,d<=c],['inner equality','outer context'])],target),'transfer')
target=T.member(a,T.integers(0,None))
add('15','Derive set membership across three nested named conjunctions',proof([nested(target,[b<=c,c!=d,b==d],['membership witness','binding','record'])],target),'transfer')
target=T.forall(q,T.integers(1,None),q>=1)
add('16','Derive an unbounded universal statement across four nesting levels',proof([nested(target,[a<=b,b==c,c!=d,T.wrap(True)],['universal fact','one','two','three'])],target),'transfer')
add('17','Reject a proof of unrelated symbolic claim',proof([T.named('given',a<=b)],c<=d),'negative')
add('18','Cut with no sound intermediate because the alternative violates the conclusion',C([I([-2,-1,0,1,2])]*2,(x>=1)&(y>=1),x+y<0,x+y>=0,[0,1]),'negative')
add('19','Impossible construction: value strictly above and below same input',D([I(V)],(r>x)&(r<x)),'negative')
add('20','Design comparison of pair endpoints against independent threshold',D([P([[-4,3],[1,-2],[0,0],[-1,-4],[4,2]]),I([-2,0,2,5])],eqv((x[0]>y)|(x[1]>y)),'bool'),'transfer')
(ROOT/'cases'/'jobs.json').write_text(json.dumps(jobs,indent=1)+'\n')
