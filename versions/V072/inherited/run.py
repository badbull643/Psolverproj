from time import perf_counter_ns as ns
import json,csv,gc
from cases import bank,stress,bits
from engine import solve
from pathlib import Path
def dump(name,d):Path(name+'.json').write_text(json.dumps(d,separators=(',',':'),sort_keys=True)+'\n')
def check(D,r):
    k,n,p,R=D;mode,a=r
    def valid(w,allowed):
        assert w and w&allowed==w
        if k=='pick':assert w.bit_count()==1;return
        E=[divmod(x,n) for x in bits(w)]
        if k=='match':
            assert sorted(x for x,y in E)==sorted(y for x,y in E)==list(range(n));return
        s=0
        while E:
            i=next(i for i,e in enumerate(E) if e[0]==s)
            s=E.pop(i)[1]
        assert s==n-1
    if mode=='no':
        A=-1;X=set()
        for i in bits(a):X.add(R[i][0]);A&=R[i][1]
        assert len(X)==1
        if k=='pick':assert A==0
        if k=='match':
            assert any(len({j for i in bits(S) for j in range(n) if A>>(i*n+j)&1})<S.bit_count() for S in range(1,1<<n))
        if k=='path':
            T={0}
            for _ in range(n):T|={j for i in T for j in range(n) if A>>(i*n+j)&1}
            assert n-1 not in T
        return -1
    if mode=='fixed':
        S,L=a;M=dict(L)
        for x,b in R:valid(M[x&S],b)
        return S.bit_count()
    def depth(a):return 0 if len(a)==1 else 1+max(depth(a[1]),depth(a[2]))
    for x,b in R:
        z=a
        while len(z)>1:z=z[1+(x>>z[0]&1)]
        valid(z[0],b)
    return depth(a)
if __name__=='__main__':
    start=ns();tasks=dict(bank());test=dict(stress());setup=ns()-start
    dump('inputs',tasks|test);times={};allres={};rows=[]
    for rep in range(3):
        for i,(name,D) in enumerate((tasks|test).items()):
            hard=name in test
            arms=([] if hard else ['plain','pairs','block','core','cover'])+['dp','pairpack','root','actual','recursive']
            shift=(2*rep+i)%len(arms)
            scores={}
            for arm in arms[shift:]+arms[:shift]:
                if hard:gc.collect()
                t=ns();r,cert,C=solve(D,arm);u=ns();cost=check(D,r);v=ns()
                key=name+':'+arm;times.setdefault(key,[]).append([u-t,v-u])
                assert scores.setdefault(r[0],cost)==cost
                record=[r,cert,C]
                if not rep:
                    allres[key]=record
                    rows.append(dict(case=name,group='stress' if hard else 'main',domain=D[0],arm=arm,status=r[0],cost=cost,certs=len(cert),**{h:C.get(h,0) for h in 'proposals tried clause states splits pruned rejected calls blocks ands oracles'.split()}))
                else:assert allres[key]==record
            if hard:assert scores['tree']==int(name.split('_')[-1])
        print('rotation',rep,flush=True)
        if not rep:
            dump('solutions',allres)
            with open('scores.csv','w',newline='') as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    dump('times',dict(rows=times,generation=setup,total=ns()-start))
