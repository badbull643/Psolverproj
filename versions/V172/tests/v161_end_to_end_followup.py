"""After the initial frozen challenge, apply the existing generic incumbent
search to EVERY unresolved verified target with a fixed additional budget.
No candidate solution or expected optimum is supplied. Bound from original
proof controls early stopping; this is a separate extended-budget experiment.
"""
import json,time,sys
from pathlib import Path
from psolve import projection as P,reasoning as R,terms as T,recursive_bounds as D
from v161_end_to_end_challenge import independently_check,save
ROOT=Path('runs/end_to_end_challenge')
SEEDS=tuple(range(64));RESTARTS=256
def run(label):
    z=json.loads((ROOT/(label+'_result.json')).read_text())
    if z.get('status')=='unrepresented' or z['verified']['exact']:return
    d=json.loads((ROOT/(label+'_dag.json')).read_text())
    rep=json.loads((ROOT/(label+'_representation_certificate.json')).read_text())
    t=R.decode(z['source']['term']);p=z['source']['parameters'];g=tuple(T.fast(t.args[1].args[0])(p))
    es=tuple(d['nodes'][d['root']]['edges']);upper=z['result']['upper'];witness=R.decode(z['witness'])
    progress=[];start=time.monotonic()
    for seed in SEEDS:
        m=P._greedy(len(g),es,RESTARTS,seed)
        if m.bit_count()>len(witness):
            w=frozenset(v for i,v in enumerate(g) if m>>i&1)
            assert T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:w}))
            witness=w
        progress.append(dict(seed=seed,restarts=RESTARTS,lower=len(witness),upper=upper))
        if len(witness)==upper:break
    reported=dict(lower=len(witness),upper=upper)
    checked,_=independently_check(t,p,z['route'],rep,d['root'],d['nodes'],witness,reported)
    save(label+'_extended_incumbent',dict(initial=z['result'],result=reported,witness=R.encode(witness),verified=checked,
        budget=dict(seeds=len(SEEDS),restarts_per_seed=RESTARTS),actual_restarts=len(progress)*RESTARTS,
        progress=progress,wall_seconds=time.monotonic()-start,notes='Separate post-initial run using existing generic greedy incumbent search, not a new proof strategy.'))
    print(label,'extended',reported,'restarts',len(progress)*RESTARTS,'exact',checked['exact'],flush=True)
if __name__=='__main__':
    for label in sys.argv[1:]:run(label)
