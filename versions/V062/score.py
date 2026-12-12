from fit import *
from collections import Counter
from statistics import geometric_mean as gm
import csv
def table(name,R):
    with open(name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(R[0]));w.writeheader();w.writerows(R)
def describe(proof,n):
    V=Counter()
    if proof[0]=='no':
        V.update('mod'+str(b[1]) if b[0]=='mod' else b[0] for b in proof[1].values())
    return {k:V[k] for k in ['cut','part','mod2','mod3','mod4','mod8']}
def main():
    model=read('model.json');cases=read('test.json');meta=read('meta.json')[72:];R=[];timing=[];start=now();proofs=[]
    for i,(n,A) in enumerate(cases):
        t=now();s,fee=choose(model,n,A);T={'choose':now()-t}
        D={};B={};case={};m=meta[i]
        for arm in arms:
            d,p,T[arm]=run(n,A,arm)
            B[arm]=p
            c=d.pop('c')
            case[arm]=dict(**d,**{k:c.get(k,0) for k in ['states','scan','branch','hit','index','tries2','tries8','tries3','parts','flood','init','xor','entries','inspect','restart','stored','search']},**describe(p,n))
        assert len(set(p[0] for p in B.values())-{'cap'})==1
        proofs.append(B);timing.append(T)
        for tag,k in [(r,r) for r in arms]+[('fixed',model['fixed']),('learn',s)]:
            a=case[k].copy();a['fee']=fee if tag=='learn' else 0;a['cost']+=a['fee']
            R.append(dict(id=i,family=m['family'],rep=m['rep'],n=n,m=len(A),method=tag,action=k,**a))
        if i%12==11:print('scored',i+1,flush=True)
    S=[]
    for f in ['all']+list(dict.fromkeys(q['family'] for q in R)):
        for k in arms+['fixed','learn']:
            Q=[q for q in R if q['method']==k and f in ('all',q['family'])]
            H=[q for q in Q if q['answer']!='cap']
            G=[q for q in Q if all(z['answer']!='cap' for z in R if z['id']==q['id'])]
            S.append(dict(family=f,method=k,gm=round(gm(q['cost'] for q in Q),5),yes=sum(q['answer']=='yes' for q in Q),no=sum(q['answer']=='no' for q in Q),caps=len(Q)-len(H),common=len(G),common_gm=round(gm(q['cost'] for q in G),5) if G else 0,**{p:sum(q[p] for q in Q) for p in ['cost','states','bill','size','part','mod2','mod3','mod4','mod8']}))
    table('summary.csv',S);table('cases.csv',R);write('proofs.json',proofs);write('score_ns.json',dict(total=now()-start,times=timing))
    for r in S[:11]:print(r['method'],r['gm'],r['caps'],r['common_gm'])
if __name__=='__main__':main()
