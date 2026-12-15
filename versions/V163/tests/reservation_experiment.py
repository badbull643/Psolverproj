"""Separately frozen post-primary V138 reservation extension."""
import json,hashlib
from pathlib import Path
from psolve import reservation as V,opportunity as U,fork as F,strategy as Q,terms as T
from opportunity_experiment import load,settings,task,ROOT
from test_planning import ctx
FIXTURE=Path('tests/fixtures/v138_reservation_extension.json')
def extra(family,part):
    if family not in ('waiting_guard','distributed_guard','noisy_guard_wrong'):return task(family,part)
    name=family+'_'+part;a,b,c,d,e,h,i,j,k=tuple(T.var(name+'_'+s) for s in 'abcdehijk')
    def n(x,t):return T.named(name+'_'+x,t)
    def guard(x,v):return n(x+'_outer',n(x+'_positive',1<=v))
    if family=='waiting_guard':
        ps=(n('L',a<=b),n('R',b<=c),d<=e,guard('guard',h),n('noise',j<=k));ts=(a<=c,h*d<=h*e)
    elif family=='distributed_guard':
        ps=(n('L',a<=b),n('R',b<=c),d<=e,guard('first',h),guard('second',i));ts=(h*a<=h*c,i*d<=i*e)
    else:
        ps=(n('L',a<=b),n('R',b<=c),d<=e,guard('wrong',i));ts=(a<=c,h*d<=h*e)
    return Q.Task(name,ctx(ps,ts),ts,family!='noisy_guard_wrong')
def setup():
    f,g,p,(tr,_,_)=load();_,lim,q=settings(f);e=json.loads(FIXTURE.read_text())
    digest=hashlib.sha256(FIXTURE.read_bytes()).hexdigest();assert digest==(ROOT/'reservation_freeze.txt').read_text().split()[0] and tuple(e['modes'])==V.MODES
    primary=json.loads((ROOT/'opportunity_experiment.json').read_text());assert [r['task'] for r in primary['training']]==[t.to_data() for t in tr]
    val=tuple(task(n,e['validation']) for n in f['families']);fresh=tuple(task(n,s) for n in f['families'] for s in e['transfer'])+tuple(extra(n,'RX') for n in e['additional_transfer'])
    Q.partitions(tr,val,fresh)
    return digest,g,p,lim,q,tr,val,fresh,primary
def main():
    digest,g,p,lim,q,tr,val,fresh,primary=setup();diag=[r['run'] for r in primary['training']]
    routes=primary['routes']['fixed'];table=V.fit(tr,diag,routes);plans=V.admit(table)
    print('reservation plans',[(x['ordinal'],x['min_gain'],x['sources']) for x in plans],flush=True)
    records=[]
    for m in V.MODES:
        pol=V.policy(g,p['prior'],q,m,routes,p['routes'],plans)
        rr=[V.run(t,g,pol,lim) for t in val]
        for t,r in zip(val,rr):V.verify(t,g,pol,lim,r)
        records.append(dict(mode=m,policy=pol,validation=rr,metrics=U.metrics(val,[r['run'] for r in rr],lim)))
        print('validation',m,records[-1]['metrics'],flush=True)
    sel=F.select_records(records);print('selected',sel['name'],flush=True)
    transfer=[]
    for t in fresh:
        rr={r['mode']:V.run(t,g,r['policy'],lim) for r in records}
        for r in records:V.verify(t,g,r['policy'],lim,rr[r['mode']])
        transfer.append(dict(task=t.to_data(),runs=rr))
        print('transfer',t.name,[(m,U.view(r['run'])['charged_probes'],U.view(r['run'])['later']) for m,r in rr.items()],flush=True)
    metrics={m:U.metrics(fresh,[r['runs'][m]['run'] for r in transfer],lim) for m in V.MODES}
    out=dict(fixture_sha256=digest,table=table,plans=plans,records=records,selected=sel,transfer=transfer,metrics=metrics)
    (ROOT/'reservation_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'reservation_policy.json').write_text(json.dumps(records[sel['index']]['policy'],indent=2))
    print('transfer metrics',json.dumps(metrics),flush=True)
if __name__=='__main__':main()
