"""Meter relation discovery and recheck old programs after each restoration."""
from cp82_experiment import (U,O,L,CAP,Invalid,attempt,forecast,solved,write,hashlib,ROOT)
from cp82_inquiry import freeze as prior, ORACLES, PROBES
from psolve.b_relations import Relations,identity
from psolve.b_generations import certify


def freeze():
    f=prior()
    f['arms']=['relations']
    for p in ['cp82_theory.py','full_engine/psolve/b_relations.py']:
        f['hashes'][p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    return f


def run(panel):
    known={}
    state=None
    logs=[]
    for g,wave in enumerate(panel['waves']):
        m=U.Meter(100000000)
        a=O.Arena(m)
        s=Relations.restore(a,m,state) if state else Relations(a,m,'full')
        s.generation=g
        rows=[]
        remaining=list(wave)
        while remaining:
            job=s.order(remaining)
            obs=remaining.pop(job.args[0].atom)
            r=attempt(s,obs,False)
            log=dict(name=obs['name'],job=a.pack(job),first=r,expanded=s.expanded)
            if 'program' in r:
                p=a.unpack(r['program'])
                exp=s.inspect(p,PROBES)
                pt=a.value(exp.args[0])
                m.pay('inquiry_oracle')
                y=ORACLES[obs['name']](*pt)
                challenge=(*pt,y)
                log.update(experiment=a.pack(exp),challenge=challenge)
                try:
                    ok=L.run(m,p,pt)==y
                except Invalid:
                    ok=False
                if not ok:
                    r=attempt(s,dict(train=[challenge,*obs['train']],name=obs['name']),False)
                    log['repair']=r
                else:
                    log['challenge_proof']=certify(a,m,p,challenge)
            if 'program' in r:
                p=a.unpack(r['program'])
                s.learn(p,a.unpack(r['edit'][0]) if r['edit'] else None)
                known[obs['name']]=(r['program'],obs)
            rows.append(log)
        claims=[a.pack(x) for x in s.discover()]
        state=s.snapshot()
        # External retention evaluation uses a separate process state and meter.
        am=U.Meter(10000000)
        b=O.Arena(am)
        audit=Relations.restore(b,am,state)
        retention={}
        for name,(wire,obs) in known.items():
            p=b.unpack(wire)
            assert p in audit.models
            result=forecast(audit,dict(program=wire),obs)
            retention[name]=all(r['proof'] for r in result)
            for row in rows:
                if row['name']==name:
                    row['predictions']=result
        for row in rows:
            row.setdefault('predictions',[])
        logs.append(dict(rows=rows,retention=retention,claims=claims,state=state,
                         paid=m.paid,ledger=dict(m.count)))
    refs=[]
    for obs in panel['refs']:
        m=U.Meter(10000000)
        s=Relations.restore(O.Arena(m),m,state)
        r=attempt(s,obs,False)
        r['predictions']=forecast(s,r,obs)
        r['total']=m.paid
        refs.append(r)
    return dict(logs=logs,refs=refs)


if __name__=='__main__':
    f=freeze()
    write('cp82_theory_freeze.json',f)
    results=[]
    for panel in f['panels']:
        z=run(panel)
        rows=[r for w in z['logs'] for r in w['rows']]
        print(sum(map(solved,rows)),sum(map(solved,z['refs'])),
              sum(w['paid'] for w in z['logs'])+sum(r['total'] for r in z['refs']),
              [len(w['claims']) for w in z['logs']],
              [r['name'] for r in rows if not solved(r)],flush=True)
        results.append(z)
    write('cp82_theory_results.json',results)
