from bank import *
from collections import Counter
from statistics import median
import csv,ast
def table(n,L):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,L[0].keys(),lineterminator='\n');w.writeheader();w.writerows(L)
I=load('inputs');R=load('plans');T=load('times');E=load('exact');H=load('delayed');S=load('second_times');J=load('lazy_results');M=load('coefficients');W=load('coeff_times')
G={'all':list(I)}
for g in ('design','integer','choice'):G[g]=[k for k in I if k.startswith(g)]
G['raw_fail']=[k for k in I if not E[k]['raw']]
G['solved']=[k for k in I if E[k]['ordinary']]
G['new']=[k for k in G['solved'] if not E[k]['raw']]
L=[];B=[]
for k,D in I.items():
    e=E[k];a=R[k+':learn']['plan'];ops=sorted({ast.literal_eval(f)[0] for f in e['roots']})
    B.append(dict(case=k,raw=e['raw'],root=e['ordinary'],either=H[k],free=e['free'],valid_tests=sum(map(len,e['roots'].values())),viable=' '.join(ops),selected=a[0][0][0] if a and a[0] else '-',necessary=ops[0] if len(ops)==1 and not e['raw'] else '-',separate=len(e['separate'])))
table('capability',B)
for g,U in G.items():
    print(g,len(U),*[sum(bool(z) for z in Y) for Y in [[E[k]['raw'] for k in U],[E[k]['ordinary'] for k in U],[H[k] for k in U],[E[k]['free'] for k in U]]])
    Z={'exhaust','bisect','learn'}
    for a in ('raw','packed','exhaust','bisect','coverage','learn','free','lookup'):
        A=[R[k+':'+a] for k in U];C=sum((Counter(w['cost']) for w in A),Counter())
        def total(t,fn=sum):
            return round(median(sum(fn(x) for x in row) for row in zip(*(T[t][k+':'+a] for k in U)))/1e6,4)
        row=dict(group=g,arm=a,n=len(A),solved=sum(bool(z['plan']) for z in A),ms=total('primary'),reads=sum(max(z['reads'],0) for z in A),ops=sum(max(z['ops'],0) for z in A))
        for i,h in enumerate(['setup','search','check']):row[h]=total('primary',lambda t:t[i])
        if a in Z:
            dom={'_'.join(k.split('_')[-3:-1]) for k in U}
            row['shared']=round(median(sum(sum(T['shared'][k+':'+a][j]) for k in U)+sum(T['compilation'][b][j] for b in dom) for j in range(3))/1e6,4)
        else:row['shared']=''
        for h in 'features eval roots children pairs rows conflicts pruned reuse projected scans'.split():row[h]=C[h]
        L.append(row)
    print('ms',[z['ms'] for z in L[-8:]],'shared',[z['shared'] for z in L[-8:] if z['shared']])
    print('rerun',*[round(median(sum(t) for t in zip(*(S['trial'][k+':'+a] for k in U)))/1e6,3) for a in ['bisect','learn','lazy']])
table('score',L)
print('generation',T['generation'])
print('necessary',Counter(z['necessary'] for z in B if z['case'] in G['new']))
print('selected',Counter(z['selected'] for z in B if z['case'] in G['new']))
print('separate only',sum(bool(z['separate']) and not z['root'] for z in B))
print('certified affine',sum(bool(r['plan']) for k,r in M.items() if k.endswith(':skip')))
print('max coefficient',max(abs(z) for k,r in M.items() if r['plan'] and r['plan'][0] for z in r['plan'][0][:2]))
print('widths',max(abs(z) for k,r in M.items() if r['plan'] and r['plan'][0] for z in r['plan'][0]),max(abs(z) for k,r in M.items() if k.endswith(':skip') for t in r['trace'] for z in t[:2]))
print('elapsed direction expansion',sum(len(r['tree_errors']) for r in load('extension').values()))
