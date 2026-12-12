"""Independent full-law Bellman check with weighted pair costs, plus interleaving."""
from itertools import combinations,product
from time import perf_counter_ns as now
from pathlib import Path
from score import table
import csv,json
def solve(a):
    C=a['cost'];W=a['worlds'];m=8;allrows=255
    # Tabulate complete cells independently from lists of rows.
    stats={}
    for d in range(4):
        for J in combinations(range(12),d):
            M=sum(1<<j for j in J)
            for x,v in W:
                k=M,x&M
                if k not in stats:stats[k]=[0]*8
                b=stats[k]
                for i,r in enumerate(v):b[i]+=r
    F={};U={};As={};subs=[[i for i in range(8) if s>>i&1] for s in range(256)]
    fh={};trace=[];count=0
    for k,w in reversed(list(stats.items())):
        M,Y=k;z=sum(w)
        children=[]
        if M.bit_count()<3:
            for j in range(12):
                h=1<<j
                if M&h:continue
                p=(M|h,Y);q=(M|h,Y|h)
                if p in stats and q in stats:children.append((j,p,q))
        base=sum(w[i]*C[i] for i in range(8))+sum(min(w[i]*C[j],w[j]*C[i]) for i,j in combinations(range(8),2))
        F[k]=min([base]+[z+F[p]+F[q] for j,p,q in children])
        L=[0]*256;mass=[0]*256;action=[None]*256
        for s in range(1,256):
            b=s&-s;i=b.bit_length()-1;mass[s]=v=mass[s^b]+w[i]
            if not v:continue
            best=10**12;choice=None
            for j in subs[s]:
                value=v*C[j]+L[s^(1<<j)]
                if value<best:best=value;choice=('row',j)
            for j,p,q in children:
                value=v+U[p][s]+U[q][s]
                if value<best:best=value;choice=('clue',j)
            count+=len(subs[s])+len(children);L[s]=best;action[s]=choice
        assert L[255]<=F[k]
        U[k]=L;As[k]=action
    bill=clues=late=0;paths={}
    for x,w in W:
        for i,v in enumerate(w):
            if not v:continue
            M=Y=seen=0;s=255;seq=[]
            while True:
                kind,j=As[M,Y][s]
                seq.append(('c' if kind=='clue' else 'r')+str(j))
                if kind=='clue':
                    assert not (M>>j&1) and M.bit_count()<3
                    M|=1<<j;Y=M&x;bill+=v;clues+=v
                    if seen:late+=v
                else:
                    assert s>>j&1
                    seen=1;s^=1<<j;bill+=v*C[j]
                    if j==i:break
            key=' '.join(seq);paths[key]=paths.get(key,0)+v
    assert bill==U[0,0][255] and sum(paths.values())==65536
    return dict(family=a['family'],cells=len(stats),states=255*len(stats),actions=count,front=F[0,0]/65536,interleave=bill/65536,gain=(F[0,0]-bill)/65536,clues=clues/65536,late=late/65536),paths
if __name__=='__main__':
    t=now();A=json.loads(Path('truth.json').read_text());P={};R=[]
    O=list(csv.DictReader(open('cases.csv')))
    for a in A[::12]:
        r,p=solve(a)
        assert {float(q['total']) for q in O if q['family']==a['family'] and q['arm']=='opt'}=={r['front']}
        R.append(r);P[a['family']]=p;print(r,flush=True)
    table('interleaving.csv',R);Path('paths.json').write_text(json.dumps(P,sort_keys=True)+'\n')
    Path('interleave_ns.json').write_text(str(now()-t)+'\n')
