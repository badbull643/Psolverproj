"""Frozen V138 rolling acquisition study. All transfer outcomes post-selection."""
import hashlib,json
from pathlib import Path
from psolve import opportunity as U,fork as F,decision as E,agenda as A,strategy as Q,terms as T
from decision_experiment import make
from strategy_experiment import base
from test_planning import ctx
ROOT=Path('runs/v138_development');FIXTURE=Path('tests/fixtures/v138_opportunity_experiment.json')

def task(family,part):
    if family not in ('delayed_guard','paired_guard','guard_chain','paired_wrong','triple_guard','decoy_guard'):return make(family,part)
    name=family+'_'+part
    a,b,c,d,e,h,i,j,k,l,m=tuple(T.var(name+'_'+x) for x in 'abcdehijklm')
    def n(tag,t):return T.named(name+'_'+tag,t)
    def guard(tag,x):return n(tag+'_outer',n(tag+'_positive',1<=x))
    if family=='delayed_guard':
        ps=(n('L',c<=d),n('R',d<=e),a<=b,guard('guard',h));ts=(c<=e,h*a<=h*b)
    elif family=='paired_guard':
        ps=(a<=b,c<=d,guard('guard',h),guard('other',i));ts=(h*a<=h*b,i*c<=i*d)
    elif family=='guard_chain':
        ps=(n('L',a<=b),n('R',b<=c),guard('guard',h));ts=(h*a<=h*c,)
    elif family=='paired_wrong':
        ps=(a<=b,c<=d,guard('guard',h),guard('wrong',j));ts=(h*a<=h*b,i*c<=i*d)
    elif family=='triple_guard':
        ps=(a<=b,c<=d,j<=k,guard('guard',h),guard('other',i),guard('third',l));ts=(h*a<=h*b,i*c<=i*d,l*j<=l*k)
    elif family=='decoy_guard':
        ps=(a<=b,n('noise1',j<=k),n('noise2',k<=l),guard('guard',h),guard('noise3',i));ts=(h*a<=h*b,)
    return Q.Task(name,ctx(ps,ts),ts,family!='paired_wrong')

def load():
    f=json.loads(FIXTURE.read_text());g,_=base(json.loads(Path(f['base_fixture']).read_text()))
    p=json.loads(Path('runs/v137_development/selected_policy.json').read_text());F.validate_policy(g,p)
    parts=tuple(tuple(task(n,s) for n in f['families'] for s in f['partitions'][k]) for k in ('train','validation','transfer'))
    return f,g,p,parts

def settings(f):
    assert (f['max_sites'],f['max_pop'],f['max_alternatives'],f['max_purchases'],f['window'],f['support'])==(U.MAX_SITES,U.MAX_POP,U.MAX_ALTERNATIVES,U.MAX_PURCHASES,U.WINDOW,U.SUPPORT)
    assert tuple(f['modes'])==U.MODES
    digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest();assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    return digest,A.Limits(**f['limits']),E.Quota(**f['quota'])

def diagnostic_metrics(rows):
    ps=[(r,s,p) for r in rows for s in r['sites'] for p in s['pilots']]
    out=dict(tasks=len(rows),sites=sum(len(r['sites']) for r in rows),multi_alternative_sites=sum(len(s['candidates'])>1 for r in rows for s in r['sites']),pilot_probes=sum(p['branch']['continuation_probes'] for _,_,p in ps),total_charged=sum(r['charged_probes'] for r in rows))
    for adaptive in (False,True):
        es=[(U.effect(r,p),p,s) for r,s,p in ps if p['adaptive']==adaptive];name='adaptive' if adaptive else 'fixed'
        out[name]=dict(pilots=len(es),wins=sum(e['comparable'] and e['gain']>0 for e,p,s in es),
            losses=sum(e['comparable'] and e['gain']<0 for e,p,s in es),ties=sum(e['comparable'] and e['gain']==0 for e,p,s in es),
            incomparable=sum(not e['comparable'] for e,p,s in es),probes=sum(p['branch']['continuation_probes'] for e,p,s in es),
            stalls=sum(p['horizon']=='stalled_proxy' for e,p,s in es),
            incomplete_nodes=sum(p['branch']['continuation']['nodes'] for e,p,s in es if p['branch']['report']['bundle'] is None),
            later_wins=sum(e['comparable'] and e['gain']>0 and s is not r['sites'][0] for r,s,p in ps if p['adaptive']==adaptive for e in [U.effect(r,p)]))
    return out

def main():
    f,g,prior,(tr,val,fresh0)=load();digest,lim,q=settings(f);Q.partitions(tr,val)
    training=[]
    for t in tr:
        d=E.probe_descriptor(t,g,prior['prior'],lim);r=U.run(d,q,'diagnostic');U.verify(r)
        training.append(dict(task=t.to_data(),run=r))
        print('training',t.name,diagnostic_metrics([r]),flush=True)
    diag=[r['run'] for r in training];dm=diagnostic_metrics(diag)
    tables={m:U.fit(tr,diag,m=='adaptive') for m in ('fixed','adaptive')}
    routes={m:U.admit(v) for m,v in tables.items()}
    print('diagnostic',json.dumps(dm), 'routes',{k:len(v) for k,v in routes.items()},flush=True)
    def get(m):return routes['fixed'] if m=='learned_fixed' else routes['adaptive'] if m.startswith('learned') else []
    records=[]
    for m in U.MODES:
        p=U.policy(g,prior['prior'],q,m,get(m),prior['routes']);rows=[U.run_policy(t,g,p,lim) for t in val]
        for r in rows:U.verify(r)
        rec=dict(mode=m,policy=p,validation=rows,metrics=U.metrics(val,rows,lim));records.append(rec)
        print('validation',m,rec['metrics'],flush=True)
    sel=F.select_records(records);assert sel;print('selected',sel['name'],flush=True)
    fresh=fresh0+tuple(task(n,'OX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    transfer=[]
    for t in fresh:
        rows={rec['mode']:U.run_policy(t,g,rec['policy'],lim) for rec in records}
        for r in rows.values():U.verify(r)
        transfer.append(dict(task=t.to_data(),runs=rows))
        print('transfer',t.name,[(m,U.view(r)['charged_probes'],U.view(r)['later'],U.view(r)['stalls'],U.view(r)['imported'],U.view(r)['report']['status']) for m,r in rows.items()],flush=True)
    metrics={m:U.metrics(fresh,[r['runs'][m] for r in transfer],lim) for m in U.MODES}
    p=records[sel['index']]['policy']
    out=dict(fixture_sha256=digest,training=training,diagnostic_metrics=dm,tables=tables,routes=routes,records=records,selected=sel,transfer=transfer,metrics=metrics)
    (ROOT/'opportunity_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'selected_policy.json').write_text(json.dumps(p,indent=2))
    print('transfer metrics',json.dumps(metrics),flush=True)
if __name__=='__main__':main()
