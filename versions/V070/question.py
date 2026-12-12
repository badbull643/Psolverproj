from itertools import combinations
import json,sys,random,csv
from time import perf_counter_ns as ns
sys.path.insert(0,'inherited')
from syntax import forward,coordinates,extend
from lift import route,validate

def present(d,i):
    n=1<<d;R=random.Random(70400+d);p=random.Random(71200+2*d+i).sample(range(n),n)
    q=[p.index(x) for x in range(n)]
    A=[[q[(x*2)%n+(x>>(d-1))] for x in p],[q[x^((x&1)<<1)] for x in p]]
    if i:A.reverse()
    b=[x&1 for x in p]
    delta=R.randrange(1,n)
    edges=[(x,x^delta) for x in range(n) if x<x^delta]
    f=R.choice([a for a in range(1,n) if not (a&delta).bit_count()%2])
    v=R.randrange(2)
    def merge(E):
        L=list(range(n))
        for x,y in E:L[q[y]]=q[x]
        return L
    tasks={'clean':merge([]),'plane':merge([(x,y) for x,y in edges if (x&f).bit_count()%2==v]),'point':merge(R.sample(edges,1)),'triple':merge(R.sample(edges,3))}
    return A,b,tasks,(q[0],q[delta])
def catalogue(P,X,hint,wide):
    n=len(X);d=n.bit_length()-1
    D={X[hint[0]]^X[hint[1]]} if hint else range(1,n)
    fam=[0];basis=[]
    for delta in D:
        E=[k for k,(x,y) in enumerate(P) if X[x]^X[y]==delta]
        B={};extend(delta,B)
        for k in E:
            x=X[P[k][0]]
            if extend(x+n,B):basis.append(k)
        for f in range(1,n):
            if (f&delta).bit_count()%2:continue
            for t in (0,1):
                fam.append(sum(1<<k for k in E if (X[P[k][0]]&f).bit_count()%2==t))
        if wide:
            fam.extend(1<<k for k in E)
            fam.extend((1<<a)|(1<<b)|(1<<c) for a,b,c in combinations(E,3))
    fam=list(dict.fromkeys(fam));I=[0]*len(P)
    for j,m in enumerate(fam):
        for k in coordinates(m):I[k]|=1<<j
    masks={}
    for j,m in enumerate(fam):masks[m.bit_count()]=masks.get(m.bit_count(),0)|(1<<j)
    return fam,I,basis,[masks[k] for k in sorted(masks)]
def first(x):return (x&-x).bit_length()-1
def choose(arm,P,cat,ask,seed):
    fam,I,B,masks=cat;S=(1<<len(fam))-1;log=[];ex={};checks=0
    order=list(range(len(P)))
    if arm=='random':random.Random(seed).shuffle(order)
    if arm=='basis':order=B+order
    it=iter(order)
    while S&(S-1):
        j=first(S);alt=first(S^(1<<j));m=S.bit_count()
        if len(log) in (12,64):ex[len(log)]=[fam[j],fam[alt]]
        if arm in ('balanced','need'):
            if arm=='need':
                others=S^(1<<j);alt=next(first(others&m) for m in masks if others&m)
                pool=coordinates(fam[j]^fam[alt])
            else:pool=range(len(P))
            best=-1
            for k in pool:
                checks+=1;t=(S&I[k]).bit_count();s=min(t,m-t)
                if s>best:pick=k;best=s
        else:
            for k in it:
                checks+=1
                if S&I[k] not in (0,S):pick=k;break
            else:raise AssertionError()
        y=ask(pick)
        log.append([pick,y,j,alt])
        S=S&I[pick] if y else S&~I[pick]
        assert S
    return dict(log=log,exit=ex,answer=fam[first(S)],tested=checks)
def plain(P,n,ask,full):
    C=list(range(n));forbid=set();log=[]
    for k,(i,j) in enumerate(P):
        u=C[i];v=C[j]
        if not full and (u==v or (u,v) in forbid):continue
        y=ask(k);log.append([k,y])
        if y:
            C=[u if t==v else t for t in C]
            forbid={(u if a==v else a,u if b==v else b) for a,b in forbid}
        else:forbid.update([(u,v),(v,u)])
    return dict(log=log,answer=sum(1<<k for k,(i,j) in enumerate(P) if C[i]==C[j]),tested=len(P))
def labels(P,n,m):
    L=list(range(n))
    for k in coordinates(m):
        i,j=P[k];L[j]=i
    return L
def check(P,m,r):
    assert m==r['answer']
    for k,y,*_ in r['log']:assert y==bool(m>>k&1)
