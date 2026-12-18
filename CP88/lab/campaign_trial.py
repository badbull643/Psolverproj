from continuous import *
from editor_test import conservative,commutes
from editor_adapt import sample5
from reuse_test import samples
from reuse_extra import extra
from editor_lab import World,requests
from learn_concept import save
from random import Random

def plans(a):
    rng=Random(27731)
    seed=start(a,load_c1(a))
    stream=[]
    sources=[]
    previous=set()
    for ix,tables in enumerate([list(conservative(4)),sample5(),extra(),samples(6,627)['minimum'],
                                samples(7,825)['minimum']]):
        w=World(a,tables)
        labels=(requests(load_c1(a),tables)[0],sum(1<<k for k,f in enumerate(tables) if not commutes(f)))
        items=[]
        for j,bad in enumerate(labels):
            qs,_,_=w.ask(seed,bad)
            for q in qs:
                i,k=[x.atom for x in q.args[1:]]
                pair=tables[i],tables[k]
                key=tuple(sorted(pair))
                if key in previous:continue
                previous.add(key)
                items.append((a.call('separate',*map(a.datum,pair)),j))
        rng.shuffle(items)
        sources.append(dict(panel=ix,tables=len(tables),generated=len(items),targets=[]))
        for t,j in items[:12]:
            stream.append(t)
            sources[-1]['targets'].append(j)
            # Unrelated total operation, target supplied only as full evaluations.
            n=len(tables[0])
            f=tuple(tuple(rng.randrange(n) for _ in range(n)) for _ in range(n))
            i,k,l=[rng.randrange(3) for _ in range(3)]
            side=rng.randrange(2)
            image=tuple(f[x[i]][f[x[k]][x[l]]] if side else f[f[x[i]][x[k]]][x[l]]
                        for x in product(range(n),repeat=3))
            stream.append(a.call('fit',a.datum(f),a.datum(image)))
    insist(len(set(stream))==len(stream))
    return stream,sources

def report(s):
    rows=[]
    totals=Counter()
    for ev in s.events:
        task,traces,edits,answer,summary=ev.args
        m=s.a.value(summary)
        totals.update(m)
        row=dict(task=task.op,counts=m)
        if m.get('solved'):
            row.update(answer=raw(answer),source=traces.args[-1].args[3].atom)
        rows.append(row)
    return dict(rows=rows,totals=dict(totals))

def run():
    a=Arena()
    stream,sources=plans(a)
    print(sources,flush=True)
    save('campaign_tasks.json',dict(stream=a.pack(a.seq(*stream)),sources=sources))
    results={}
    for order in ['original','reverse','shuffle']:
        tasks=stream[:]
        if order=='reverse':tasks.reverse()
        if order=='shuffle':Random(801).shuffle(tasks)
        results[order]={}
        for arm in ARMS:
            s=Session(a,arm,tasks)
            while s.todo:s.step()
            scores=report(s)
            results[order][arm]=scores
            print(order,arm,scores['totals'],flush=True)
            if order=='original' and arm=='shared':save('continuous_state.json',s.save())
    save('campaign_results.json',results)
if __name__=='__main__':run()
