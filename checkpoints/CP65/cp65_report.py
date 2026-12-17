"""Join source/trace provenance with the independent exact bounded oracle."""
import json,operator
from fractions import Fraction
from pathlib import Path
def read(p):return json.loads(Path(p).read_bytes())
def write(p,d):Path(p).write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
oracle={r['claim_ordinal']:r for r in read('CP65_ORACLE.json')}
for i in range(3):oracle[i]={'family':'original training'}
pre=read('CP65_PRECOMMIT.json')
def witness(p):
    nodes=p['nodes']
    def atom(i):
        k,v,*rest=nodes[i][1];return Fraction(v,rest[0]) if k=='fraction' else v
    def calc(i):
        kind,_,ch=nodes[i];assert kind=='apply'
        h=atom(ch[0]);xs=ch[1:]
        if h=='term/const':return Fraction(atom(xs[0]))
        return {'term/add':operator.add,'term/sub':operator.sub,'term/mul':operator.mul,'term/div':operator.truediv}[h](calc(xs[0]),calc(xs[1]))
    ch=nodes[p['root']][2];assert atom(ch[0])=='proof/step' and atom(ch[2])=='exists-intro'
    idx,=nodes[ch[3]][2];w=calc(idx);assert w.denominator==1
    return int(w)
arms={}
for label,path in [('CP63','cp65-cp63'),('views_only','cp65-coldview'),('learned','cp65-learned')]:
    p=Path(path);s=read(p/'PUBLIC_SUMMARY.json');a=read(p/'PROOF_ARCHIVE.json');r=read(p/'replay.json');t=read(p/'trace_replay.json')
    assert s['proofs_replayed']==r['proofs_replayed']==len(a['proofs']) and s['exact_trace_replayed'] and s['empty_startup_verified']
    assert s['source_sha256']==pre['baseline' if label=='CP63' else 'source'] and s['paid']==t['paid'] and t['ledger_verified'] and len(s['branches'])==15
    certs={q['branch']:q['certificate'] for q in a['proofs']}
    rows=[]
    for row in s['branches']:
        i=row['claim_ordinal'];q=oracle[i];row=dict(row,family=q['family'])
        if 'truth' in q:
            row['oracle_truth']=q['truth']
            if row['outcome']=='certified':
                assert q['truth'],('FALSE POSITIVE',label,row)
                w=witness(certs[row['branch']]);row['oracle_witness']=w
                assert w in q['witnesses'],(label,row,w,q)
        rows.append(row)
    external=[x for x in rows if x['claim_ordinal']>=6]
    positive=[x for x in external if x['oracle_truth']]
    pair={mode:{'positive_certified':sum(x['outcome']=='certified' for x in positive if x['mode']==mode),'positive_total':sum(x['mode']==mode for x in positive),'external_paid':sum(x['total_branch_paid'] for x in external if x['mode']==mode),'views_consumed':sum(x['events'].get('view_proof_consumed',0) for x in external if x['mode']==mode),'learned_views_consumed':sum(x['events'].get('learned_view_consumed',0) for x in external if x['mode']==mode),'learned_views_relocated':sum(x['events'].get('learned_view_relocated',0) for x in external if x['mode']==mode)} for mode in ('cold','candidate')}
    arms[label]=dict(paid=s['paid'],ticks=s['ticks'],events=s['log_events'],proofs=s['proofs_replayed'],training_origins=s['training_origins'],external=pair,branches=rows,event_counts=s['event_counts'],view_examples=s['view_examples'])
result=dict(arms=arms,views_only_reduction=1-arms['views_only']['paid']/arms['CP63']['paid'],learned_reduction=1-arms['learned']['paid']/arms['CP63']['paid'],learning_overhead=arms['learned']['paid']/arms['views_only']['paid']-1,negative_false_certificates=0,independent_custody=False)
write('CP65_COMPARISON.json',result)
for label,x in arms.items():
 print(label,x['proofs'],x['paid'],x['ticks'],x['events'],x['external'])
 for b in x['branches']:
    print(b['branch'],b['family'],b['mode'],b['outcome'],b['total_branch_paid'],'oracle_witness',b.get('oracle_witness'),'events',b['events'])
 print('views consumed',x['view_examples'])
print({k:v for k,v in result.items() if k!='arms'})
