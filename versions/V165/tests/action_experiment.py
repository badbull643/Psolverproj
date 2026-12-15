"""Frozen V134 internal agenda guidance experiment."""
import json,hashlib
from pathlib import Path
from dataclasses import replace
from psolve import action_learning as W,strategy as Q,agenda as A,terms as T,reasoning as R
from test_planning import ctx
from strategy_experiment import base,tasks,task
ROOT=Path('runs/v134_development')
FIXTURE=Path('tests/fixtures/v134_action_learning.json')

def extra(family,part):
    name=family+'_'+part;a,b,c,d,e,h,j,k,l,m=tuple(T.var(name+'_'+x) for x in 'abcdehjklm')
    def named(tag,t):return T.named(name+'_'+tag,t)
    left=named('L',a<=b);right=named('R',b<=c)
    noise=(named('noise1',j<=k),named('noise2',l<=m),named('noise3',k<=l))
    if family=='wide_named':ps=(noise[0],left,noise[1],right,noise[2]);ts=(a<=c,)
    elif family=='wide_scaled':ps=(noise[0],left,0<=h,noise[1],right,noise[2]);ts=(h*a<=h*c,)
    elif family=='joint_named':ps=(noise[0],left,right,named('third',c<=d));ts=(a<=c,b<=d)
    elif family=='four_named':ps=(left,right,named('third',c<=d),named('fourth',d<=e));ts=(a<=e,)
    elif family=='wide_wrong':ps=(noise[0],left,named('wrong',h<=c),noise[1],noise[2]);ts=(a<=c,)
    else:raise ValueError(family)
    return Q.Task(name,ctx(ps,ts),ts,family!='wide_wrong')

def partitions(f):
    b=json.loads(Path(f['base_fixture']).read_text())
    return b,tuple(tasks(b,part)+tuple(extra(n,p) for n in f['extra_families'] for p in f['extra_partitions'][part]) for part in ('train','validation','transfer'))

def main():
    f=json.loads(FIXTURE.read_text());digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    b,parts=partitions(f);tr,val,fresh0=parts;g,optional=base(b);lim=A.Limits(**f['limits'])
    Q.partitions(tr,val)
    data=W.descriptor(g,tr,val,lim);report=W.select(data);W.verify(data,report)
    for r in report['records']:
        m=r['metrics'];print(r['name'],m['covered'],m['negative_open'],m['positive_probes'],m['charged_probes'],m['expanded'],m['action_lookups'],flush=True)
    assert report['selected'];p=report['selected']['profile'];print('winner',report['selected']['name'],0 if p is None else len(p['actions']),0 if p is None else len(p['goals']),flush=True)
    # Separate transfer tasks are not measured until fitting/model selection is complete.
    fresh=fresh0+tuple(task(n,'X') for n in b['additional_transfer']);Q.partitions(tr,val,fresh)
    neutral=next(r['profile'] for r in report['records'] if r['name']=='neutral')
    profiles=dict(baseline=None,neutral=neutral,selected=p)
    # Also measure the strongest *learned* candidate if the baseline wins;
    # this alternate is validation-ranked, not transfer-picked.
    learned=min((r for r in report['records'] if r['profile'] and r['profile']['weight']),key=lambda r:(W.rank(r['metrics'],r['profile']),r['name']))
    profiles['best_learned']=learned['profile']
    rows=[]
    for t in fresh:
        runs={n:W.measured(t,W.apply(g,prof),lim) for n,prof in profiles.items()}
        for n,r in runs.items():W.evidence(t,r,W.apply(g,profiles[n]),lim)
        rows.append(dict(task=t.to_data(),runs=runs))
        print('transfer',t.name,*[(n,r['report']['score'],r['report']['stats']['trials']) for n,r in runs.items()],flush=True)
    # Exercise composition with V133's fitted whole-problem policy unchanged.
    prev=json.loads(Path('runs/v133_development/adaptive_policy.json').read_text())
    composed=replace(W.apply(g,p),adaptive_policy=Q.canonical(prev))
    comp=[]
    for t in (task('named_chain','composition'),task('quantified_leaf','composition'),task('scaled_chain','composition')):
        r=Q.run(t,composed,prev,lim);Q.verify_run(t,composed,prev,lim,r);comp.append(dict(task=t.to_data(),report=r))
    out=dict(fixture_sha256=digest,descriptor=data,report=report,profiles=profiles,best_learned=learned['name'],transfer=rows,composition=comp)
    (ROOT/'action_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'selected_profile.json').write_text(json.dumps(p,indent=2))
    (ROOT/'best_learned_profile.json').write_text(json.dumps(learned['profile'],indent=2))
    (ROOT/'guided_grammar.json').write_text(json.dumps(W.apply(g,p if p is not None else learned['profile']).to_data(),indent=2))
    (ROOT/'selected_grammar.json').write_text(json.dumps(W.apply(g,p).to_data(),indent=2))
    (ROOT/'composed_grammar.json').write_text(json.dumps(composed.to_data(),indent=2))
    print('transfer metrics',json.dumps({n:W.metrics(fresh,[r['runs'][n] for r in rows],lim) for n in profiles}),flush=True)
if __name__=='__main__':main()
