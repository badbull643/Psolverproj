from experiment import *
import core
domains=names+['grid']
def grid():
    from itertools import product
    D=[sum(((1<<v)-1)<<(5*i) for i,v in enumerate(a)) for a in product(range(6),repeat=3) if a[0]>=a[1]>=a[2]]
    assert len(D)==56
    return sorted(D,key=lambda x:(x.bit_count(),x)),15
def config(name):
    if name!='grid':return population(name),presentation(name,0)
    D,n=grid()
    old=core.inputs
    try:
        core.inputs=lambda name:(D,n)
        q=core.catalogue(name)
    finally:core.inputs=old
    return q,(D,[[1]+[x>>i&1 for i in range(n)] for x in D],[8])
if __name__=='__main__':
    T={}
    for name in domains:
        t=now();q,(D,R,O)=config(name);assert q['D']==D;k=now()
        L,S=mine(R,O,3);h=now()
        if name=='arithmetic':
            _,A,B=presentation(name,1);plus=mine(A,B,4)[0]
        else:plus=[]
        T[name]=[k-t,h-k,now()-h];print(name,q['sizes'],S)
        save(name+'.json',dict(F=q['F'],D=D,sizes=q['sizes'],prior=q['prior'],rules=L,affine=plus,expr=q['expr']))
    save('prepare_ns.json',T)
