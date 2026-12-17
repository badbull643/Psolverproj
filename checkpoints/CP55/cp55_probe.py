from tranche54_controls import WIDE,arena,bounded,finish,train,events
from psolve import occurrence_interfaces as OI,construction_learning as CL
from tranche50_controls import resume
a,m=arena();config=dict(WIDE,occurrence_interfaces=True,occurrence_counts=True)
cat=CL.empty(a)
for formula in (lambda x:x+x==74,lambda x:(x+x)+x==165,lambda x:(x+5)+(x+9)==108,lambda x:(x+7)+(x+7)==112,lambda x:((x+4)+(x+11))+x==159):
    before=m.paid
    z=bounded(a,m,cat,0,100,formula,config)
    print('offers',len(events(z,'occurrence_offered')),flush=True)
    finish(z)
    print(z.status,m.paid-before, len(events(z,'occurrence_step')),len(events(z,'occurrence_used')),flush=True)
    if z.certificate and z.status=='certificate_candidate':
        print('witness',a.pack_evidence(z.certificate.args[2]),flush=True)
        if len(cat.args[0].args)<2:
            cat=train(z);print('origins', [e.op for e in cat.args[1].args],flush=True)
