from study import *
import csv
def metrics(c,n):
    times=list(zip(*c['times']))
    a,b=times
    D=dict(labels=sum(a)/n,worst=max(a),edges=sum(b)/n,max_edges=max(b),glued=c['joins']/n)
    for j in budgets:
        x=c['budget'][str(j)]
        D.update({f'id{j}':x['identified'],f'left{j}':x['sum_remaining']/n,
            f'error{j}':sum(v for k,v in x.items() if k.startswith('errors_'))/(n*128),
            f'amb{j}':sum(v for k,v in x.items() if k.startswith('ambiguous_'))/(n*128)})
    return D
def summarize(file):
    q=load(file+'.json');cases=q['cases'];n=len(q['reps'])
    print(file,n,Counter(Counter(q['index']).values()),'pool graphs',len(set(map(str,q['extra']))),'pool behaviours',len(set(q['extra_scores'])),q['draws'])
    r={k:metrics(c,n) for k,c in cases.items()}
    r['random_mean']={k:statistics.mean(v[k] for a,v in r.items() if a.startswith('random')) for k in r['small']}
    with open(file+'_metrics.csv','w',newline='') as h:
        w=csv.DictWriter(h,['method',*r['small']]);w.writeheader()
        for k,v in r.items():w.writerow(dict(method=k,**v))
    for k in arms+['random_mean']:
        print(k,*(round(x,5) for x in r[k].values()))
    for k in arms:
        c=cases[k]
        print(k,'root',c['nodes'][0][:2],'depth',dict(sorted(Counter(t[0] for t in c['times']).items())) if k not in ['small'] else 'long')
    for k,b in [('glue','canonical'),('glue','pool'),('combined','pool')]:
        print(k,'vs',b,Counter((x[0]>y[0])-(x[0]<y[0]) for x,y in zip(cases[k]['times'],cases[b]['times'])))
    for arm in ['glue','pool','canonical','combined']:
        print('error8',arm,[(f,round(cases[arm]['budget']['8'].get('errors_'+f,0)/(n*32),5)) for f in q['draws']])
    for k in ['glue','combined']:
        c=cases[k]
        print(k,'over4',sum(e>4 for x,e,y,z in c['nodes']),'pathN',sum(a for a,b in c['times']))
if __name__=='__main__':
    for key in ['dev','main']:summarize(key)
