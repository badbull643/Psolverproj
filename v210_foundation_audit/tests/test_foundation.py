import json
from pathlib import Path
from psolve import lean_engine as L, reasoning as R, terms as T
rows=json.loads(Path('catalogue.json').read_text())
def solve(term):return L.solve({'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':term},rows)
assert solve('2+3*4')['answer']==14
assert solve('1/2+1/3')['answer']=='5/6'
assert solve('(-7)%3')['answer']==2
q=T.var('q');stmt=T.forall(q,T.integers(1,5),q+1>q);p=R.apply('instantiate_one',stmt,T.wrap(3))
assert p.verify() and len(p.premises)==2
is_literal='semantic-prepare' in solve('1+1')['host_registry']
for term,expected in [('count(x,integers(1,10),x%2==0)',5),('count(q,colourings(integers(3,4),2),q[3]!=q[4])',2),('count(q,functions(integers(3,4),integers(1,2)),q[3]!=q[4])',2),('total(x,integers(1,5),x*x,True)',55)]:
    r=solve(term)
    if is_literal:assert r['verified'] and r['answer']==expected,(term,r.get('reason'))
    else:assert not r['verified'],term
# Forge a specialist proof, even with an apparently valid task; both checkers must reject.
from psolve import base_engine as B
e=L.Engine(300000,6,rows);a=e.a;t=B.req(a,'equal',a.atom(1),a.atom(1),a.datum(()));w=B.proof(a,t,'equal-ring')
try:e.checker.check(t,w)
except B.REJECT:pass
else:raise AssertionError('specialist proof accepted')
print('Foundational scalar, conditional proof logic, literal boundary and specialist-denial tests passed:',is_literal)
