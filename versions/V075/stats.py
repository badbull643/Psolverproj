from bank import *
from collections import Counter
from statistics import median
import csv
def table(name,L):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(L[0]),lineterminator='\n');w.writeheader();w.writerows(L)
I=read('inputs');T=read('timings');F=read('support');E=read('exact');R=read('plans')
C={}
def forced(Y,U):return sum(w.bit_count()>1 and z.bit_count()==1 for w,z in zip(Y,U))
for k,(p,m,Y) in I.items():
    A=F[k+':interval'];B=F[k+':hall'];Q,D=E[k]
    C[k]=dict(case=k,n=len(Y),amb=sum(z.bit_count()>1 for z in Y),box=len(A[1]),hall=len(B[1]),roots=len(Q),boxforced=forced(Y,A[0]),hallforced=forced(Y,B[0]),treeforced=forced(Y,D),extraedges=sum(w.bit_count()-z.bit_count() for w,z in zip(A[0],B[0])),tightened=sum(w.bit_count()-z.bit_count() for w,z in zip(Y,B[0])))
table('cases',list(C.values()))
G={'all':list(I),'design':[k for k in I if k.startswith('design')],'mixed':[k for k in I if k.startswith('mixed')],'solved':[k for k in I if C[k]['roots']],'rejected':[k for k in I if not C[k]['roots']]}
L=[]
for g,S in G.items():
    U=[k for k in S if C[k]['roots']]
    print(g,len(S),'solved',len(U),'interval feasible',sum(C[k]['box']>0 for k in S),'hall feasible',sum(C[k]['hall']>0 for k in S))
    print('solved',[(h,sum(C[k][h]>0 for k in U),sum(C[k][h] for k in U)) for h in ('amb','boxforced','hallforced','treeforced','extraedges','tightened')])
    print('hall vs tree',Counter((bool(C[k]['hallforced']),bool(C[k]['treeforced'])) for k in U))
    for a in ('packed','screen','hybrid','interval','hall','flow','lookup'):
        Z=[R[k+':'+a] for k in S];cost=sum((Counter(z['cost']) for z in Z),Counter())
        def f(fn):return round(median(sum(fn(y) for y in col) for col in zip(*(T['trial'][k+':'+a] for k in S)))/1e6,4)
        d=dict(group=g,arm=a,n=len(S),solved=sum(bool(z['plan']) for z in Z),ms=f(sum),reads=sum(max(z['reads'],0) for z in Z))
        for j,h in enumerate(['setup','inference','other','verify']):d[h]=f(lambda z:z[j])
        for h in ('roots','fits','coverage_rows','child_tests','prescan','tried','boxes','subsets','augment','vectors'):d[h]=cost[h]
        d['analysis_ms']=round(median(map(sum,zip(*(T['analysis'][k+':'+a] for k in S))))/1e6,4) if a in ('interval','hall','flow') else ''
        L.append(d)
    print('times',[z['ms'] for z in L[-7:]])
table('score',L)
print('distinct',len(set(map(str,I.values()))),'generation',T['gen'])
print('strict hall',[(k,z['extraedges'],z['hallforced']-z['boxforced']) for k,z in C.items() if z['extraedges'] and z['hall']][:15])
print('multiquota',Counter((bool(z['hallforced']),z['hall']>1) for z in C.values() if z['roots']))
print('cases with new fixes',Counter(k.split('_')[1] for k,z in C.items() if z['hallforced'] and z['roots']))
print('examples',[z for k,z in C.items() if k.startswith('mixed') and z['hallforced'] and z['roots']][:3])
