"""No policy has access to a hidden target. Generate both branches at each node."""
from core import *
from struct import Struct
from collections import Counter
import sys
arms=['law','base','wide','prior','ec2','short']+['random'+str(i) for i in range(4)]
def cross(a):
    b,c,d,e=a
    return b*(c+d+e)+c*(d+e)+d*e
def make(q,arm):
    D=q['D'];F=q['F'];K=q['group'];m=len(D);W=q['prior'];work=Counter()
    unpack=Struct('<'+'I'*m).unpack
    # Use separate 32-bit digits to accumulate predictions at every input at once.
    prediction=[sum(1<<(32*i) for i in bits(f)) for f in F]
    assert len(F)<2**32
    r=Random(57001+int(arm[-1])) if arm.startswith('random') else None
    prefix=[m-1]+q['coat']
    nodes=[]
    def rec(H,asked,meet,level):
        if not H:return None
        if len(H)==1:return -H[0]-1
        ix=len(nodes);nodes.append(None);k=len(H)
        work['survivor_visits']+=k
        x=None
        if arm=='law' and K[H[0]]==0:
            # Until this prefix ends, selection sees only base viability and past responses.
            if level<len(prefix):x=prefix[level]
            elif level==len(prefix) and not (asked>>D.index(meet)&1):x=D.index(meet)
            if x is not None:work['prefix']+=1
        if x is None:
            sums=[0]*4;N=[0]*4
            for h in H:
                g=K[h];N[g]+=1;sums[g]+=prediction[h]
            work['score_vectors']+=1
            yes=list(zip(*(unpack(t.to_bytes(4*m,'little')) for t in sums)))
            candidates=[(i,a,sum(a)) for i,a in enumerate(yes) if 0<sum(a)<k]
            work['input_scores']+=len(candidates)
            assert candidates
            if r:x=r.choice(candidates)[0]
            elif arm=='short':x=candidates[0][0]
            elif arm=='law' and N[0]:
                assert N[0]==1
                # Maximise elimination if the provisional rule is right.
                x=min((-(k-u if a[0] else u),i) for i,a,u in candidates)[1]
            elif arm=='base' and N[0]>1:
                x=min((abs(2*a[0]-N[0]),i) for i,a,u in candidates)[1]
            elif arm=='prior':
                z=sum(a*w for a,w in zip(N,W))
                x=min((abs(z-2*sum(v*w for v,w in zip(a,W))),i) for i,a,u in candidates)[1]
            elif arm=='ec2' and cross(N)>0:
                x=min((u*cross(a)+(k-u)*cross([t-b for t,b in zip(N,a)]),abs(2*u-k),i) for i,a,u in candidates)[2]
            else:x=min((abs(2*u-k),i) for i,a,u in candidates)[1]
        assert x is not None and not asked>>x&1
        yes=[];no=[]
        for h in H:(yes if F[h]>>x&1 else no).append(h)
        asked|=1<<x
        nodes[ix]=[x,rec(yes,asked,meet&D[x],level+1),rec(no,asked,meet,level+1)]
        return ix
    assert rec(list(range(len(F))),0,D[-1],0)==0
    return dict(tree=nodes,work=dict(work))
def run(name):
    t=now();q=catalogue(name);times={'catalogue':now()-t}
    print(name,len(q['D']),len(q['coat']),q['sizes'],q['prior'],flush=True)
    save(name+'.json',q)
    for arm in arms:
        t=now();p=make(q,arm);times[arm]=now()-t;save(name+'_'+arm+'.json',p)
        print(arm,len(p['tree']),p['work'],flush=True)
    save(name+'_ns.json',times)
if __name__=='__main__':
    if not __debug__:raise ValueError
    run(sys.argv[1])
