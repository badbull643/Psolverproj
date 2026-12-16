"""Offline-only: cross-reference V206 outcomes and historical verified B DAGs.
No old runtime enters inference. This census inspects evidence, not fresh tests.
Run with PYTHONPATH=../v205_development.
"""
import collections,hashlib,json,time
from pathlib import Path
from psolve import base_objects as O,base_engine as B,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]; PRE=ROOT.parent/'v205_development'; V206=ROOT.parent/'v206_development'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def operations(program):
    ops=collections.Counter(); instructions=collections.Counter()
    def walk(x):
        if isinstance(x,dict):
            if 'op' in x and isinstance(x['op'],str):ops[x['op']]+=1
            if 'rule' in x and isinstance(x['rule'],str):instructions[x['rule']]+=1
            for y in x.values():walk(y)
        elif isinstance(x,list):
            for y in x:walk(y)
    walk(program);return dict(ops),dict(instructions)
def inspect(p,inp):
    old=read(p)
    if not old.get('verified'):return {'verified':False}
    a=O.Arena(U.Meter(2_000_000,time.monotonic()+10))
    w=a.unpack(old['certificate']);t,b=O.need(w,'proof',2)
    if t is not B.mission_task(a,read(inp)):raise ValueError('foreign historical task')
    result={'verified':True,'root':b.op,'certificate_sha256':sha(p),'input_sha256':sha(inp),'historical_answer':old['answer'],'old_paid':old['total_paid']}
    if b.op=='proof/inherited':
        route,cert,ans=b.args;cert=a.value(cert)
        result.update(route=a.value(route),embedded_kind=cert.get('kind'),program_ops={},inference_rules={})
        if 'program' in cert:result['program_ops'],result['inference_rules']=operations(cert['program'])
    return result
def main():
    data=read(V206/'summary.json');rows=[];groups=collections.Counter();caps=collections.Counter();rules=collections.Counter()
    for r in data['rows']:
        if r['mode']!='v206':continue
        row={k:r[k] for k in ('cohort','id','partition','correct','paid','reason','source')}
        if r['partition']=='exposed':
            co,k=r['cohort'],r['id'];inp=PRE/'cases'/co/(k+'.json');p=PRE/'results_v205'/co/'v204'/k/'answer.json'
            row['historical']=inspect(p,inp)
            h=row['historical']
            if h['verified']:
                group=h.get('embedded_kind',h['root']);groups[(group,'retained' if r['correct'] else 'missing')]+=1
                if not r['correct']:
                    caps[(group,r['reason'])]+=1
                    rules.update(h.get('program_ops',{}))
        rows.append(row)
    result={'rows':rows,'historical_groups':[{'method':k[0],'v206':k[1],'n':v} for k,v in sorted(groups.items())], 'missing_reason':[{'method':k[0],'reason':k[1],'n':v} for k,v in sorted(caps.items())],'missing_program_ops':dict(rules)}
    (ROOT/'diagnostics'/'archive_inventory.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print('historical groups',result['historical_groups']);print('missing program ops',dict(rules))
if __name__=='__main__':main()
