"""V65 trial runner. Default only checks development outputs and hashes."""
from pathlib import Path
from hashlib import sha256
from itertools import groupby
from math import prod,exp,log
from time import perf_counter_ns as now
from platform import python_version
import json,sys,csv
from families import held,triangle
from policy import ARMS,execute
from check64 import final,evidence
from references import external
from explore import plain,diagnose,classify
def dump(a):return json.dumps(a,separators=(',',':'),sort_keys=True)
def digest(b):return sha256(b).hexdigest()
def verify():
    if not __debug__:raise RuntimeError('Enable assertions')
    for line in Path('FREEZE.sha256').read_text().splitlines():
        h,p=line.split('  ',1)
        if digest(Path(p).read_bytes())!=h:raise RuntimeError('Freeze mismatch '+p)
def table(p,L):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
def sample(n,A):
    t=now();runs={};timing={}
    for mode in ARMS:
        row,trail,times=execute(n,A,mode)
        runs[mode]=[row,trail];timing[mode]=times
    a=now();ref,rt=external(n,A);timing['external']=rt
    d=runs['guided'][1][1]
    diagnostic=[]
    if 'root' in d:
        z=d['root']
        for affine in [True,False]:
            start=now();u=plain(n,A,z,affine);u['audit']=diagnose(n,A,z,u);u['class']=classify(u)
            timing['plain'+str(affine)]=now()-start
            diagnostic.append(u)
    timing.update(all=now()-t,arms=a-t)
    return dict(runs=runs,reference=ref,diagnostic=diagnostic),timing
def audit(n,A,r):
    verdict=set()
    for mode in ARMS:
        row,(P,D,C)=r['runs'][mode]
        w=evidence(n,A,D)
        assert w==row['trail_check']
        if mode in ('guided','direct') and D.get('project'):assert 'child' in D
        if mode=='guided' and D.get('project'):assert 'term' in D
        if P[0]=='cap':assert P[1] is None;v=0
        else:
            v=final(n,A,P);verdict.add('yes' if P[0]=='yes' else 'no')
        assert row['answer']==('no' if P[0]=='quad' else P[0])
        assert v==row['verify'] and C['search']+C.get('extra',0)+v+w==row['work']
        assert row['score']==max(row['work'],10000000 if P[0]=='cap' else 0)
    ref=r['reference']
    if ref['selection'] is not None:final(n,A,['yes',ref['selection']]);verdict.add('yes')
    if ref['tutte'] is not None:
        from references import tutte
        assert tutte(n,A)==ref['tutte'];verdict.add('no')
    if ref['highs']==2 and 'yes' in verdict:raise ValueError('external discrepancy')
    assert len(verdict)<=1
    for u in r['diagnostic']:
        assert diagnose(n,A,r['runs']['guided'][1][1]['root'],u)==u['audit'] and classify(u)==u['class']
def report(folder,records):
    rows=[];summary=[];decisions={}
    for (t,f,i,seed,(n,A)),res in records:
        audit(n,A,res)
        for m,(q,_) in res['runs'].items():
            rows.append(dict(trial=t,family=f,seed=seed,n=n,m=len(A),arm=m,**q))
    table(folder/'cases.csv',rows)
    for t in sorted(set(r['trial'] for r in rows)):
        trial=[r for r in rows if r['trial']==t]
        for f in ['all']+sorted(set(r['family'] for r in trial)):
            block=[x for x in trial if f=='all' or x['family']==f]
            by={m:[x for x in block if x['arm']==m] for m in ARMS}
            cost={m:prod(x['score'] for x in z) for m,z in by.items()}
            hits={m:sum(x['answer']!='cap' for x in z) for m,z in by.items()}
            if f=='all':
                decisions[t]=dict(success=hits['guided']>hits['wait'] and cost['guided']<=cost['wait'],
                                loss=cost['guided']>cost['mrv'])
            for m,z in by.items():
                shared=[(x,y) for x,y in zip(z,by['guided']) if 'cap' not in (x['answer'],y['answer'])]
                def gm(L):return round(exp(sum(map(log,L))/len(L)),6) if L else None
                summary.append(dict(trial=t,family=f,arm=m,resolved=hits[m],cases=len(z),
                    gm=gm([x['score'] for x in z]),spent=sum(x['work'] for x in z),
                    common=len(shared),common_gm=gm([x['work'] for x,y in shared]),
                    guided_common_gm=gm([y['work'] for x,y in shared]),
                    peak=max(x['peak'] for x in z),caps=len(z)-hits[m],
                    projections=sum(x['tried'] for x in z),refutations=sum(x['proof']=='quad' for x in z)))
    table(folder/'summary.csv',summary)
    if set(decisions)=={'A','B'}:
        decisions['stop']=all(decisions[t]['loss'] for t in ['A','B'])
        decisions['replicated']=all(decisions[t]['success'] for t in ['A','B'])
    (folder/'decision.json').write_text(dump(decisions)+'\n')
    return decisions
def run(folder,inputs):
    import scipy
    folder.mkdir(exist_ok=True)
    (folder/'versions.json').write_text(dump([python_version(),scipy.__version__]))
    lock=digest(Path('FREEZE.sha256').read_bytes())
    records=[]
    for item in inputs:
        t,f,i,seed,(n,A)=item
        path=folder/(str(seed)+'.json')
        if not path.exists():
            r,timing=sample(n,A)
            tmp=path.with_suffix('.tmp')
            tmp.write_text(dump([item,r,timing,lock])+'\n')
            tmp.replace(path)
        stored,r,_,seal=json.loads(path.read_text());assert seal==lock and dump(stored)==dump(item)
        audit(n,A,r);records.append((item,r));print(t,f,i,flush=True)
    print(report(folder,records))
def main():
    verify()
    if sys.argv[1:]==['--run-v65']:
        inputs=list(held())
        assert digest(dump(inputs).encode())==Path('INPUTS.sha256').read_text().strip()
        run(Path('results65'),inputs)
    elif sys.argv[1:]==['--dev']:
        import tempfile,dev,moments
        assert dev.test()==json.loads(Path('dev.json').read_text())
        assert sum(moments.check(r,g) for r in range(3,11) for g in (4,8,12))==int(Path('moments.log').read_text().split()[0])
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp),[('dev','triangles',g,100+g,triangle(6,g)) for g in (0,2,4)])
        print('Development checks passed')
    elif not sys.argv[1:]:print('Freeze verified. Held scoring was not run.')
    else:raise SystemExit('Unknown mode')
if __name__=='__main__':main()
