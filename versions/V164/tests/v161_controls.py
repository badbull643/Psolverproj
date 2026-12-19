"""Development sensitivity/negative controls after V161 primary results."""
import json,random,time
from pathlib import Path
from psolve import costed_bounds as C,recursive_bounds as D,bound_composition as B,projection as P,resumable_optimization as O
from v157_experiment import runtime
from v156_stress import source
from v161_experiment import result
ROOT=Path('runs/v161_development')
def main():
    cold=C.Controller(runtime(),D.Budget(search_nodes=0),C.Cost(10000))
    cert=D.drain(cold.source(source(),{'N':2}))
    assert cert is not None
    v=D.Verifier();assert v.verify_source(source(),{'N':2},cert).root_upper==cold.bound.root_upper
    (ROOT/'cold_source_control.json').write_text(json.dumps(dict(upper=cold.bound.root_upper,stats=cold.stats(),certificate=cert),indent=1,sort_keys=True)+'\n')
    print('cold source',cold.bound.root_upper,cold.paid(),flush=True)
    old=json.loads(Path('runs/v160_development/coupled_cycles.json').read_text())
    node=old['nodes'][old['root']];g=tuple((i,j) for i in range(5) for j in range(7));es=tuple(node['edges'])
    rng=random.Random(160);n=60;random_g=tuple(range(n));random_es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.16))
    out=[]
    for label,ground,edges in [('coupled',g,es),('unstructured',random_g,random_es)]:
        for pilot in (4,16,128):
            c=C.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256),C.Cost(192000,pilot_nodes=pilot))
            start=time.monotonic();job=D.drain(c.solve(ground,edges,3000));q=result(c,job,ground,edges)
            assert c.paid()<=192000
            v=D.Verifier();assert v.check(job[1],c.nodes)==q['upper']
            s=dict(label=label,pilot=pilot,lower=q['relaxation_lower'],upper=q['upper'],paid=c.paid(),usage=dict(c.usage),verification=dict(c.verifier.usage),decisions=c.decisions,wall_seconds=time.monotonic()-start)
            print(label,pilot,q['relaxation_lower'],q['upper'],c.paid(),dict(c.usage),flush=True);out.append(s)
    (ROOT/'pilot_sensitivity.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main()
