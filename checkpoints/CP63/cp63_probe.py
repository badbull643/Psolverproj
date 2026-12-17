from tranche61_controls import sources
from tranche62_controls import PARAM
from tranche57_controls import repeat,used,program
from tranche54_controls import bounded,finish,train
from psolve import occurrence_interfaces as OI, proof_composition as PC, hypergraph_economics as EC
from psolve import parameterized_interfaces as PI,scoped_proof as C
CFG=dict(PARAM,parameterized_proof_composition=True)
def target(x):return repeat(x,7)-repeat(x,2)+4==219
def later(x):return 179==(7+(repeat(x,6)-repeat(x,2)))
a,m,cat=sources(CFG)
def pp(p):
    return p.atom if p.kind in ('atom','symbol') else (p.op or p.kind,*(pp(q) for q in p.args))
for f in (target,later):
    z=bounded(a,m,cat,0,100,f,CFG)
    sp=EC.stage_space(a,m,z.root_task,cat,1,False,True,True,True,True)
    print('sp?',sp is not None,flush=True)
    if sp:
        front=sp.args[1];rows,calls=front.args[10].args[5].args
        print('rows',[(x.args[0].args[0].atom,len(x.args[0].args[2].args),x.args[3].atom) for x in rows.args],'calls',len(calls.args))
        for r in sp.args[2].args[:8]:print(r.args[0].op,pp(r.args[1]))
    before=m.paid;finish(z,4000);print('status',z.status,'search paid',m.paid-before,flush=True)
    if z.status=='certificate_candidate':
        r=used(z);p=r.args[3].args[0];print('stage',r.args[1].args[10].args[0].atom,'code',p.op,'witness',pp(r.args[3].args[1]))
        if p.op=='choice/pcall':print('name',p.args[0].args[0].atom,'bindings',[(q.op,pp(q.args[0]) if q.op=='choice/project' else pp(q.args[0].args[1])) for q in p.args[1].args])
        print('replay',C.replay(a,m,z.root_task,z.certificate), 'OI exact',OI.execute(a,m,cat,r) is z.certificate)
        cat=train(z)
