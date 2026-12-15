"""Frozen V135 paired search control experiment."""
import json,hashlib
from pathlib import Path
from dataclasses import replace
from psolve import joint_learning as J,action_learning as W,strategy as Q,agenda as A,terms as T
from action_experiment import partitions
from strategy_experiment import base,task
from test_planning import ctx
ROOT=Path('runs/v135_development')
FIXTURE=Path('tests/fixtures/v135_joint_credit.json')

def new(family,part):
    name=family+'_'+part;a,b,c,d,e,h,i,j,k,m=tuple(T.var(name+'_'+x) for x in 'abcdehijkm')
    def n(tag,t):return T.named(name+'_'+tag,t)
    if family=='shared_scaled':
        ps=(n('guard',0<=h),n('L',a<=b),n('R',c<=d),n('noise',i<=j));ts=(h*a<=h*b,h*c<=h*d)
    elif family=='independent_named':
        ps=(n('L',a<=b),n('R',b<=c),n('M',d<=e),n('N',e<=h));ts=(a<=c,d<=h)
    elif family=='fork_named':
        ps=(n('L',a<=b),n('M',b<=c),n('R',b<=d),n('noise',i<=j));ts=(a<=c,a<=d)
    elif family=='joint_wrong':
        ps=(n('L',a<=b),n('M',b<=c),n('R',i<=d));ts=(a<=c,a<=d)
    elif family=='three_shared':
        ps=(n('guard',0<=h),a<=b,c<=d,i<=j,n('noise',k<=m));ts=(h*a<=h*b,h*c<=h*d,h*i<=h*j)
    elif family=='two_independent_scaled':
        ps=(n('guard1',0<=h),n('guard2',0<=i),a<=b,c<=d);ts=(h*a<=h*b,i*c<=i*d)
    else:raise ValueError(family)
    return Q.Task(name,ctx(ps,ts),ts,family!='joint_wrong')

def main():
    f=json.loads(FIXTURE.read_text());digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    assert tuple(f['interventions'])==J.MODES
    b,parts=partitions(json.loads(Path(f['base_fixture']).read_text()))
    tr,val,fresh0=tuple(p+tuple(new(n,x) for n in f['new_families'] for x in f['new_partitions'][part]) for p,part in zip(parts,('train','validation','transfer')))
    g,_=base(b);lim=A.Limits(**f['limits'])
    Q.partitions(tr,val);data=J.descriptor(g,tr,val,lim)
    r=J.select(data);J.verify(data,r)
    assert r['selected'];assert tuple(x['name'] for x in r['records'])==tuple(f['candidates'])
    for row in r['records']:
        m=row['metrics'];print('validation',row['name'],len(row['profile']['routes']),m['covered'],m['negative_open'],m['positive_probes'],m['charged_probes'],m['proof_work'],flush=True)
    print('selected',r['selected']['name'],flush=True)
    print('contrasts',json.dumps(r['contrasts']),flush=True)
    # Transfer is created only after model selection; no feedback to fitting.
    fresh=fresh0+tuple(new(n,'JX') if n=='two_independent_scaled' else task(n,'JX') for n in f['additional_transfer'])
    Q.partitions(tr,val,fresh)
    profiles={x['name']:x['profile'] for x in r['records']}
    profiles['selected']=r['selected']['profile']
    profiles['v134']=json.loads(Path('runs/v134_development/selected_profile.json').read_text())
    # Measure all predeclared fixed/intervention/gated controls.
    rows=[]
    for t in fresh:
        rr={m:J.measured(t,W.apply(g,p),lim) for m,p in profiles.items()}
        for m,v in rr.items():J.evidence(t,v,W.apply(g,profiles[m]),lim)
        rows.append(dict(task=t.to_data(),runs=rr))
        print('transfer',t.name,*[(m,J.probes(rr[m]['report'])) for m in ('baseline','v134','joint','gated_coarse','gated_context','selected')],flush=True)
    metrics={m:W.metrics(fresh,[row['runs'][m] for row in rows],lim) for m in profiles}
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text())
    h=W.apply(g,profiles['selected']);composed=replace(h,adaptive_policy=Q.canonical(prev))
    comp=[]
    for t in (task('named_chain','Jcompose'),task('quantified_leaf','Jcompose'),task('scaled_chain','Jcompose')):
        z=Q.run(t,composed,prev,lim);Q.verify_run(t,composed,prev,lim,z);assert z['bundle'] is not None
        comp.append(dict(task=t.to_data(),report=z))
    out=dict(fixture_sha256=digest,descriptor=data,report=r,profiles=profiles,transfer=rows,metrics=metrics,transfer_contrasts=J.factorial(rows,lim),composition=comp)
    (ROOT/'joint_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'selected_profile.json').write_text(json.dumps(profiles['selected'],indent=2))
    (ROOT/'selected_grammar.json').write_text(json.dumps(h.to_data(),indent=2))
    (ROOT/'composed_grammar.json').write_text(json.dumps(composed.to_data(),indent=2))
    print('metrics',json.dumps(metrics),flush=True)
if __name__=='__main__':main()
