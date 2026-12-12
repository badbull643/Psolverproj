import csv, time, itertools, statistics, json
from check import read, feasible, hull

def tables(a,b,z):
    if not z:
        yield ()
        return
    for i,(c,d) in enumerate([(a+z[:1],b),(a,b+z[:1])]):
        if feasible(c,d):
            for row in tables(c,d,z[1:]):
                yield (i,)+row

def run():
    start=time.perf_counter()
    inp=read('inputs')
    with open('predictions.csv') as f: data=list(csv.DictReader(f))
    out=[]; all_tables={}; options=[]
    for k in sorted(set(r['case'] for r in data)):
        X,m,Y=inp[k]
        a,b=[hull([tuple(x) for x,y in zip(X,Y) if y==w]) for w in (1,2)]
        rows=[r for r in data if r['case']==k and not r['forced']]
        z=[(int(r['x']),int(r['y'])) for r in rows]
        assert sorted(z)==z
        L=list(tables(a,b,z))
        all_tables[k]=dict(points=z,labels=L)
        def settled(q,v):
            group=[l for l in L if l[q]==v]
            assert group
            return sum(len(set(c))==1 for c in zip(*group))
        scores=[]
        for q,r in enumerate(rows):
            s0,s1=settled(q,0),settled(q,1)
            scores.append(dict(case=k,x=z[q][0],y=z[q][1],tables=len(L),tables1=sum(l[q] for l in L),if0=s0,if1=s1,guarantee=min(s0,s1)))
        def best(f):return min(range(len(rows)),key=f)
        choices={name:best(lambda j:abs(float(rows[j][name])-.5)) for name in ['p1','p1_x10']}
        choices['table_balance']=best(lambda j:abs(2*scores[j]['tables1']-len(L)))
        choices['maximin']=best(lambda j:-scores[j]['guarantee'])
        truth=tuple(int(r['truth']) for r in rows)
        assert truth in L
        for q,s in enumerate(scores):
            s.update(answer=truth[q],actual=s['if'+str(truth[q])],picked=' '.join(name for name,j in choices.items() if j==q))
        out.extend(scores)
        options.append([s["actual"] for s in scores if s["guarantee"]==max(t["guarantee"] for t in scores)])
    with open("tables.json","w") as f:json.dump(all_tables,f,sort_keys=True)
    sums=[sum(s) for s in itertools.product(*options)]
    print("maximin tie combinations",len(sums),min(sums),max(sums),statistics.mean(sums))
    with open('questions.csv','w',newline='') as f:
        w=csv.DictWriter(f,out[0].keys(),lineterminator='\n');w.writeheader();w.writerows(out)
    for key in list(choices)+['random']:
        picked=[s for s in out if key=='random' or key in s['picked'].split()]
        def total(field):
            return sum(statistics.mean(s[field] for s in picked if s['case']==k) for k in sorted(set(r['case'] for r in data)))
        print(key,total('guarantee'),total('actual'))
    print('seconds',time.perf_counter()-start)
if __name__=='__main__':run()
