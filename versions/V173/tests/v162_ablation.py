"""Posthoc bounded control: suppress only the new witness lane.
Same root controller, same checked representation, no target optimum."""
import json,time
from psolve import evidence_allocation as E,recursive_bounds as D,costed_bounds as C
from v161_end_to_end_challenge import grid,from_transport
from v157_experiment import runtime
from v162_experiment import OLD,load,save
def main():
    out=[]
    for side in (6,7):
        label='grid'+str(side);t=grid();p={'N':side}
        g,es=from_transport(t,p,load(OLD/(label+'_representation_certificate.json')))
        for restart_cap in (0,1024):
            c=E.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000),C.Cost(192000),E.Policy(restart_cap=restart_cap))
            start=time.monotonic();cert=D.drain(c.optimize(g,es,3000));v=E.verify(len(g),es,cert)
            z=dict(label=label,restart_cap=restart_cap,verified=v,stats=c.stats(),certificate=cert,seconds=time.monotonic()-start)
            out.append(z);print(label,restart_cap,v,c.paid(),c.usage['search_nodes'],flush=True)
    save('ablation',out)
if __name__=='__main__':main()
