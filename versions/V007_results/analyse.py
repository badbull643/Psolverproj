"""Replay frozen V7 Qwen diagnostic; standard Python, no model inference."""
import json, math
from pathlib import Path
from collections import Counter
import rank
from engine import affine, bits
ROOT=Path(__file__).resolve().parent
def main():
    pr=rank.load()
    rows=[json.loads(l) for l in (ROOT/'v7_local_rankings.jsonl').read_text().splitlines()]
    summary=json.loads((ROOT/'v7_local_summary.json').read_text())
    manifest=json.loads((ROOT/'v7_local_manifest.json').read_text())
    for key,f in [('protocol_sha256','decision_protocol.json'),('runner_sha256','rank.py'),('engine_sha256','engine.py')]:
        assert rank.sha(ROOT/f)==manifest[key]
    assert manifest['gguf_sha256']==pr['expected_gguf']
    rank.check_rows(rows,pr)
    assert len(rows)==len(rank.schedule(pr))
    assert rank.summarize(rows,pr)==summary
    details=[]; enumerated=0
    for q in pr['records']:
        ids=list(bits(q['available']))
        t=dict(rows=q['rows'],columns=[q['columns'][i] for i in ids],target=q['residual'],bound=q['remaining'])
        z=affine(t,keep=True)
        assert z['status']=='exact'
        enumerated+=z['enumerated']
        viable=sorted(i for i in q['orders'][0] if any(v>>ids.index(i)&1 for v in z['solutions']))
        assert viable==sorted(q['viable'])
        rr=[z for z in rows if z['id']==q['id']]
        picks=[rank.evaluate(q,z) for z in rr]
        ps=[]
        for z in rr:
            w=[math.exp(x-max(z['logits'])) for x in z['logits']]
            ps.append({i:v/sum(w) for i,v in zip(z['order'],w)})
        agg=next(x for x in summary['decisions'] if x['id']==q['id'])
        details.append(dict(id=q['id'],family=q['family'],picks=picks,positions=[z['order'].index(i) for z,i in zip(rr,picks)],n=len(rr[0]['order']),viable=viable,corrects=[i in viable for i in picks],prob=[sum(x[i] for i in viable) for x in ps],topprob=[max(x.values()) for x in ps],agg=agg['aggregated'],gain=q['gain'],look=q['lookahead']['30000']['best'],chance=q['uniform']))
    baselines={c:dict(correct=sum(q['lookahead'][c]['best'] in q['viable'] for q in pr['records']),wall_ns=sum(b['wall_ns'] for q in pr['records'] for b in q['lookahead'][c]['branches'].values())) for c in ['3000','10000','30000']}
    report=dict(summary=summary,exact_labels_verified=len(details),affine_candidates_enumerated=enumerated,uniform_expected=sum(x['chance'] for x in details),index_correct=sum(q['index'] in q['viable'] for q in pr['records']),presentations_correct=sum(sum(x['corrects']) for x in details),correct_by_presentation=[sum(x['corrects'][j] for x in details) for j in [0,1]],both_one_neither=dict(Counter(sum(x['corrects']) for x in details)),qwen_only=[x['id'] for x in details if x['agg'] in x['viable'] and x['gain'] not in x['viable']],gain_only=[x['id'] for x in details if x['gain'] in x['viable'] and x['agg'] not in x['viable']],lookahead=baselines,details=details)
    (ROOT/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Verified',len(rows),'presentations and',len(details),'exact labels; enumerated',enumerated,'affine candidates.')
if __name__=='__main__':main()
