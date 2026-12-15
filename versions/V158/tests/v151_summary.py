"""Pure summary of recorded V151 comparisons; no timing-based decisions."""
from pathlib import Path
import json
R=Path('runs/v151_development');P=Path('runs/v150_development')
def load(p):return json.loads(p.read_text())
def row(z):
    e=z.get('evidence',{});a=e.get('arena',{});c=e.get('candidate_refs',{})
    return dict(graph_s=z['graph_cpu_ns']/1e9,evidence_s=sum(e.get('cpu_ns',{}).values())/1e9,candidate_s=c.get('cpu_ns',0)/1e9,arena_s=a.get('cpu_ns',0)/1e9,
        arena_visits=a.get('counts',{}).get('visits',0),arena_retained=a.get('retained',0),candidate_hits=c.get('hits',0),candidate_seals=c.get('seals',0),
        evidence_counts=e.get('counts'),events=len(z['events']),unique_proofs=z['unique_proofs'],reused_proofs=z['reused_proofs'],task_count=z['task_count'],
        fusions=len(z.get('fusions',[])),spent=z['phases'][-1]['spent'],stop=z['phases'][-1]['stop'],best=z['phases'][-1]['best'],results=z['results'])
def main():
    f=load(Path('tests/fixtures/v151_identity.json'));out={}
    for g in f['groups']:
        t=g['tag'];z={}
        if g.get('prior'):z['historical_wire']=row(load(P/(g['prior']+'_shared.json')))
        for mode in ('atomic','wire','carry','reintern','fallback'):
            p=R/(t+'_'+mode+'.json')
            if p.exists():z[mode]=row(load(p))
        if z:out[t]=z
    (R/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    for tag,z in out.items():
        print(tag,[(k,round(v['graph_s'],3),round(v['evidence_s'],4),round(v['candidate_s'],4),v['events'],v['spent'],v['stop']) for k,v in z.items()])
if __name__=='__main__':main()
