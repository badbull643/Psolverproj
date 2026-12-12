from bank import generate,write
from inference import propagate
from time import perf_counter_ns as ns
import sys
import bank
sys.modules.pop('bank');sys.path.insert(0,'previous')
import engine as e
sys.path.pop(0);sys.modules['bank']=bank
def one(D,arm):
    t=ns();p,m,Y=D;A=[2]+D
    if arm=='lookup':
        a=[e.low(w) for w in Y];s=ns()
        for x,y in enumerate(a):assert Y[x]>>y&1
        return dict(plan=a,reads=p,cost={}),[0,0,s-t,ns()-s]
    M=e.compile_rows(A);P,U=e.catalogue(A);u=ns();tinf=0;extra={}
    if arm in ('interval','hall','flow'):
        from collections import Counter
        K=Counter();simple=e.scan(M[1],M[2],P,range(len(P)),K);extra['prescan']=K['child_tests']
        if simple:r=dict(plan=[0,simple,simple],cost={})
        else:
            q=ns();Z,log,k=propagate(D,arm);extra.update(k);extra['vectors']=len(log)
            A=[2,p,m,Z];M=e.compile_rows(A);tinf=ns()-q
            r=e.branch(A,M,P,U,'screen') if all(Z) else dict(plan=None,cost={})
    else:r=e.branch(A,M,P,U,arm)
    j=ns();a=r['plan']
    if a:
        q,l,h=a
        for x,w in enumerate(Y):
            v,i,b=(l,h)[P[q]>>x&1];assert w>>((i,b)[P[v]>>x&1])&1
    stop=ns()
    r.update(reads=max((q|s[0]).bit_count() for s in (l,h)) if a else -1)
    r['cost'].update(extra)
    return r,[u-t,tinf,j-u-tinf,stop-j]
if __name__=='__main__':
    t=ns();I=dict(generate());g=ns()-t;write('inputs',I)
    A='packed screen hybrid interval hall flow lookup'.split()
    R={};T={};F={};H={}
    for j in range(3):
        for i,(k,D) in enumerate(I.items()):
            y=(i+3*j)%len(A)
            for a in A[y:]+A[:y]:
                h=k+':'+a;r,t=one(D,a)
                assert R.setdefault(h,r)==r;T.setdefault(h,[]).append(t)
                if a in ('interval','hall','flow'):
                    q=ns();z=propagate(D,a);v=ns()
                    assert F.setdefault(h,z)==z;H.setdefault(h,[]).append(v-q)
            assert F[k+':hall'][:2]==F[k+':flow'][:2],k
            assert len(set(bool(R[k+':'+a]['plan']) for a in A[:-1]))==1
        print('rotation',j+1,flush=True)
    write('plans',R);write('support',F);write('timings',dict(gen=g,trial=T,analysis=H))
