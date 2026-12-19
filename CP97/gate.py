"""Follow-up: synthesize a decision to keep or revise the whole partition."""
import argparse
from refine import (Arena, Bench, HERE, Random, dataset, evaluate, execute,
                    expressions, fresh, json, observe, order, overhead, restore,
                    size, training, use)
from compare import saved

FAMILIES=('uniform','minimum','mixed')
FIELDS=('solved','checks','reads')


def choose(gate,history):
    return evaluate(gate,{k:history[k] for k in FIELDS})>0


def account(gate,row):
    active=choose(gate,row['past'])
    chosen=row['revise' if active else 'keep']
    # Retain instrumentation charges even if the rule is subsequently skipped.
    return active,chosen['solved'],chosen['cost']+size(gate)+(0 if active else row['tracking'])


def episode(a,pool,base,program,prior,targets,seed):
    old,p,q=base
    n=len(pool)
    plan,price=use(pool,*base,order(n,seed))
    past=Bench(a,prior,pool)
    hist=observe(past,plan)
    summary=past.run(plan,price)[0]
    revised=execute(old,hist,program)
    deploy=order(n,seed+10000)
    bench=Bench(a,targets,pool)
    row=dict(seed=seed,past=summary,tracking=overhead(program,0,summary['checks']))
    for tag,labels in [('keep',old),('revise',revised)]:
        ids,bill=use(pool,labels,p,q,deploy)
        if tag=='revise':
            bill+=overhead(program,n,summary['checks'])
        row[tag]=bench.run(ids,bill)[0]
    return row


def fit(a,rows):
    floor=sum(r['keep']['solved'] for r in rows)
    seen={}
    for expr in expressions(a,FIELDS,98000,2):
        decisions,hits,cost=zip(*(account(expr,r) for r in rows))
        if decisions in seen:continue
        seen[decisions]=((max(0,floor-sum(hits)),sum(cost)/max(1,sum(hits)),size(expr)),expr)
    return min(seen.values(),key=lambda pair:pair[0])[1],len(seen)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    a=Arena()
    cal,small,large=dataset(a)
    pool=cal.pool
    program=saved(a)
    base=restore(a,pool)
    archive=cal.tasks+small.tasks
    used={frozenset(t.args) for t in archive+large.tasks}
    for past,next_tasks in training(a)[-1]:
        used.update(frozenset(t.args) for t in past+next_tasks)
    rows=[]
    for i in range(6):
        bank=Random(98100+i).sample(archive,24)
        rows.append(episode(a,pool,base,program,bank[:12],bank[12:],98200+i))
    for i in range(4):
        for j,f in enumerate(FAMILIES):
            seed=98300+i*3+j
            bank=fresh(a,4+i%2,seed,f,48,used)
            rows.append(episode(a,pool,base,program,bank[:12],bank[12:],seed))
    gate,count=fit(a,rows)
    from refine import raw
    print('gate',raw(gate),'patterns',count,flush=True)
    # Disjoint unordered pairs for this follow-up, including prior histories.
    for i in range(4):
        for f in FAMILIES:
            fresh(a,6,962000+i,f,36,used)
    for i in range(4):
        for j,f in enumerate(FAMILIES):
            fresh(a,6,97700+3*i+j,f,48,used)
    tests=[]
    for i in range(4):
        for j,f in enumerate(FAMILIES):
            seed=98400+i*3+j
            tasks=fresh(a,6,seed,f,48,used)
            tests.append(dict(family=f,**episode(a,pool,base,program,tasks[:12],tasks[12:],seed)))
    repeated=[]
    for i in range(12):
        prior=Random(98500+i).sample(archive,12)
        repeated.append(episode(a,pool,base,program,prior,large.tasks,98600+i))
    for label,events in [('train',rows),('new',tests),('archive',repeated)]:
        for e in events:
            active,hits,cost=account(gate,e)
            e['gate']=dict(active=active,solved=hits,cost=cost)
        print(label,sum(e['gate']['active'] for e in events),
              {k:[sum(e[k][s] for e in events) for s in ('solved','cost')]
               for k in ('keep','revise','gate')},flush=True)
    file=HERE/'gate.json'
    content=json.dumps(dict(gate=raw(gate),state=a.pack(gate),patterns=count,
                            train=rows,new=tests,archive=repeated),separators=(',',':'))+'\n'
    if args.verify:
        if content!=file.read_text():raise ValueError('gate mismatch')
    else:file.write_text(content)


if __name__=='__main__':
    main()
