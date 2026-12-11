"""Post-hoc singleton-row certificates on all recorded V5 proposals.
No inferred claim about a counterfactual model generation trajectory.
"""
import json
from collections import defaultdict,Counter
from pathlib import Path
from lazy import Oracle,GOAL
from verify_v6 import independent_matrix
ROOT=Path(__file__).parent

def run():
    p=json.loads((ROOT/'v5_protocol.json').read_text());tasks={t['id']:t for t in p['tasks']}
    records=[json.loads(l) for l in (ROOT/'v5_model_traces.jsonl').read_text().splitlines()];stats=defaultdict(Counter);certs=[]
    for id,t in tasks.items():
        rr=[r for r in records if r['task']==id];features={m for r in rr for m in r['proposals']};O=Oracle(t);matrix=independent_matrix(t);found={}
        for m in sorted(features):
            for row in sorted(O.col(m)-{GOAL}):
                if O.row(row)=={m}:
                    assert matrix[1][row]=={m};found[m]=row;certs.append(dict(task=id,feature=m,row=list(row)));break
        for r in rr:
            a=stats[r['arm']];a['proposals']+=len(r['proposals']);a['globally_excluded']+=sum(m in found for m in r['proposals']);a['distinct_per_run']+=len(set(r['proposals']));a['excluded_distinct_per_run']+=len(set(r['proposals'])&found.keys())
    result=dict(arms={k:dict(v) for k,v in sorted(stats.items())},unique_certificates=len(certs),certificates=certs)
    (ROOT/'proposal_audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['arms'],len(certs),flush=True)
if __name__=='__main__':run()
