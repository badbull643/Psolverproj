"""Locked policies scored on the entire finite law. Every leaf receives a raw execution test."""
from learn import read,write,build
import csv,math
from statistics import mean
from time import perf_counter_ns as now
from fractions import Fraction
def table(p,L):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
def walk(tree,x):
    seen=[]
    while len(tree)==3:
        i=tree[0];assert i not in seen and 0<=i<12
        seen.append(i);tree=tree[1+((x>>i)&1)]
    assert len(seen)<=3 and len(tree)==8
    return len(seen),tree
def execute(C,x,i,index,seq):
    # Independent parity orientations obtained from a deterministic test pattern.
    inputs=[]
    for j,c in enumerate(C):
        r=(x*1709+index*527+i*61+j*979)%(1<<(c-1))
        inputs.append(2*r+((r.bit_count()&1)^(j==i)))
    bill=0
    for j in seq:
        observed=[(inputs[j]>>k)&1 for k in range(C[j])]
        bill+=len(observed)
        if sum(observed)%2:
            assert i==j and sum(a<<k for k,a in enumerate(observed))==inputs[i]
            return bill
    assert False
def score(tree,a,index):
    C=a['cost'];tot=clue=ver=brier=tv=top=confidence=gap=leaves=cnt=0
    L={}
    for x,w in a['worlds']:
        d,p=walk(tree,x)
        if id(p) not in L:L[id(p)]=[d,p,x,[0]*8]
        b=L[id(p)][-1]
        for i,v in enumerate(w):b[i]+=v
    for d,p,x,b in L.values():
        m=sum(b);s=sum(p);assert m and s
        tot+=m;clue+=m*d;leaves+=1
        order=sorted(range(8),key=lambda i:-Fraction(p[i],C[i]))
        cost=0
        for i in order:
            cost+=C[i];ver+=cost*b[i]
            if b[i]:
                assert execute(C,x,i,index,order)==cost
                cnt+=1
            brier+=m*(p[i]/s)**2-2*b[i]*p[i]/s+b[i]
            tv+=abs(b[i]-m*p[i]/s)/2
        h=max(range(8),key=p.__getitem__)
        top+=b[h];confidence+=m*p[h]/s;gap+=abs(b[h]-m*p[h]/s)
    assert tot==65536
    return dict(total=(clue+ver)/tot,clues=clue/tot,proof=ver/tot,brier=brier/tot,tv=tv/tot,accuracy=top/tot,confidence=confidence/tot,gap=gap/tot,leaves=leaves,tests=cnt)
def agg(rows):
    out=[]
    for n in (128,1024):
        for fam in ['all']+list(dict.fromkeys(r['family'] for r in rows)):
            for tag in dict.fromkeys(r['arm'] for r in rows):
                R=[r for r in rows if r['n']==n and r['arm']==tag and (fam=='all' or r['family']==fam)]
                out.append(dict(n=n,family=fam,arm=tag,**{k:round(mean(r[k] for r in R),7) for k in ['total','clues','proof','brier','tv','accuracy','confidence','gap','saving','regret']},better=sum(r['saving']>0 for r in R),same=sum(r['saving']==0 for r in R),worse=sum(r['saving']<0 for r in R)))
    return out
def run():
    A=read('truth.json');E=read('examples.json');S=read('selected.json');P=read('locked.json')
    rows=[];allmodels=[];gates=[];oracle=[];tm=[];start=now()
    for k,a in enumerate(A):
        C=a['cost'];assert C==E[k]['cost']
        base=dict(family=a['family'],rep=a['rep'])
        T,W,t=build(a['worlds'],C,True);tm.append(t);oracle.append([T,W])
        best=score(T['cost'],a,k);prior=score(T['base'],a,k)
        for j,n in enumerate([128,1024]):
            p=P[2*k+j];s=S[2*k+j];info=dict(**base,n=n)
            assert all(p[u]==s[u] for u in ('validation','work','models'))
            assert s['choice']=={x:v for x,v in p['choice'].items() if x!='guard'}
            res={m:score(tree,a,k) for m,tree in p['models'].items()}
            for name,r in res.items():
                assert r['total']>=best['total']
                allmodels.append(dict(**info,model=name,**r,validation=p['validation'][name]*2/n))
            vals=dict(**res,opt=best,known=prior)
            for arm,model in dict(**p['choice'],opt='opt',known='known').items():
                r=vals[model]
                rows.append(dict(**info,arm=arm,model=model,**r,saving=res['base']['total']-r['total'],regret=r['total']-best['total']))
            name=p['choice']['pick'];actual=res['base']['total']-res[name]['total']
            gates.append(dict(**info,selected=name,chosen=int(name!='base'),validation=(p['validation']['base']-p['validation'][name])*2/n,confirmation=p['gain']*2/n,actual=actual,e=p['evalue'],released=int(p['evalue']>=20),false=int(actual<=0 and p['evalue']>=20),miss=int(actual>0 and p['evalue']<20)))
    summary=agg(rows)
    table('cases.csv',rows);table('candidates.csv',allmodels);table('decisions.csv',gates);table('summary.csv',summary)
    write('oracle.json',oracle);write('score_ns.json',dict(total=now()-start,oracle=tm))
    print('raw tests',sum(r['tests'] for r in allmodels)+sum(r['tests'] for r in rows if r['arm'] in ('known','opt'))//2)
    for n in (128,1024):
        F=[r for r in gates if r['n']==n]
        print(n,[(r['arm'],round(r['total'],4)) for r in summary if r['family']=='all' and r['n']==n])
        print('gate',[(q,sum(r[q] for r in F)) for q in ('chosen','released','false','miss')])
if __name__=='__main__':run()
