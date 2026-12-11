"""Replay local results and compare against exact references. Standard library only."""
import json,math
from pathlib import Path
from v5 import protocol,normalize,validate_saved,summarize,run_one,sha,ROOT
from engine import verify,apply,allowed

KEYS=('proposals','events','certificate','status','duplicates','model_queries','forced','columns','rank','lemmas','residual_terms','eliminations','xor_term_work','reverse_rows','reverse_candidates','reverse_product_pairs')
def read(name):return json.loads((ROOT/name).read_text())
def check_solver(pr,path):
    ts={t['id']:t for t in pr['tasks']};r=read(path)
    for x in r['planner_runs']:
        q=normalize(run_one(ts[x['task']],x['arm'],x['seed'],pr))
        assert all(q[k]==x[k] for k in KEYS),('planner mismatch',x['task'],x['arm'],x['seed'])
    assert summarize(r['planner_runs'])==r['planner_summary']
    for x in r['full']:
        if x['certificate']:assert verify(ts[x['task']],x['certificate'])
    return r

def analyse():
    pr=protocol();ts={t['id']:t for t in pr['tasks']};refs={x['task']:x for x in read('references.json')}
    for id,r in refs.items():
        t=ts[id]
        if r['path'] is not None:
            z=t['start']
            for j in r['path']:z=apply(t,z,j)
            assert z==t['target']
        else:assert verify(t,r['planted_invariant'])
    mf=read('v5_local_manifest.json');assert mf['gguf_sha256']==pr['expected_gguf']
    for k,n in [('runner_sha256','v5.py'),('engine_sha256','engine.py'),('protocol_sha256','protocol.json')]:assert mf[k]==sha(ROOT/n),(k,'hash mismatch')
    rows=[json.loads(l) for l in (ROOT/'v5_local_generations.jsonl').read_text().splitlines()];validate_saved(rows,pr);assert len(rows)==len(pr['schedule']),'Partial schedule'
    assert summarize(rows)==read('v5_local_summary.json')
    solver=check_solver(pr,'v5_local_solver.json')
    allrows=rows+solver['planner_runs'];out={}
    for r in allrows:
        t=ts[r['task']];ref=refs[r['task']];control=ref['kind']=='reachable-control'
        if r['certificate']:assert not control and verify(t,r['certificate'])
        d=out.setdefault(r['arm'],{'negative_runs':0,'negative_solved':0,'controls':0,'false_separators':0,'planted_support_recall_sum':0.,'task':{}})
        if control:d['controls']+=1;d['false_separators']+=r['certificate'] is not None
        else:
            d['negative_runs']+=1;d['negative_solved']+=r['certificate'] is not None
            d['planted_support_recall_sum']+=len(set(r['proposals'])&set(ref['planted_invariant']))/len(ref['planted_invariant'])
        x=d['task'].setdefault(r['task'],{'runs':0,'separated':0,'proposals':0});x['runs']+=1;x['separated']+=r['certificate'] is not None;x['proposals']+=len(r['proposals'])
    for d in out.values():d['mean_planted_support_recall']=d['planted_support_recall_sum']/max(1,d['negative_runs'])
    mass={}
    for r in rows:
        if r['arm'] not in ('C','D','E'):continue
        t=ts[r['task']];d=mass.setdefault(r['arm'],dict(queries=0,mass=0.,argmax_excluded=0))
        for x in r['trace']:
            if x['raw'] is None:continue
            z=x['raw'];legal=allowed(t,x['prefix'],set());excluded=set(legal)-set(x['allowed']);m=max(z[i] for i in legal);w={i:math.exp(z[i]-m) for i in legal}
            d['queries']+=1;d['mass']+=sum(w[i] for i in excluded)/sum(w.values());d['argmax_excluded']+=max(legal,key=lambda i:z[i]) in excluded
    for d in mass.values():d['mean_mass']=d['mass']/max(1,d['queries'])
    result={'model_summary':summarize(rows),'planner_summary':solver['planner_summary'],'per_arm':out,'duplicate_mask_diagnostic':mass,'full':solver['full'],'verified_model_runs':len(rows),'verified_planner_runs':len(solver['planner_runs'])}
    (ROOT/'v5_analysis.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':analyse()
