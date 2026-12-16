"""Offline evidence extraction, no access by workers. No mathematical solver."""
import sys,json,hashlib,collections
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'v212_self_application'/'strict_source'))
from psolve import base_objects as O
plan=json.loads((root/'plan.json').read_text())
commitment=json.loads((root/'exploratory-commitment.json').read_text())
execution=json.loads((root/'results.json').read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
def proof_summary(a,p):
    seen=set(); rules=collections.Counter();witnesses=[]
    def visit(x):
        if x in seen:return
        seen.add(x)
        if x.op in ('proof/step','proof/scoped-step') and len(x.args)==4:
            g,r,payload,children=x.args
            rules[r.atom]+=1
            if r.atom=='exists-intro':
                witness=payload.args[0]
                witnesses.append(dict(term=str(a.to_term(witness)),goal=str(a.to_term(g if x.op=='proof/step' else g.args[0]))))
            for c in children.args:visit(c)
    visit(p)
    return dict(inference_rule_counts=dict(rules),existential_witnesses=witnesses)
results=[]
for i,row in enumerate(execution):
    name=row['case'];p=root/'out'/name
    x=dict(row)
    if name!='curriculum':x['mission']=plan['cold'][i]['term']
    if (p/'result.json').exists():
        r=json.loads((p/'result.json').read_text())
        x['result_sha256']=sha(p/'result.json')
        x['search']=r.get('search')
        if 'certificate' in r:
            a=O.Arena();x['certificate']=proof_summary(a,a.unpack(r['certificate']))
            x['certificate_wire']=r['certificate']
        if name=='curriculum':
            for k in ('preferred','comparison','programs','grammar','recursive_programs','completed','ticks'):
                if k in r:x[k]=r[k]
    if (p/'replay.json').exists():
        v=json.loads((p/'replay.json').read_text())
        x['replay_paid']=v['external_replay_paid']
        x['log_hash']=v['log_hash'];x['log_events']=v['log_events']
        if 'reports' in v:x['reports']=v['reports']
    if (p/'checkpoint.json').exists():x['checkpoint_sha256']=sha(p/'checkpoint.json')
    if (p/'events.jsonl').exists():
        x['event_log_sha256']=sha(p/'events.jsonl')
        defs={};uses=collections.Counter();events=collections.Counter();case_events=[]
        a=O.Arena()
        with (p/'events.jsonl').open() as f:
            for l in f:
                record=json.loads(l);outer=record['event'];e=outer.get('event',outer)
                status=e['status'];events[status]+=1
                if status=='acquired_grammar_definition':
                    origin=a.unpack(e['entry'])
                    label=origin.args[0].atom
                    defs[label]=dict(arguments=origin.args[2].atom,body=a.value(origin.args[1]),first_event_index=record['index'])
                elif status=='grammar_named_witness_observed':
                    v=a.unpack(e['evidence']);inv=v.args[0];uses[inv.args[0].atom]+=1
                elif name=='curriculum' and status=='curriculum_task_finished':
                    report=a.unpack(e['report']);cert=report.args[2]
                    q=dict(branch=e['branch'],role=e['role'],mode=e['mode'],outcome=e['outcome'],total_branch_paid=e['total_branch_paid'],telemetry=e['telemetry'])
                    if cert.kind!='atom':q['proof']=proof_summary(a,cert)
                    case_events.append(q)
        x['grammar_definitions_seen']=defs
        x['grammar_witness_offers_seen']=dict(uses)
        x['event_counts']=dict(events)
        if case_events:x['curriculum_event_reports']=case_events
    results.append(x)
out=dict(schema='psolver-disclosed-exploratory-evidence-1',commitment_sha256=sha(root/'exploratory-commitment.json'),plan_sha256=sha(root/'plan.json'),source_sha256=commitment['source_sha256'],independent_custody=False,primary_discovery=False,autonomous_mathematical_discovery_established=False,results=results)
(root/'evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print([(r['case'],r.get('worker_status'),r.get('proofs_replayed'),r.get('paid')) for r in results])
