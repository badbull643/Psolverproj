from bank import *
from engine import *
from time import perf_counter_ns as ns
def once(D,arm,pre=None):
    t=ns()
    if arm=='lookup':
        Y=D[2];a=[low(x) for x in Y];s=ns()
        for v,w in zip(Y,a):assert v>>w&1
        return dict(plan=a,cost={},reads=len(D[0][0]),ops=0),[0,s-t,ns()-s]
    M=build(D,arm,pre);u=ns();r=solve(M,arm);v=ns()
    r['reads'],r['ops']=check(D,r['plan']);w=ns()
    return r,[u-t,v-u,w-v]
if __name__=='__main__':
    t=ns();I=dict(generate());g=ns()-t;save('inputs',I)
    R={};T={};S={};G={}
    for rep in range(3):
        A='raw packed exhaust bisect coverage learn free lookup'.split()
        for idx,(k,D) in enumerate(I.items()):
            i=(idx+3*rep)%len(A)
            for a in A[i:]+A[:i]:
                h=k+':'+a;r,t=once(D,a)
                assert R.setdefault(h,r)==r
                T.setdefault(h,[]).append(t)
            assert len({bool(R[k+':'+a]['plan']) for a in A[1:-2]})==1
        cache={}
        for idx,(k,D) in enumerate(I.items()):
            key=k.split('_')[-3:-1];b='_'.join(key)
            if b not in cache:
                t=ns();cache[b]=compile_all(D[0]);G.setdefault(b,[]).append(ns()-t)
            i=(idx+rep)%3;arms=['exhaust','bisect','learn']
            for a in arms[i:]+arms[:i]:
                h=k+':'+a;r,t=once(D,a,cache[b])
                assert R[h]['plan']==r['plan'] and not r['cost'].get('eval')
                S.setdefault(h,[]).append(t)
        print(rep+1,flush=True)
    save('plans',R);save('times',dict(primary=T,shared=S,compilation=G,generation=g))
