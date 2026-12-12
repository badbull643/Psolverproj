"""Retrospective matched comparisons. exact arithmetic check on every guard decision."""
from learn import *
from score import table
from statistics import mean
from math import prod
def leaves(t,d=0):
    if len(t)==8:yield d,t
    else:
        yield from leaves(t[1],d+1)
        yield from leaves(t[2],d+1)
def verify(d,B):
    # Common denominator 8*B, threshold 20, five bets
    assert min(d)>=-B
    return sum(prod(8*B+k*v for v in d) for k in (1,2,4,6,8))>=100*(8*B)**len(d)
def run():
    t=now();rows=[];summary=[]
    D=read('examples.json');P=read('locked.json')
    import csv
    V={(r['family'],r['rep'],r['n'],r['arm']):float(r['total']) for r in csv.DictReader(open('cases.csv'))}
    keys=list(dict.fromkeys((f,r,n) for f,r,n,w in V))
    for j,(f,r,n) in enumerate(keys):
        p=P[j];data=D[j//2];C=data['cost'];T=p['models'];u=T['base']
        for alt in ['info','pick']:
            v=T[p['choice'][alt]]
            diff=[evaluate(u,x,y,C)-evaluate(v,x,y,C) for x,y in data['confirm'][:int(n)//2]]
            tight=max([1]+[d+evaluate(w,0,y,C)-evaluate(u,0,y,C) for d,w in leaves(v) for y in range(8)])
            for mode,B in [('full',sum(C)+3),('local',tight)]:
                yes=verify(diff,B)
                assert yes==(bet(diff,B)>=20)
                if mode=='full' and alt=='pick':assert yes==(p['evalue']>=20)
                b=V[f,r,n,'base'];v0=V[f,r,n,alt];total=v0 if yes else b
                rows.append(dict(family=f,rep=r,n=n,policy=alt,bound=mode,B=B,passed=int(yes),false=int(yes and v0>=b),miss=int(not yes and v0<b),cost=total))
    table('matched.csv',rows)
    for n in ['128','1024']:
        for policy in ['info','pick']:
            for b in ['full','local']:
                G=[q for q in rows if (q['n'],q['policy'],q['bound'])==(n,policy,b)]
                print(n,policy,b,round(mean(z['cost'] for z in G),6),*[sum(z[k] for z in G) for k in ('passed','false','miss')])
    write('match_ns.json',now()-t)
if __name__=='__main__':run()
