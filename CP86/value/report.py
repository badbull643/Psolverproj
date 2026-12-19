"""Tabulate all arms, including zero activity and training diagnostics."""
import json
import sys
from collections import Counter


def table(r):
    print(r['name'],'training work',sum(c for pair in r['raw'] for _,c,_ in pair))
    print('arm wins work probes fees flips delegate fit validation')
    base = r['outcomes']['global']
    for arm,rows in r['outcomes'].items():
        if len(rows)!=len(r['test']):
            raise ValueError('missing result')
        log = r['log'].get(arm,{})
        validation = sum(z[4]+sum(z[2].values()) for pair in log.get('validation',[]) for z in pair)
        counters = Counter()
        for (j,d,m,s,c,_),b in zip(rows,base):
            if not (0 <= c <= c+sum(m.values()) <= r['cap']):
                raise ValueError('invalid charge')
            counters.update(dict(wins=s=='ok', work=c+sum(m.values()),probes=m.get('count',0),
                                 fees=sum(m.values()),flips=j!=b[0],delegate=d==1))
        print(arm,*(counters[x] for x in 'wins work probes fees flips delegate'.split()),
              sum(log.get('fit',{}).values()),validation)
    for arm,log in r['log'].items():
        if 'rules' in log:
            print(arm,'rules',len(log['rules']),'mask lengths',sorted(Counter(x[2] for x in log['accepted']).items()))
    print('wins vs priced preferences',r['log']['wins']['preferences'],r['log']['priced']['preferences'])


if __name__=='__main__':
    with open(sys.argv[1]) as f:
        records = list(map(json.loads,f))
    if [r['name'] for r in records]!=['bool720','bool2880','seq0','seq85','seq185']:
        raise ValueError('incomplete study')
    for r in records:
        table(r)
