from tranche61_controls import sources
from tranche62_controls import PARAM
from tranche57_controls import repeat,used
from tranche54_controls import bounded,finish,train
from psolve import terms as T, scoped_proof as C
CFG=dict(PARAM,parameterized_proof_composition=True)
a,m,cat=sources(CFG)
# Build explicit closed syntax using DSL nodes (avoid host constant folding).
def target(x):return repeat(x,7)-repeat(x,2)+4==219
def complex_target(x):return repeat(x,6)-repeat(x,2)+(T.Node('const',3)+T.Node('const',5))==180
for f in (target,complex_target):
 z=bounded(a,m,cat,0,100,f,CFG);start=m.paid;finish(z,4000)
 print('status',z.status,'search',m.paid-start,flush=True)
 if z.status=='certificate_candidate':
  r=used(z);print('code',r.args[3].args[0].op, 'phase',r.args[1].args[10].args[0].atom,'root checked',C.replay(a,m,z.root_task,z.certificate),flush=True)
  cat=train(z)
