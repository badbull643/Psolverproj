from experiment import *
from statistics import mean
import csv
def checks(L):
    S={}
    for g,rules in enumerate(L):
        for M,Y in rules:
            sig=(M,Y)
            S[sig]=S.get(sig,0)|(1<<g)
    return S
def run(q,T,S):
    K=q['group'];F=q['F'];D=q['D']
    rows={(b,g):Counter() for b in (4,8,0) for g in range(4)}
    def go(i,H,path,yes,flag,quartic,price):
        d=len(path)
        if d and d<=8:
            x=path[-1]
            for j in range(3):
                for sub in combinations(path[:-1],j):
                    m=(1<<x)+sum(1<<v for v in sub)
                    flag|=S.get((m,m&yes),0)
            quartic|=flag
            if len(D)==16:
                for a,b,c in combinations(path[:-1],3):
                    m=(1<<a)|(1<<b)|(1<<c)|(1<<x)
                    quartic|=S.get((m,m&yes),0)
        if i<0:assert H==[-1-i]
        if d in (4,8) or i<0:
            rejected=K[H[0]]!=0
            g0=K[H[0]]
            common=K[H[-1]]==g0
            for b in (4,8,0):
                if (b and (d>b or d<b and i>=0)) or (not b and i>=0):continue
                for h in H:
                    g=K[h];r=rows[b,g];r['count']+=1
                    r['spent']+=d;r['weight']+=price;r['max']=max(r['max'],d)
                    r['exact']+=int(i<0)
                    if not b:continue
                    # g=1 adds primitive columns, g=2 adds branching or products.
                    # To require bit 1 rule out language 2, and conversely.
                    def proved(z):return (1 if z&4 else 0)|(2 if z&2 else 0)
                    assert not proved(quartic)&~g
                    assert not (flag&1) or rejected
                    r['small']+=flag&1;r['any']+=rejected
                    r['diagnosis']+=int(bool(g) and proved(flag)==g)
                    r['diagnosis4']+=int(bool(g) and proved(quartic)==g)
                    r['known']+=int(common)
                    r['errors']+=(F[H[0]]^F[h]).bit_count()
                    r['unasked']+=len(D)-d
        if i<0:return
        x,y,n=T[i];assert x not in path
        A=[];B=[]
        for h in H:(A if F[h]>>x&1 else B).append(h)
        for V,j,r in [(A,y,yes|1<<x),(B,n,yes)]:
            if V:go(j,V,path+[x],r,flag,quartic,price+D[x].bit_count())
            else:assert j is None
    go(0,list(range(len(F))),[],0,0,0,0)
    for (b,g),r in rows.items():
        k=q['sizes'][g];assert r['count']==k
        z=dict(budget=b,group=g,n=k,max=r['max'])
        for key in ['spent','weight','exact','small','any','diagnosis','diagnosis4','known']:
            z[key]=r[key]/k if b or key in ('spent','weight','exact') else ''
        z['error']=r['errors']/max(1,r['unasked']) if b else ''
        yield z
def stress(name,q,T):
    F=set(q['F'])
    gen=external(name) if name!='arithmetic' else enumerate(range(1<<16))
    failures=Counter()
    for tag,f in gen:
        if f in F:continue
        i=0;asked=0
        while i!=None and i>=0:
            x,y,n=T[i];asked+=1;i=y if f>>x&1 else n
        failures['outside']+=1
        if i==None:failures['empty']+=1
        else:failures['wrong']+=1;assert q['F'][-1-i]!=f
        failures['labels']+=asked
    return dict(failures)
def main():
    R=[];E={}
    for name in names:
        q=load(name+'.json');S=checks(load(name+'_laws.json'));E[name]={}
        print(name,'@4 @8 any8 diag8 diag4x8 known8 exact8 error8 mean weight worst',flush=True)
        for a in arms(name)+['random_mean']:
            if a!='random_mean':
                T=load(name+'_'+('law' if a=='hand' else a)+'.json')['tree']
                block=[dict(domain=name,arm=a,**z) for z in run(q,T,S)];R.extend(block)
                E[name][a]=stress(name,q,T)
            else:block=[r for r in R if r['domain']==name and r['arm'].startswith('random')]
            def avg(k,b=8):return round(mean(z[k] for z in block if z['budget']==b and z['group']),5)
            print(a,avg('small',4),*(avg(k) for k in ['small','any','diagnosis','diagnosis4','known','exact','error']),avg('spent',0),avg('weight',0),max(z['max'] for z in block),flush=True)
    with open('results.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(R[0]));w.writeheader();w.writerows(R)
    save('stress.json',E)
if __name__=='__main__':
    t=now();main();save('score_ns.json',now()-t)
