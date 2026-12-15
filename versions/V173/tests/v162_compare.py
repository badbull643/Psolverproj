"""Post-outcome comparisons; never feed reference data into V162 policy."""
import json,random,time
from psolve import recursive_bounds as D,costed_bounds as C,bound_composition as B,resumable_optimization as O
from v157_experiment import runtime
from v162_experiment import save
def main():
    out=[]
    for seed,n,p in [(160,60,.16),(161,55,.20),(162,48,.18)]:
        rng=random.Random(seed);es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<p))
        c=C.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256),C.Cost(192000))
        start=time.monotonic();job=D.drain(c.solve(tuple(range(n)),es,3000));node=c.nodes[job[1]];q=node['result']
        assert D.Verifier().check(job[1],c.nodes)==q['upper']
        direct=O.MaximumSession(n,es).advance(3000)
        row=dict(seed=seed,v161=dict(lower=q.get('relaxation_lower'),upper=q['upper'],stats=c.stats(),seconds=time.monotonic()-start),
                 direct=dict(lower=direct['relaxation_lower'],upper=direct['upper'],expanded=direct['expanded']))
        out.append(row);print(seed,row['v161']['lower'],row['v161']['upper'],row['v161']['stats']['paid'],row['direct'],flush=True)
    save('posthoc_controls',out)
if __name__=='__main__':main()
