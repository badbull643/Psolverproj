from editor_test import *
from random import Random

def sample5():
    rng=Random(563)
    n=5
    tables={}
    for _ in range(1024):
        order=rng.sample(range(n),n)
        law=table(n,lambda i,j:i if order[i]<order[j] else j)
        tables[law]=None
        i,j=rng.sample(range(n),2)
        tables[table(n,lambda x,y:law[x][y] if (x,y)!=(i,j) else (i if law[i][j]==j else j))]=None
        tables[table(n,lambda x,y:rng.choice([x,y]))]=None
    for k in (0,1):tables[table(n,lambda x,y:(x,y)[k])]=None
    return list(tables)

def adapt(w,qs,bank):
    memory=list(bank)
    rows=[]
    counts=Counter()
    for q in qs:
        r=solve(w,q,'compose',memory)
        if r['solved']:
            p=r['program']
            counts['solved']+=1
            counts[r['phase']]+=1
            if p in memory:memory.remove(p)
            memory.insert(0,p)
            memory=memory[:4]
        counts.update(r['stats'])
        rows.append(serial(w.a,r))
    return dict(totals=dict(counts),rows=rows)

def main():
    a=Arena()
    c1=load_c1(a)
    seed=start(a,c1)
    bank=a.unpack(read('editor_bank.json')).args
    g=a.unpack(read('edited_generator.json'))
    full=next(p for x in primitives(a,seed) for y in primitives(a,seed) for z in primitives(a,seed)
              if len({x,y,z})==3 for p in [compose_editor(a,x,compose_editor(a,y,z))]
              if execute(a,p,seed,Counter()) is g)
    tables=sample5()
    print('sample',len(tables),flush=True)
    w=World(a,tables)
    labels=[requests(c1,tables)[0],sum(1<<k for k,t in enumerate(tables) if not commutes(t))]
    rows=[]
    for name,bad in zip(('C1','commuting'),labels):
        qs,mixed,err=w.ask(seed,bad)
        print(name,len(qs),mixed,err,bad.bit_count(),flush=True)
        panel=dict(name=name,mixed=mixed,minimum_errors=err,negatives=bad.bit_count(),n=len(tables))
        for order in ['original','shuffled']:
            if order=='shuffled':Random(97).shuffle(qs)
            row=dict(requests=[a.pack(q) for q in qs])
            for label,mem in [('cold',()),('frozen',bank),('full',[full]),('recent',bank)]:
                result=adapt(w,qs,mem) if label=='recent' else sweep(w,qs,'compose',mem)[0]
                replay(a,w,qs,result['rows'],bad)
                row[label]=result
                print(order,label,result['totals'],flush=True)
            panel[order]=row
        rows.append(panel)
    save('editor_adapt.json',rows)
if __name__=='__main__':main()
