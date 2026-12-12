"""Decision tree construction. Labels at all leaves replayed separately."""
from mine import *
from struct import Struct
import sys
def population(name):
    if name!='arithmetic':return catalogue(name)
    # Independent polynomial enumeration, avoiding the law output and closure routine.
    D=list(range(16));q={};sizes=[]
    for g in range(4):
        old=len(q)
        for a in range(16):
            for c in range(1+(g&1)):
                for b in range(64 if g&2 else 1):
                    def val(x):
                        return c^((x&a).bit_count()%2)^(sum(((x&i)==i)*(b>>j&1) for j,i in enumerate([3,5,6,9,10,12]))%2)
                    h=sum(val(x)<<x for x in D);q.setdefault(h,(g,[a,c,b]))
        sizes.append(len(q)-old)
    assert len(q)==2048
    return dict(D=D,F=list(q),sizes=sizes,expr=[v for g,v in q.values()],group=[g for g,v in q.values()],
                prior=[a*lcm(*sizes)//b for a,b in zip([4,2,2,1],sizes)])
def arms(name):
    return ['pure','weighted','wide','prior','ec2','short']+['random'+str(i) for i in range(4)]+(['hand'] if name!='arithmetic' else [])
def local(L,b,y,m):
    scores=[[0]*3 for _ in range(m)];hit=[0]*m
    for mask,val in L:
        if (y^val)&b&mask:continue
        u=mask&~b
        if not u:return None
        c=u.bit_count()-1
        while u:
            t=u&-u;i=t.bit_length()-1
            scores[i][c]+=1
            if c==0:hit[i]|=2 if val&t else 1
            u^=t
    return scores,hit
def edges(N):
    a,b,c,d=N;return a*(b+c+d)+b*(c+d)+c*d
def build(q,arm,L):
    F=q['F'];K=q['group'];W=q['prior'];m=len(q['D']);cost=Counter()
    assert len(F)<2**32
    pred=[sum(1<<(32*i) for i in bits(f)) for f in F]
    unpack=Struct('<'+'I'*m).unpack
    rand=Random(58001+int(arm[-1])) if arm.startswith('random') else None
    T=[]
    def rec(H,B,Y):
        k=len(H)
        if k==0:return None
        if k==1:return -1-H[0]
        idx=len(T);T.append(None);cost['visits']+=k
        mode=arm
        if mode in ('weighted','pure'):
            z=local(L,B,Y,m) if B.bit_count()<8 else None
            if z is None:mode='wide'
            else:
                score,hit=z;cost['prefix']+=1;cost['law_slots']+=len(L)
        if mode=='pure':
            x=max((i for i in range(m) if not B>>i&1),key=lambda i:score[i])
        else:
            R=[0]*4;N=[0]*4
            for h in H:
                g=K[h];R[g]+=pred[h];N[g]+=1
            V=zip(*(unpack(a.to_bytes(4*m,'little')) for a in R))
            rows=[(i,a,sum(a)) for i,a in enumerate(V) if not B>>i&1 and (mode=='weighted' or 0<sum(a)<k)]
            cost['scores']+=len(rows)
            if rand:x=rand.choice(rows)[0]
            elif mode=='short':x=rows[0][0]
            elif mode in ['weighted','prior']:
                total=sum(n*w for n,w in zip(N,W))
                def key(t):
                    i,a,u=t;yes=sum(n*w for n,w in zip(a,W))
                    if mode=='prior':return (-abs(2*yes-total),)
                    gain=(yes if hit[i]&2 else 0)+(total-yes if hit[i]&1 else 0)
                    return gain,score[i]
                x=max(rows,key=key)[0]
            elif mode=='ec2' and edges(N):
                x=min((u*edges(a)+(k-u)*edges([n-v for n,v in zip(N,a)]),abs(k-2*u),i) for i,a,u in rows)[2]
            else:x=min((abs(k-2*u),i) for i,a,u in rows)[1]
        v=1<<x;P=[];Z=[]
        for h in H:(P if F[h]&v else Z).append(h)
        assert not B&v
        T[idx]=[x,rec(P,B|v,Y|v),rec(Z,B|v,Y)]
        return idx
    assert rec(list(range(len(F))),0,0)==0
    return dict(tree=T,work=dict(cost))
def run(name):
    t=now();q=population(name);times={'population':now()-t}
    print(name,q['sizes']);save(name+'.json',q)
    for a in arms(name):
        if a=='hand':continue
        t=now()
        L=[r for r in load(name+'_laws.json')[0] if r[0].bit_count()<=3] if a in ('pure','weighted') else []
        p=build(q,a,L);times[a]=now()-t;save(name+'_'+a+'.json',p)
        print(a,len(p['tree']),p['work'],flush=True)
    save(name+'_ns.json',times)
if __name__=='__main__':
    for name in names:run(name)
