"""Measure discovery, operation certificates and complete finite-domain prediction."""
from policies import *
from collections import defaultdict
from statistics import mean
import csv
budgets=(8,16,24)
def metrics(q,T,arm):
    D,F,K=q['D'],q['F'],q['group'];m=len(D);sizes=q['sizes']
    high={x:sum(1<<i for i,y in enumerate(D) if sub(x,y)) for x in D}
    @lru_cache(None)
    def below(x):return sum(1<<i for i,y in enumerate(D) if sub(y,x))
    rows={(g,b):Counter() for g in range(4) for b in (*budgets,0)}
    def visit(j,H,d,cost,first,meet,union,pos,neg,up):
        live=0
        for h in H:live|=1<<K[h]
        if first is None and not live&1:first=d
        reject=bool(high[meet]&neg)
        assert (first is not None)==reject
        if j<0:
            assert H==[-1-j]
            g=K[H[0]];r=rows[g,0]
            r['labels']+=d;r['max_labels']=max(r['max_labels'],d)
            r['points']+=cost;r['max_points']=max(r['max_points'],cost)
            r['first']+=first or 0;r['repair']+=d-first if first else 0
            r['count']+=1
            assert reject==bool(g)
        for b in (*budgets,0):
            if not (j<0 and (d<=b or b==0) or b>0 and j>=0 and d==b):continue
            # Number of distinct added operation types, then catalogue order.
            chosen=H[0];p=K[chosen];ans=F[chosen]
            v=int(bool(neg&up))+2*int(bool(pos and neg&high[meet]&below(union)))
            for h in H:
                g=K[h];r=rows[g,b];err=(ans^F[h]).bit_count()
                assert v&g==v
                r['n']+=1;r['detected']+=reject
                r['known_ops']+=live==(1<<g)
                r['witness_ops']+=bool(g and v==g)
                r['absence_proof']+=v&1;r['branch_proof']+=(v>>1)
                r['extra']+=bool(p&~g)
                r['singleton']+=len(H)==1
                r['right_choice']+=h==chosen
                r['mistakes']+=err;r['unseen']+=m-d
                r['remaining']+=len(H);r['spent']+=d;r['weight']+=cost
        if j<0:return
        x,y,n=T[j];mask=1<<x
        assert not (pos|neg)&mask
        yes=[];no=[]
        for h in H:(yes if F[h]&mask else no).append(h)
        a=D[x];c=cost+a.bit_count()
        if yes:visit(y,yes,d+1,c,first,meet&a,union|a,pos|mask,neg,up|high[a])
        else:assert y is None
        if no:visit(n,no,d+1,c,first,meet,union,pos,neg|mask,up)
        else:assert n is None
    visit(0,list(range(len(F))),0,0,None,D[-1],0,0,0,0)
    for (g,b),r in rows.items():
        z=sizes[g]
        assert r['n']==z
        out=dict(domain=q['name'],arm=arm,group=g,budget=b,n=z)
        for k in ['detected','known_ops','witness_ops','absence_proof','branch_proof','extra','singleton','right_choice','remaining','spent','weight']:out[k]=r[k]/z
        out['full_error']=r['mistakes']/(m*z);out['unasked_error']=r['mistakes']/max(r['unseen'],1)
        for k in ['first','repair','max_labels','max_points']:out[k]=(r[k] if k.startswith('max') else r[k]/z) if b==0 else ''
        yield out
def stress(q,arm,T):
    D,F=q['D'],q['F'];known=set(F);out=[]
    for tag,h in external(q['name']):
        j=0;path=[]
        while j is not None and j>=0:
            x,y,n=T[j];j=y if h>>x&1 else n;path.append(x)
        if h in known:assert j is not None and F[-1-j]==h
        gap=h^F[-1-j] if j is not None else 0
        w=next(bits(gap)) if gap else None
        assert w not in path
        out.append(dict(task=tag,truth=h,outside=h not in known,asked=path,leaf=None if j is None else -1-j,witness=w))
    return out
def summary(rows):
    for name in ['sets','linear']:
        print(name,'macro omissions @8 detect, known ops, proof, exact, excess, unseen error, @16 exact, @24 exact, first, repair, depth, weight, worst, base depth')
        for a in arms+['random_mean']:
            group=[r for r in rows if r['domain']==name and (r['arm']==a or a=='random_mean' and r['arm'].startswith('random'))]
            def avg(k,b=8,old=False):return round(mean(r[k] for r in group if r['budget']==b and (r['group']==0)==old),5)
            print(a,*(avg(k) for k in ['detected','known_ops','witness_ops','singleton','extra','unasked_error']),avg('singleton',16),avg('singleton',24),*(avg(k,0) for k in ['first','repair','spent','weight']),max(r['max_labels'] for r in group if r['budget']==0),avg('spent',0,True))
if __name__=='__main__':
    t=now();R=[];S={}
    for name in ['sets','linear']:
        q=load(name+'.json')
        for arm in arms:
            T=load(name+'_'+arm+'.json')['tree']
            R.extend(metrics(q,T,arm));S[name+'_'+arm]=stress(q,arm,T)
    with open('results.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(R[0]));w.writeheader();w.writerows(R)
    save('external.json',S);summary(R)
    save('score_ns.json',now()-t)
