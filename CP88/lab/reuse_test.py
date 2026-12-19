"""Frozen policy replay. Account for choice as well as search."""
from reuse_lab import *
from collections import defaultdict
import sys

def samples(n,seed):
    rng=Random(seed)
    noisy={}
    conservative_bank={}
    varied={}
    for _ in range(64):
        order=rng.sample(range(n),n)
        perm=[order.index(i) for i in range(n)]
        minimum=table(n,lambda i,j:order[min(perm[i],perm[j])])
        add=table(n,lambda i,j:order[(perm[i]+perm[j])%n])
        i,j=rng.sample(range(n),2)
        noisy[minimum]=None
        noisy[table(n,lambda x,y:((i if minimum[i][j]==j else j) if (x,y)==(i,j) else minimum[x][y]))]=None
        conservative_bank[table(n,lambda x,y:rng.choice([x,y]))]=None
        delta=rng.randrange(1,n)
        varied[add]=None
        varied[table(n,lambda x,y:(add[i][j]+delta)%n if (x,y)==(i,j) else add[x][y])]=None
        varied[table(n,lambda x,y:rng.randrange(n))]=None
    return dict(uniform=list(conservative_bank),minimum=list(noisy),mixed=list(varied))

def panel(a,tables,seed):
    w=World(a,tables)
    labels=[requests(load_c1(a),tables)[0],sum(1<<k for k,t in enumerate(tables) if not commutes(t))]
    qs={}
    for j,bad in enumerate(labels):
        tasks,_,_=w.ask(seed,bad)
        for task in tasks:
            _,x,y=task.args
            key=tuple(sorted([x.atom,y.atom]))
            if key not in qs:qs[key]=(task,j)
    return list(qs.values())

class LocalWorld:
    def __init__(self,a):
        self.a=a
        self.bank={}
    def resolve(self,g,i,j,stats):
        if g not in self.bank:
            self.bank[g]=laws(self.a,g)
            stats['built']+=1
            stats['equations_generated']+=len(self.bank[g])
        for law in self.bank[g]:
            stats['law_comparisons']+=1
            if self.obs.inspect(law,stats) in (1,2):return law
        return None

def trial(a,run,model,style):
    memory=list(a.unpack(read('editor_bank.json')).args)
    trees={k:a.unpack(v['tree']) for k,v in model['trees'].items()}
    evidence=a.unpack(model['evidence']).args
    world=LocalWorld(a)
    totals=Counter()
    receipts=[]
    for task,pair in run:
        sel=Counter()
        obs=Observation(a,pair)
        world.obs=obs
        world.tables={k.atom:t for k,t in zip(task.args[1:],pair)}
        start_time=perf_counter()
        selected=style in ('frozen','recent')
        if style in trees:
            selected=bool(decide(trees[style],obs,None,sel))
        answer=None
        if style in ('one','library'):
            options=evidence if style=='library' else (trees['expanded'].args[0].args[0],)
            for t in options:
                if obs.inspect(t,sel) in (1,2):
                    answer=t
                    break
        if answer is not None:
            r=dict(solved=True,law=raw(answer),phase='library',stats=Counter())
        else:
            r=solve(world,task,'compose',memory if selected else [])
        if style=='recent' and r['solved']:
            p=r['program']
            if p in memory:memory.remove(p)
            memory=[p]+memory[:3]
        totals['time']+=perf_counter()-start_time
        # Independent checker separate from timed route. A distinguishing
        # equation must give opposite Boolean values on the actual task.
        if r['solved']:
            t=make(a,r['law'])
            insist(interpret(t,pair[0])!=interpret(t,pair[1]))
        s=r['stats']
        row=dict(selected=selected,solved=r['solved'],phase=r.get('phase'),
                 law=r.get('law'),choice=dict(sel),search=dict(s))
        receipts.append(row)
        totals.update({'choice_'+k:v for k,v in sel.items()})
        totals.update({'search_'+k:v for k,v in s.items()})
        totals['solved']+=int(r['solved'])
        totals['selected']+=int(selected)
        totals['queries']+=1
        totals['pairs']+=sel['pairs']+s['pairs']
        totals['reads']+=sel['cell_reads']+sel['profile_reads']+s['cell_reads']
        totals['direct']+=int(answer is not None)
    return totals,receipts

def main():
    a=Arena()
    seed=start(a,load_c1(a))
    model=read('reuse_model.json')
    data=[]
    unique=set()
    for k in range(4):
        for name,tables in samples(6,2541+k).items():
            rows=panel(a,tables,seed)
            for q,j in rows:
                _,x,y=q.args
                pair=(tables[x.atom],tables[y.atom])
                key=tuple(sorted(pair))
                if key in unique:continue
                unique.add(key)
                data.append((name,j,q,pair))
            print(k,name,len(rows),len(data),flush=True)
    run=[(q,pair) for name,j,q,pair in data]
    results={}
    for style in ['cold','frozen','recent','cheap','expanded','one','library']:
        # A clean B arena and compiled-law cache per arm. Setup shared task
        # construction and model loading are excluded. Generator setup charged.
        b=Arena()
        rr=[(b.unpack(a.pack(q)),pair) for q,pair in run]
        compile_law.cache_clear()
        totals,rows=trial(b,rr,model,style)
        elapsed=totals.pop('time')
        print(style,dict(totals),round(elapsed,3),flush=True)
        results[style]=dict(totals=dict(totals),rows=rows)
    save('use_test.json',dict(tasks=[[name,j,pair] for name,j,q,pair in data],arms=results))
if __name__=='__main__':main()