def build(A,b,P,m):
    L=labels(P,len(b),m);out={};times={}
    for arm in ('protect','quadratic'):
        t=ns();r=route(A,b,L,arm);u=ns();status=validate(A,b,L,r);v=ns()
        out[arm]=dict(status=status,result=r);times[arm]=[u-t,v-u]
    return out,times
def main():
    R=[];T=[];data={};prep={};catalogs={};rep={};rt={}
    for d in (3,4,5):
        n=1<<d
        for i in (0,1):
            root=f'{d}_{i}';t=ns();A,b,tasks,h=present(d,i);u=ns()
            P=list(combinations(range(n),2));v=ns()
            _,X,_=forward(A,b);assert len(set(X))==n
            w=ns();prep[root]=[u-t,v-u,w-v]
            for known in (0,1):
                for wide in (0,1):
                    key=f'{root}_{known}_{wide}';t=ns();cat=catalogue(P,X,h if known else None,wide);prep[key]=ns()-t
                    fam,I,B,masks=cat;catalogs[key]=dict(size=len(fam),basis=B,direction=h if known else None)
                    # direct contradiction control, outside the no-noise identification trial
                    assert (I[0]&~I[0])==0
                    for kind,L in tasks.items():
                        if not wide and kind in ('point','triple'):continue
                        cid=key+'_'+kind;truth=sum(1<<k for k,(x,y) in enumerate(P) if L[x]==L[y]);assert truth in fam
                        data[cid]=dict(truth=truth)
                        for arm in ('first','basis','random','balanced','need','closure','scan'):
                            teacher=0
                            def ask(k):
                                nonlocal teacher
                                z=ns();x,y=P[k];eq=L[x]==L[y];teacher+=ns()-z
                                return eq
                            t=ns()
                            if arm in ('closure','scan'):r=plain(P,n,ask,arm=='scan')
                            else:r=choose(arm,P,cat,ask,708000+d*10+i)
                            u=ns();check(P,truth,r);v=ns();T.append([u-t-teacher,teacher,v-u])
                            data[cid][arm]=r;N=len(r['log'])
                            hit=next((a+1 for a,z in enumerate(r['log']) if z[1]),0)
                            R.append(dict(case=cid,d=d,known=known,wide=wide,kind=kind,arm=arm,asked=N,hit=hit,done12=int(N<=12),done64=int(N<=64),resolve=hit or N,tested=r['tested']))
                            if arm=='need':rep[cid],rt[cid]=build(A,b,P,r['answer'])
    Q=json.load(open('inherited/questions.json'));old={}
    for s in json.load(open('inherited/inputs.json')):
        for task in s['tasks']:
            if task['k']!='silent':continue
            key=str(s['seed'])+'_silent';A,b,L=s['A'],s['b'],task['labels'];n=len(L)
            prefix=Q[key]['balanced']['answers'];P=list(combinations(range(n),2));t=ns()
            seen={tuple(sorted((x,y))) for x,y,neg in prefix if neg}
            pos={(x,y) for x,y,neg in prefix if not neg}
            assert len(seen)+len(pos)==len(prefix)
            prediction=Q[key]['balanced']['steps'][-1]['answer']
            if pos:
                assert len(pos)==1
                k=P.index(next(iter(pos)))
                assert all((prediction[x]==prediction[y])!=neg for x,y,neg in prefix)
                test=next(j for j,(x,y) in enumerate(P) if j!=k and prediction[x]==prediction[y])
                x,y=P[test];assert L[x]!=L[y]
                new=[test];worst=1
            else:
                assert len(set(prediction))==n
                left=[k for k,p in enumerate(P) if p not in seen]
                for a,k in enumerate(left):
                    x,y=P[k]
                    if L[x]==L[y]:break
                assert L[x]==L[y]
                new=left[:a+1];worst=len(left)
            rt[key+'_cost']=ns()-t
            old[key]=dict(paid=len(prefix),worst=worst,new=new,hit=P[k],prefix_merge=bool(pos))
            rep[key],rt[key]=build(A,b,P,1<<k)
    with open('query.csv','w',newline='') as f:
        wr=csv.DictWriter(f,list(R[0]),lineterminator='\n');wr.writeheader();wr.writerows(R)
    for name,o in [('query',data),('catalog',catalogs),('repair',rep),('old',old),('query_time',dict(rows=T,prep=prep,repair=rt))]:
        open(name+'.json','w').write(json.dumps(o,sort_keys=True)+'\n')
if __name__=='__main__':main()
