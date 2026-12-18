"""Live CP97 updates. Every completed batch informs only later requests."""
import argparse
from pathlib import Path
from refine import (Arena, Bench, HERE, changes, dataset, decode_partition, execute,
                    fresh, json, materialize, observe, order, overhead, restore,
                    size, use)
from compare import saved
from gate import choose, FAMILIES
from check import digest
from continue_lab import task_from_json


def controller(a):
    return a.unpack(json.loads((HERE/'gate.json').read_text())['state'])


def step(bench,labels,p,q,program,gate,mode,seed,update):
    plan,bill=use(bench.pool,labels,p,q,order(len(labels),seed))
    score,rows,_=bench.run(plan,bill)
    active=False
    fee=0
    after=labels
    if update and mode!='keep':
        active=mode=='revise' or choose(gate,score)
        fee=overhead(program,len(labels) if active else 0,score['checks'])
        if mode=='gate':
            fee+=size(gate)
        if active:
            hist=observe(bench,plan)
            after=execute(labels,hist,program)
    result=dict(score=score,active=active,update_cost=fee,cost=score['cost']+fee,
                changes=changes(labels,after))
    return after,result,rows


def campaign(verify):
    a=Arena()
    cal,small,large=dataset(a)
    pool=cal.pool
    base,p,q=restore(a,pool)
    program,gate=saved(a),controller(a)
    used={frozenset(t.args) for b in (cal,small,large) for t in b.tasks}
    for i in range(4):
        for f in FAMILIES:
            fresh(a,6,962000+i,f,36,used)
    for start in (97700,98400):
        for i in range(12):
            fresh(a,6,start+i,FAMILIES[i%3],48,used)
    logs=[]
    controls=[]
    for s in range(6):
        states=dict.fromkeys(('keep','revise','gate'),base)
        alternatives={k:[base,0,0] for k in range(16)}
        for j in range(5):
            family=FAMILIES[(s+(j if s>=3 else 0))%3]
            seed=98700+5*s+j
            tasks=fresh(a,6,seed,family,36,used)
            bench=Bench(a,tasks,pool)
            item=dict(stream=s,block=j,seed=seed,family=family,arms={})
            for mode,before in states.items():
                states[mode],item['arms'][mode],_=step(
                    bench,before,p,q,program,gate,mode,seed+1000,j<4)
            logs.append(item)
            # Replay all possible schedules, including their downstream histories.
            for mask,(labels,hits,cost) in alternatives.items():
                action='revise' if mask & (1<<j) else 'keep'
                after,detail,_=step(bench,labels,p,q,program,gate,action,seed+1000,j<4)
                alternatives[mask]=[after,hits+detail['score']['solved'],cost+detail['cost']]
        actual=sum(1<<j for j,item in enumerate(logs[-5:]) if item['arms']['gate']['active'])
        assert states['gate']==alternatives[actual][0]
        assert sum(t['arms']['gate']['score']['solved'] for t in logs[-5:])==alternatives[actual][1]
        controls.append(dict(stream=s,chosen=actual,options=[
            dict(mask=k,hits=v[1],cost=v[2]) for k,v in alternatives.items()]))
    for label,block in [('stable',logs[:15]),('changing',logs[15:]),('all',logs)]:
        for mode in ('keep','revise','gate'):
            arm=[r['arms'][mode] for r in block]
            print(label,mode,sum(r['score']['solved'] for r in arm),sum(r['cost'] for r in arm),
                  'updates',sum(r['active'] for r in arm),flush=True)
    from statistics import mean
    matched=[[t for t in r['options'] if t['mask'].bit_count()==r['chosen'].bit_count()]
             for r in controls]
    print('Matched update count',sum(mean(t['hits'] for t in group) for group in matched),
          sum(mean(t['cost'] for t in group) for group in matched))
    out=HERE/'streams.json'
    content=json.dumps(dict(logs=logs,controls=controls),separators=(',',':'))+'\n'
    if verify:
        if out.read_text()!=content:raise ValueError('stream mismatch')
    else:out.write_text(content)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks',type=Path,nargs='?')
    parser.add_argument('--verify',action='store_true')
    parser.add_argument('--mode',choices=['keep','revise','gate'],default='revise')
    parser.add_argument('--state',type=Path)
    parser.add_argument('--save',type=Path)
    parser.add_argument('--seed',type=int,default=99000)
    args=parser.parse_args()
    if not args.tasks:
        return campaign(args.verify)
    a=Arena()
    pool=dataset(a)[0].pool
    labels,p,q=restore(a,pool)
    program=saved(a)
    if args.state:
        stored=json.loads(args.state.read_text())
        if stored['pool']!=digest(a,pool):raise ValueError('wrong equation pool')
        labels=decode_partition(a.unpack(stored['classes']),pool)
    batches=json.loads(args.tasks.read_text())
    if not batches or any(not isinstance(batch,list) or not batch or
                          any(r['kind']!='separate' for r in batch) for batch in batches):
        raise ValueError('expected a nonempty array of nonempty separate batches')
    for i,batch in enumerate(batches):
        bench=Bench(a,[task_from_json(a,r) for r in batch],pool)
        labels,result,rows=step(bench,labels,p,q,program,controller(a),args.mode,
                                args.seed+i,i+1<len(batches) or args.save is not None)
        from refine import raw
        print(json.dumps(dict(batch=i,result=result,
                              equations=[None if k is None else raw(pool[k]) for k,_,_ in rows])))
    if args.save:
        graph=materialize(a,pool,program,labels)
        args.save.write_text(json.dumps(dict(pool=digest(a,pool),classes=a.pack(graph)),
                                        separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
