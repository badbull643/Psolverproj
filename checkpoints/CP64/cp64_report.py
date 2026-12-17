"""Join checked provenance, exact trace and independent finite reference."""
import json,sys,operator
from fractions import Fraction
from pathlib import Path
def read(p):return json.loads(Path(p).read_bytes())
def write(p,d):Path(p).write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
oracle={x['claim_ordinal']:x for x in read('CP64_ORACLE.json')}
oracle[3]=read('CP64_DRAW.json')['validation']|{'family':'fresh in-family validation'}
oracle.update({i:dict(family=f'training {i+1}') for i in range(3)})
diag={r['claim_ordinal']:r for r in read('CP64_GRAPH_DIAGNOSTIC.json')}
def witness(p):
    nodes=p['nodes']
    def atom(i):
        k,v,*rest=nodes[i][1]
        return Fraction(v,rest[0]) if k=='fraction' else v
    def calc(i):
        kind,_,ch=nodes[i];assert kind=='apply'
        head=atom(ch[0]);a=ch[1:]
        if head=='term/const':return Fraction(atom(a[0]))
        op={'term/add':operator.add,'term/sub':operator.sub,'term/mul':operator.mul,'term/div':operator.truediv}[head]
        return op(calc(a[0]),calc(a[1]))
    ch=nodes[p['root']][2]
    if atom(ch[0])!='proof/step' or atom(ch[2])!='exists-intro':return None
    idx,=nodes[ch[3]][2]
    w=calc(idx);assert w.denominator==1
    return int(w)
arms={}
for label,path in [('CP62','cp64-cp62'),('CP63','cp64-cp63')]:
    p=Path(path);s=read(p/'PUBLIC_SUMMARY.json');a=read(p/'PROOF_ARCHIVE.json');r=read(p/'replay.json');t=read(p/'trace_replay.json')
    assert s['proofs_replayed']==r['proofs_replayed']==len(a['proofs']) and s['exact_trace_replayed'] and s['empty_startup_verified']
    assert s['source_sha256']==read('CP64_PRECOMMIT.json')['source'] and s['paid']==t['paid'] and t['ledger_verified']
    assert len(s['branches'])==15
    certs={q['branch']:q['certificate'] for q in a['proofs']}
    rows=[]
    for row in s['branches']:
        i=row['claim_ordinal'];q=oracle[i];row=dict(row,family=q['family'],graph_admitted=diag[i]['admitted'])
        if 'truth' in q:
            row['oracle_truth']=q['truth']
            if row['outcome']=='certified':
                assert q['truth'],('FALSE POSITIVE',label,row)
                w=witness(certs[row['branch']]);row['oracle_witness']=w
                if w is not None:assert w in q['witnesses'],(label,row,w,q)
        rows.append(row)
    external=[x for x in rows if x['claim_ordinal']>=4]
    positive=[x for x in external if x['oracle_truth']]
    pair={mode:{'positive_certified':sum(x['outcome']=='certified' for x in positive if x['mode']==mode),'positive_total':sum(x['mode']==mode for x in positive),'external_paid':sum(x['total_branch_paid'] for x in external if x['mode']==mode),'proof_composition_winners':sum(x['events'].get('proof_composition_consumed',0) for x in external if x['mode']==mode),'promoted_winners':sum(x['events'].get('promoted_composition_consumed',0) for x in external if x['mode']==mode)} for mode in ('cold','candidate')}
    arms[label]=dict(paid=s['paid'],ticks=s['ticks'],events=s['log_events'],proofs=s['proofs_replayed'],training_origins=s['training_origins'],external=pair,branches=rows,event_counts=s['event_counts'],proof_composition_examples=s['proof_composition_examples'])
result=dict(arms=arms,paid_reduction=1-arms['CP63']['paid']/arms['CP62']['paid'],external_graph_admission=diag,negative_false_certificates=0,source_unchanged=True,independent_custody=False)
write('CP64_COMPARISON.json',result)
for label,x in arms.items():
    print(label,x['proofs'],x['paid'],x['ticks'],x['events'],x['external'])
    for b in x['branches']:
        print(b['branch'],b['family'],b['mode'],b['outcome'],b['total_branch_paid'],'oracle_witness',b.get('oracle_witness'),'events',b['events'])
print('paid reduction',result['paid_reduction'])
