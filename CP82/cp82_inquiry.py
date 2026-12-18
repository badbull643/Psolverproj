"""Fresh study. Evaluate acquired knowledge prospectively and test retention."""
from cp82_experiment import (O,U,C,Invalid,L,CAP,ROOT,hashlib,generate,Counter,write,
                            attempt,forecast,solved,certify)
from cp82_worlds import WAVES
from psolve.b_inquiry import Inquiry

ORACLES={name:fn for wave in WAVES for domain,name,fn in wave}
PROBES=[(1,1),(1,8),(7,1),(2,4),(9,2)]
ARMS=['frozen','passive','names','once','fifo','full','no_names']


def freeze():
    files=['cp82_inquiry.py','cp82_experiment.py','cp82_worlds.py',
           'full_engine/psolve/b_inquiry.py','full_engine/psolve/b_generations.py']
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files}
    seed=int(hashes[files[0]][:12],16)
    return dict(hashes=hashes,arms=ARMS,cap=CAP,
                panels=[generate(seed+i,i>0) for i in range(3)])


def audit_memory(state,previous):
    """Read-only endpoint. No benchmark labels returned to the learner."""
    m=U.Meter(100000000)
    a=O.Arena(m)
    s=Inquiry.restore(a,m,state)
    retained=[]
    for name,wire in previous.items():
        p=a.unpack(wire)
        if p in s.models:
            retained.append(name)
    return retained


def cycle(panel,mode):
    state=None
    logs=[]
    previous={}
    for n,wave in enumerate(panel['waves']):
        m=U.Meter(100000000)
        a=O.Arena(m)
        s=Inquiry.restore(a,m,state) if state else Inquiry(a,m,mode)
        s.generation=n
        remaining=list(wave)
        rows=[]
        while remaining:
            job=s.order(remaining)
            obs=remaining.pop(job.args[0].atom)
            r=attempt(s,obs,False)
            log=dict(name=obs['name'],job=a.pack(job),first=r)
            if 'program' in r:
                p=a.unpack(r['program'])
                exp=s.inspect(p,PROBES)
                point=a.value(exp.args[0])
                m.pay('inquiry_oracle')
                response=ORACLES[obs['name']](*point)
                challenge=(*point,response)
                log.update(experiment=a.pack(exp),challenge=challenge)
                try:
                    matches=L.run(m,p,point)==response
                except Invalid:
                    matches=False
                if not matches:
                    r=attempt(s,dict(train=[challenge,*obs['train']],name=obs['name']),False)
                    log['repair']=r
                else:
                    log['challenge_proof']=certify(a,m,p,challenge)
            if 'program' in r:
                p=a.unpack(r['program'])
                rule=a.unpack(r['edit'][0]) if r['edit'] else None
                s.learn(p,rule)
                previous[obs['name']]=r['program']
            rows.append(log)
        state=s.snapshot()
        logs.append(dict(state=state,rows=rows,paid=m.paid,ledger=dict(m.count),
                         retained=audit_memory(state,previous)))
        # Score only after the checkpoint is sealed, on a disposable arena.
        am=U.Meter(100000000)
        audit=Inquiry(O.Arena(am),am,'frozen')
        for row in rows:
            obs=next(t for t in wave if t['name']==row['name'])
            row['predictions']=forecast(audit,row.get('repair',row['first']),obs)
    # Independent frozen snapshots for reference sequence tests.
    refs=[]
    for obs in panel['refs']:
        m=U.Meter(10000000)
        a=O.Arena(m)
        s=Inquiry.restore(a,m,state)
        r=attempt(s,obs,False)
        r['predictions']=forecast(s,r,obs)
        r['total']=m.paid
        refs.append(r)
    return dict(logs=logs,refs=refs)


if __name__=='__main__':
    f=freeze()
    write('cp82_inquiry_freeze.json',f)
    results=[]
    for panel in f['panels']:
        data={}
        for mode in ARMS:
            r=data[mode]=cycle(panel,mode)
            rows=[z for w in r['logs'] for z in w['rows']]
            print(len(results),mode,sum(map(solved,rows)),sum(map(solved,r['refs'])),
                  sum(w['paid'] for w in r['logs'])+sum(x['total'] for x in r['refs']),
                  [x['name'] for x in rows if 'repair' in x],flush=True)
        results.append(data)
    write('cp82_inquiry_results.json',results)
