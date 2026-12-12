from search import solve,cek,value
from model import compile_task,ones
from cases import bank
import csv,json,itertools
from pathlib import Path
from time import perf_counter_ns as ns
def dump(n,d):Path(n+'.json').write_text(json.dumps(d,separators=(',',':'),sort_keys=True)+'\n')
def rank(p,c):
    R=[0]*p;B={}
    for k,(i,j) in enumerate(itertools.combinations(range(p),2),1+p):
        if c>>k&1:R[i]|=1<<j;R[j]|=1<<i
    for m in R:
        while m:
            i=m&-m
            if i not in B:B[i]=m;break
            m^=B[i]
    return len(B)
def price(a,p):
    if not a:return [-1]*5
    if a[0]=='const':return [0]*5
    def pay(L):
        s=set(L)-{0};used=0
        for m in s:used|=m
        return used.bit_count(),sum(m.bit_count()-1 for m in s)
    if a[0]=='tree':
        def cost(t,L):
            if len(t)==1:return [(*pay(L),len(L))]
            return cost(t[1],L+[t[0]])+cost(t[2],L+[t[0]])
        r,x,d=map(max,zip(*cost(a[1],[])))
        return [d,r,x,0,0]
    kind,i,j,c,u,v=a
    L=c&((1<<p)-1)
    if kind=='gate':
        r,x=pay([L,u,v]);return [1,r,x+int(bool(u and L)),int(bool(u)),int(bool(u))]
    Q=[(i,j) for k,(i,j) in enumerate(itertools.combinations(range(p),2),p+1) if c>>k&1]
    for i,j in Q:L|=1<<i|1<<j
    return [1,L.bit_count(),(c&((1<<p)-1)).bit_count()+len(Q)-1,len(Q),rank(p,c)//2]
def run(D,arm):
    t=ns();M=compile_task(D);q=ns()
    p,V,C,A=M
    if arm.startswith('ce_'):r=cek(M,arm[3:])
    else:r=solve(M,arm)
    u=ns();a=r['answer']
    if a is not None:
        for x in range(1<<p):assert A[value(a,x,p)]>>x&1
    v=ns()
    d,b,x,g,z=price(a,p)
    return r,[q-t,u-q,v-u],dict(arm=arm,p=p,status=r['status'],depth=d,reads=b,xors=x,gates=g,rankprice=z,refuted=len(r.get('log',[])),**{h:r['cost'].get(h,0) for h in 'pairs left columns relations checked_relations tried corrections roots tree_tests examples_scanned'.split()})
if __name__=='__main__':
    t=ns();D=dict(bank());generation=ns()-t;dump('inputs',D)
    R={};T={};rows=[]
    arms=['linear','raw','filter','guided','direct','ce_direct','ce_guided','pairtree','quad','tree']
    for rep in range(3):
        for i,(k,v) in enumerate(D.items()):
            s=(i+3*rep)%len(arms)
            for a in arms[s:]+arms[:s]:
                r,t,row=run(v,a);key=k+':'+a
                assert R.setdefault(key,r)==r
                T.setdefault(key,[]).append(t)
                if not rep:rows.append(dict(case=k,group=k.split('_')[0],**row))
            assert len({R[k+':'+a]['status'] for a in arms[1:8]})==1,k
        print('rotation',rep+1,flush=True)
        if not rep:
            dump('plans',R)
            with open('results.csv','w',newline='') as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    dump('times',dict(rows=T,generation=generation))
