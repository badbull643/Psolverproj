"""Post hoc audits of recovered sets and reading-price arithmetic."""
from pathlib import Path
from statistics import mean
import math,csv,json
def load(f):return json.loads(Path(f+'.json').read_text())
P=load('locked');T=load('truth')
rows=list(csv.DictReader(open('cases.csv')))
for family in ['braid','votes']:
    for j,n in enumerate([128,1024]):
        for arm in ['info','cost','guard','pick','greedy']:
            matches=0
            for i,a in enumerate(T):
                if a['family']!=family:continue
                p=P[2*i+j];tree=p['models'][p['choice'][arm]]
                def recovered(t,path):
                    if len(t)==8:
                        if family=='braid':return set(path)=={0,1,2}
                        return len(path)==2 and min(path)<3<=max(path)<6
                    return all(recovered(q,path+[a['columns'][t[0]]]) for q in t[1:])
                matches+=recovered(tree,[])
            print(family,n,arm,matches)
labels=mean(sum(q['cost']) for q in T)
for n in (128,1024):
    for arm,m in [('guard',2),('info',1.5),('pick',1.5),('cost',1)]:
        gain=mean(float(r['saving']) for r in rows if r['arm']==arm and int(r['n'])==n)
        price=n*m*(labels+12)
        print('cost',n,arm,'total',price,'extra',price-n*labels,'break-even',math.ceil(price/gain),math.ceil((price-n*labels)/gain))
