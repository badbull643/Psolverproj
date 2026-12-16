"""Acquisition from archived failed construction goals, exposed validation.
No reference answers consumed; all certificate claims replayed.
"""
import time,json
from pathlib import Path
from psolve import repair_engine as R,capability_engine as C,mission_engine as E,base_objects as O,mission as M,agenda_curriculum as AC,open_growth as G
ROOT=Path(__file__).resolve().parents[1]
def read(x):return E.read(ROOT/x)
def opts():
    return dict(catalogue=read('control/v187_templates.json'),legacy_library=read('control/v191_library.json'),library=read('control/v192_library.json'),strategies=read('v193_library.json'),learned=read('learned_library.json'))
FIT={('new_design','04'),('new_design','10'),('new_design','12'),('cut_fresh','04'),('cut_fresh','12')}
def prepare():
    old=[j for j in read('cases/jobs.json') if j['cohort']=='new_design']+read('cases/v185_cut_archive_jobs.json')
    fit=[j for j in old if (j['cohort'],j['id']) in FIT]
    other=[j for j in old if (j['cohort'],j['id']) not in FIT]
    # Exposed validation, not blind. Deterministic input-digest sorting.
    v=[]
    for family in ('design','cut'):
        x=sorted((j for j in other if ('condition' in read(j['input']))==(family=='design')),key=lambda j:M.digest(read(j['input'])))
        v.extend(x[:6])
    assert len(fit)==5 and len(v)==12
    E.dump(ROOT/'training_manifest_v198.json',dict(fit=fit,validation=v,legacy='V197 design failures; V184 reported fresh cut 04/12 failures, normalized V185 archive',partition='exposed deterministic family-balanced validation, no fit identity overlap'))
def verify(j,r):
    if not r['verified']:return 0,None
    d=read(j['input']);val,p=C.verify(d,r['certificate'],j['cap'],time.monotonic()+15)
    assert val is None and r['status']==('certified_obstruction' if j['expected']=='obstruction' else 'certified_construction')
    a=O.Arena();b=a.unpack(r['certificate']).args[1];return p,a.value(b.args[1])
def train():
    z=read('training_manifest_v198.json');out=ROOT/'acquisition_v198';out.mkdir()
    fit=[];defs=[];origins=[];total=0
    for j in z['fit']:
        r=R.solve(read(j['input']),j['cap'],**opts());p,c=verify(j,r);total+=r['total_paid']+p
        name=j['cohort']+'_'+j['id'];E.dump(out/(name+'.json'),r)
        found=[]
        # Only actual conditional repair success on an archived unresolved
        # goal, not a fallback or an arbitrary copied old answer/program.
        if c and r.get('repairs') and r['repairs'][0]['stats'].get('checked_composition'):
            for q in c['definitions']:
                if q['name'] not in {w['name'] for w in defs}:
                    defs.append(q);found.append(q['name']);origins.append(dict(name=q['name'],source=name,task_digest=M.digest(read(j['input']))))
        fit.append(dict(case=name,verified=r['verified'],status=r['status'],paid=r['total_paid'],replay_paid=p,new_names=found))
    assert len(defs)<=4
    G.validate_catalogue(dict(kind='v184_definitions',entries=defs))
    portfolios=[]
    for ix in AC.subsets(defs,len(defs)):
        lib=dict(kind='v184_definitions',entries=[defs[i] for i in ix])
        # All certified fit programs in this trial are independently
        # constructed with empty repair catalogue, hence no dependencies
        # between candidate roots. Reject invalid subset if ever changed.
        G.validate_catalogue(lib)
        v=[]
        for j in z['validation']:
            r=R.solve(read(j['input']),j['cap'],repair_catalogue=lib,**opts());p,c=verify(j,r);total+=r['total_paid']+p
            ident=j['cohort']+'_'+j['id'];E.dump(out/('portfolio_'+('_'.join(map(str,ix)) or 'empty')+'_'+ident+'.json'),r)
            used=sorted(set(q['name'] for q in (c or {}).get('definitions',[]))&{defs[i]['name'] for i in ix})
            v.append(dict(case=ident,verified=r['verified'],paid=r['total_paid'],replay_paid=p,used=used))
        portfolios.append(dict(indices=ix,solved=sum(x['verified'] for x in v),paid=sum(x['paid'] for x in v),rows=v))
    winner=min(portfolios,key=lambda x:(-x['solved'],x['paid'],len(x['indices']),x['indices']))
    E.dump(ROOT/'repair_candidates.json',dict(kind='v184_definitions',entries=defs))
    E.dump(ROOT/'repair_selected.json',dict(kind='v184_definitions',entries=[defs[i] for i in winner['indices']]))
    E.dump(ROOT/'acquisition_report_v198.json',dict(fit=fit,origins=origins,portfolios=portfolios,selected=winner['indices'],total_paid=total))
    print('candidates',len(defs),'selected',winner['indices'],'acquisition paid',total,'portfolios',[(x['indices'],x['solved'],x['paid']) for x in portfolios])
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['prepare']:prepare()
    elif sys.argv[1:]==['train']:train()
    else:raise SystemExit('prepare or train')
