"""Post-hoc replay of first unique model proposals as mandatory support seeds.
This is NOT a rerun of V5's feature-pool policy. Full dictionary used only for audit.
"""
import json,time
from pathlib import Path
from collections import defaultdict,Counter
from lazy import solve
from verify_v6 import independent_matrix,replay
ROOT=Path(__file__).parent

def run():
    p=json.loads((ROOT/'v5_protocol.json').read_text());tasks={t['id']:t for t in p['tasks']};refs={r['task']:r for r in json.loads((ROOT/'v5_references.json').read_text())};seeds=defaultdict(list)
    for r in map(json.loads,(ROOT/'v5_model_traces.jsonl').read_text().splitlines()):
        if refs[r['task']]['kind']=='separated':seeds[(r['task'],r['proposals'][0])].append(r['arm'])
    results=[];matrices={}
    for (id,m),arms in sorted(seeds.items()):
        t=tasks[id]
        if id not in matrices:matrices[id]=independent_matrix(t)
        r=solve(t,k=16,node_cap=5000,work_cap=2000000,seed=(m,));inside=m in refs[id]['planted_invariant'];ok=None;c=0
        if r['status']!='unknown':ok,c=replay(t,r,matrices[id]);assert ok
        if inside:assert r['status']!='excluded-within-bound'
        else:assert r['status']!='separated' # V5 exhaustive audit found unique invariant; replay also verifies positive results.
        results.append(dict(task=id,arms=arms,feature=m,reference_member=inside,verified=ok,proof_nodes=c,result=r))
    tally=Counter();weighted=Counter()
    for r in results:
        tally[r['result']['status']]+=1;weighted[r['result']['status']]+=len(r['arms'])
    print('unique',dict(tally),'weighted',dict(weighted),'proof nodes',sum(x['proof_nodes'] for x in results),flush=True)
    print([(x['task'],x['feature'],x['arms'],x['result']['status'],x['result']['nodes'],x['result']['work'].get('columns',0)) for x in results],flush=True)
    (ROOT/'seed_audit.json').write_text(json.dumps(dict(unique=dict(tally),weighted=dict(weighted),results=results),indent=2)+'\n')
if __name__=='__main__':run()
