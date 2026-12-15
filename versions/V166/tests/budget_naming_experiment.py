"""Frozen budget/naming ablation. Each run has a fixed wall allowance,
and a deterministic trial ceiling; checkpoints reuse one live agenda."""
from pathlib import Path
import json,time,sys
from psolve import budget_naming as B,compose_agenda as A,reasoning as R
from compose_agenda_experiment import ctx,read,digest,path,literal
ROOT=Path('runs/v142_development');FIXTURE=Path('tests/fixtures/v142_budget_naming.json')
OLD=Path('runs/v141_development/agenda_experiment.json')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(FIXTURE)
def learn(f):
    old=read(OLD);programs=[]
    for tag,i in (('universal',0),('fiber',3)):
        cert=old['training'][i]['certificate'];assert cert['program']==old['programs'][tag];A.verify(cert)
        c=A.context(R.decode(cert['source']),cert['parameters'])
        programs.append((cert['program']['name'],A.execute(c,cert['program'])[0],c.root_types))
    return B.mine(programs,minimum=f['fragment_min'],maximum=f['fragment_max'],support_min=f['support_min'],library_cap=f['library_cap'],arity_cap=f['fragment_arity_cap'])
def study(tag,mode,f,library,replay=None):
    cs=[ctx(r,f) for r in f[tag+'_search']]
    registry=B.Registry([v['fragment'] for v in library] if mode=='named' else [])
    a=B.Agenda(cs,registry,f['max_cost'],f['register_cap'],f['agenda_cap'])
    deadline=None if replay else a.started+int(f['wall_seconds']*1e9)
    depth=[];trials=[]
    for i,d in enumerate(f['depths']):
        # A wall cutoff replays by exact consumed trials, not by clocks.
        trial_cap=f['trial_cap'] if replay is None else replay['depth'][i]['trials']
        s=a.advance(d,trial_cap,deadline,f['trial_ladder'],trials.append)
        if replay and replay['depth'][i]['reason'] in ('wall_cutoff','register_cutoff'):
            # Replay limits may coincide at the saved trial count.
            reason=replay['depth'][i]['reason']
            assert s['reason'] in ('trial_cutoff',reason)
            if reason=='register_cutoff':assert s['accepted']>=f['register_cap']
            s['reason']=reason
        depth.append(s)
        print(tag,mode,'depth',d,'trials',s['trials'],'score',None if s['selected'] is None else [s['selected'][k] for k in ('rows','elements','surface_cost','primitive_cost')],
             'stop',s['reason'],'seconds',round(s['elapsed_ns']/1e9,2),flush=True)
        if s['reason'] not in ('depth_cutoff',):break
    # Independently verify each distinct checkpoint winner, not all
    # observational matches. Failed certifications remain explicit.
    checked={}
    for s in depth+trials:
        v=s['selected']
        if v is None:continue
        e=R.decode(v['surface']);p=registry.program(cs[0],e)
        if p['name'] in checked:continue
        certs=[]
        for c in cs:
            try:
                cert=A.certificate(c,p);A.verify(cert);certs.append(dict(certificate=cert))
            except (A.Unsupported,ValueError) as exc:certs.append(dict(rejection=str(exc)))
        checked[p['name']]=dict(program=p,checks=certs)
    return dict(depth=depth,trial_milestones=trials,valid=a.valid,checked=checked)
def solvecases(tag,f,study_result):
    v=study_result['depth'][-1]['selected']
    if v is None:return []
    out=[]
    for row in f[tag+'_transfer']:
        c=ctx(row,f);program=A.distill(c,R.decode(v['expanded']))
        cert=A.certificate(c,program);A.verify(cert)
        # Repeated solve using exact verified context and same program.
        store=B.CheckedStore();records=[]
        for cap in f['solve_budgets']:
            limits=dict(node_cap=cap,count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
            t=time.process_time_ns();fresh=A.certificate(c,program);A.verify(fresh)
            direct=A.optimize(c,fresh,**limits);cold=time.process_time_ns()-t
            t=time.process_time_ns();cached=store.optimize(c,program,**limits);reuse=time.process_time_ns()-t
            assert cached==direct
            records.append(dict(node_cap=cap,result=cached,fresh_cpu_ns=cold,store_cpu_ns=reuse,hits=store.hits,misses=store.misses))
        out.append(dict(row=row,certificate=cert,records=records,cache=dict(hits=store.hits,misses=store.misses,verifications=store.verifications,source_visits=store.source_visits),
                        fresh_verifications=len(records),fresh_source_visits=2*cert['visits']*len(records)))
        print('transfer',tag,row,'rows',len(R.decode(cert['candidate_rows'])),'bounds',[(x['result']['lower'],x['result']['upper']) for x in records], 'visits',out[-1]['fresh_source_visits'],store.source_visits,flush=True)
    return out
def main():
    f=frozen();library=learn(f);(ROOT/'learned_fragments.json').write_text(json.dumps(library,indent=2))
    tag,mode=sys.argv[1:3]
    result=study(tag,mode,f,library)
    (ROOT/(tag+'_'+mode+'.json')).write_text(json.dumps(result,separators=(',',':')))
    if mode=='named':
        transfer=solvecases(tag,f,result)
        (ROOT/(tag+'_transfer.json')).write_text(json.dumps(transfer,separators=(',',':')))
if __name__=='__main__':main()
