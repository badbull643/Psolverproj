from bank import load,save
import csv
from collections import Counter
from statistics import median
def ms(Z,S,a,mode=sum):
    L=[Z[k+':'+a] for k in S]
    return [sum(map(mode,t))/1e6 for t in zip(*L)]
def r(v):return round(v,4)
def tab(name,L):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,L[0].keys(),lineterminator='\n');w.writeheader();w.writerows(L)
R=load('trial');T=load('trial_times');A=load('check_trial');Z=load('repeat_times')
groups={'all':list(A)}
for g in ['design','integer','ternary']:groups[g]=[k for k in A if k.startswith(g)]
groups['hard']=[k for k in A if R[k+':hybrid']['depth'] not in (0,1)]
groups['solved']=[k for k in A if A[k]['minimum']]
groups['all_shared']=[k for k in A if A[k]['ordinary'] and A[k]['minimum']<=2]
H=[];B=[]
for g,S in groups.items():
    print(g,len(S),'cover to minimum',Counter((A[k]['cover'],A[k]['minimum']) for k in S))
    print('separate sides',sum(all(A[k]['sides']) and not A[k]['joint'] for k in S),'opt reads',sum(A[k]['reads'][-1] or 0 for k in S),'cost improvements',sum((A[k]['reads'][A[k]['minimum']-1]>A[k]['reads'][-1]) for k in S if A[k]['minimum']))
    for a in ('packed','algebra','direct','learn','screen','hybrid','common','ordinary','lookup'):
        L=[R[k+':'+a] for k in S];co=sum((Counter(x['cost']) for x in L),Counter())
        d=dict(group=g,arm=a,n=len(S),solved=sum(bool(x['plan']) for x in L),ms=r(median(ms(T,S,a))),reads=sum(max(0,x['reads']) for x in L))
        for i,label in enumerate(('setup','search','verify')):d[label]=r(median(ms(T,S,a,lambda t:t[i])))
        for h in ('roots','child_tests','coverage_rows','fits','rows','conflicts','future'):d[h]=co[h]
        H.append(d)
        if g in ('all','integer','ternary','design'):print(a,d['solved'],d['ms'],d['reads'],co['roots'],co['fits'],co['conflicts'],co['future'])
    for i in (0,1):
        l,h=[ms(Z,S,a,lambda t:t[i]) for a in ('screen','hybrid')]
        diff=[x-y for x,y in zip(l,h)]
        rec=dict(group=g,price=['total','search'][i],screen=r(median(l)),hybrid=r(median(h)),wins=sum(x>0 for x in diff),saving=r(median(diff)),worst=r(min(diff)),best=r(max(diff)))
        B.append(rec);print(rec)
tab('score',H);tab('stability',B)
print('special',[(k,z['cover'],z['minimum']) for k,z in A.items() if z['minimum'] and z['cover']<z['minimum']])
print('separate',Counter(k.split('_')[1] for k,z in A.items() if all(z['sides']) and not z['joint']))
print('strict',Counter(k.split('_')[1] for k,z in A.items() if z['minimum'] and z['minimum']>2))
print('old',Counter((z['cover'],z['minimum']) for z in load('check_old').values()))
G=load('partial');V=load('gate');TT=load('gate_times');L=[]
for g,S in [('all',list(G))]+[(f'p{p}',[k for k in G if k.split('_')[1]==str(p)]) for p in range(4,8)]+[(f'd{d}',[k for k in G if k.split('_')[2]==str(d)]) for d in (42,70,93)]:
    d=Counter((x[2],bool(V[k+':first']['answer'])) for k in S for x in V[k+':first']['proof'])
    print(g,d)
    for a in ('first','direct','guided','quad'):
        l=[V[k+':'+a] for k in S]
        rec=dict(group=g,arm=a,n=len(S),solved=sum(bool(x['answer']) for x in l),ms=r(median(ms(TT,S,a))))
        for i,label in enumerate(('setup','search','verify')):rec[label]=r(median(ms(TT,S,a,lambda t:t[i])))
        L.append(rec)
    print([x['ms'] for x in L[-4:]])
tab('gate_score',L)
print('rescued',[k for k in G if V[k+':first']['answer'] and any(x[2]=='fallback' for x in V[k+':first']['proof'])])
print('generation',load('generation'))
