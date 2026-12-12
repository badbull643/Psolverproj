"""Learner has no generator inputs. Tree nodes are [question,no,yes], leaves are 8 weights."""
from math import log2,prod
from itertools import combinations
from time import perf_counter_ns as now
from collections import Counter
from pathlib import Path
import json
def write(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n')
def read(p):return json.loads(Path(p).read_text())
def order(w,C):return sorted(range(8),key=lambda j:-(w[j]*120//C[j]))
def loss(w,C,v):
    s=tot=0
    for i in order(w,C):
        s+=C[i];tot+=s*v[i]
    return tot
def entropy(v):
    m=sum(v)
    return m*log2(m)-sum(x*log2(x) for x in v if x) if m else 0.
def bits(m):
    while m:
        h=m&-m;yield h;m-=h
def build(data,C,oracle=False):
    work=Counter();tm={};start=now()
    assert all(120%c==0 for c in C)
    # Each row is a single labelled example or, in oracle mode only, a weighted row.
    X=[sum(1<<j for j,(x,_) in enumerate(data) if (x>>k)&1) for k in range(12)]
    if oracle:
        Y=[[(val,sum(1<<j for j,(_,v) in enumerate(data) if v[i]==val)) for val in sorted(set(v[i] for x,v in data)) if val] for i in range(8)]
    else:Y=[sum(1<<j for j,(x,y) in enumerate(data) if y==i) for i in range(8)]
    U=(1<<len(data))-1;A=(1<<(len(data)//2))-1
    # Cell key is (mask of questions, mask of yes answers).
    groups=[{} for _ in range(4)];cells={};subsets=[];single={};cross={}
    for d in range(4):
        for J in combinations(range(12),d):
            m=sum(1<<i for i in J);keys=[]
            for l in range(1<<d):
                s=sum((1<<j) for i,j in enumerate(J) if l>>i&1)
                h=m&-m
                z=cells[m^h,s&~h] if h else U
                if h:z&=X[h.bit_length()-1] if s&h else ~X[h.bit_length()-1]
                key=m,s;cells[key]=z;keys.append(key)
                if oracle:v=[sum(a*(z&w).bit_count() for a,w in q) for q in Y]
                else:v=[(z&w).bit_count() for w in Y]
                post=v if oracle else [q+1 for q in v]
                single[key]=(sum(v),entropy(v),loss(post,C,v),post)
                if not oracle:
                    u=[(z&w&A).bit_count() for w in Y];b=[x-r for x,r in zip(v,u)];weight=[q+1 for q in u]
                    cross[key]=(sum(b),0,loss(weight,C,b),weight)
            groups[d][m]=keys
    work['cells']=len(cells);tm['tables']=now()-start
    def fixed(ent):
        ans={}
        for d in range(1,4):
            def score(m):
                work['fixed_masks']+=1
                return round(sum(single[q][ent] for q in groups[d][m]),8)
            mask=min(groups[d],key=score)
            def descend(m,s):
                if m==mask:return single[m,s][3]
                h=(mask^m)&-(mask^m)
                return [h.bit_length()-1,descend(m|h,s),descend(m|h,s|h)]
            ans[d]=(descend(0,0),score(mask))
            work['fixed_masks']-=1
        return ans
    def adaptive(table,idx,depth,tag,greedy=False):
        # Bottom-up or myopic. The Bellman minimisation charges one per example per split for proof.
        def choose(m,s,memo):
            W,E,L,w=table[m,s];best=E if idx==1 else L
            tree=w
            if m.bit_count()==depth:return best,tree
            for h in bits(4095^m):
                l=(m|h,s);r=(m|h,s|h)
                if not table[l][0] or not table[r][0]:continue
                work[tag]+=1
                if greedy:v=table[l][1]+table[r][1]
                else:v=memo[l][0]+memo[r][0]+(W if idx==2 else 0)
                if v<best-1e-8:
                    best=v;tree=(h,l,r)
            if type(tree)==tuple:
                h,l,r=tree
                if greedy:tree=[h.bit_length()-1,choose(*l,None)[1],choose(*r,None)[1]]
                else:tree=[h.bit_length()-1,memo[l][1],memo[r][1]]
            return best,tree
        if greedy:return choose(0,0,None)[1]
        memo={}
        for d in range(depth,-1,-1):
            for keys in groups[d].values():
                for k in keys:memo[k]=choose(*k,memo)
        return memo[0,0][1]
    t=now();T={'base':single[0,0][3]}
    T['cost']=adaptive(single,2,3,'cost')
    tm['cost']=now()-t
    if oracle:return T,work,tm
    t=now();T['half']=adaptive(cross,2,3,'half');tm['half']=now()-t
    for name,idx in [('fixedI',1),('fixedC',2)]:
        t=now();R=fixed(idx)
        for d,(tree,e) in R.items():T[name+str(d)]=tree
        if idx==1:T['early']=next((v for v,e in R.values() if e<single[0,0][1]-1e-7),T['base'])
        tm[name]=now()-t
    for name in ['greedy','info']:
        t=now()
        for d in range(1,4):T[name+str(d)]=adaptive(single,1,d,name,name=='greedy')
        tm[name]=now()-t
    return T,work,tm
def evaluate(tree,x,y,C):
    s=0
    while len(tree)==3:
        j=tree[0];tree=tree[1+((x>>j)&1)];s+=1
    for i in order(tree,C):
        s+=C[i]
        if i==y:return s
def bet(delta,B):
    return sum(prod(1+t*x/B for x in delta) for t in (.125,.25,.5,.75,1))/5
def fit(d,n):
    C=d['cost'];a=d['fit'][:n];b=d['select'][:n//2]
    T,W,tm=build(a,C)
    t=now()
    val={k:sum(evaluate(tr,x,y,C) for x,y in b) for k,tr in T.items()}
    sel={k:k for k in ['base','early','cost','half']}
    for tag in ['fixedI','fixedC','greedy','info']:
        sel[tag]=min(['base']+[tag+str(j) for j in range(1,4)],key=val.get)
    sel['pick']=min(val,key=val.get)
    tm['select']=now()-t
    return dict(models=T,choice=sel,validation=val,work=W),tm
def guard(p,d,n):
    k=p['choice']['pick'];T=p['models'];C=d['cost']
    diff=[evaluate(T['base'],x,y,C)-evaluate(T[k],x,y,C) for x,y in d['confirm'][:n//2]]
    e=bet(diff,sum(C)+3)
    p['evalue']=e;p['gain']=sum(diff);p['choice']['guard']=k if e>=20 else 'base'
if __name__=='__main__':
    ds=read('examples.json');P=[];times=[];start=now()
    for i,d in enumerate(ds):
        for n in [128,1024]:
            p,tm=fit(d,n);P.append(p);times.append(tm)
        if i%12==11:print('completed',i+1,flush=True)
    write('selected.json',P)
    for j,p in enumerate(P):
        t=now();guard(p,ds[j//2],[128,1024][j%2]);times[j]['guard']=now()-t
    write('locked.json',P);write('learn_ns.json',dict(total=now()-start,parts=times))
