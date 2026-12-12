"""V55 standalone small-instance explorer. Inputs are labelled rooted structures."""
import argparse
from study import *
from extension import det_check
from audit import image,all_values
def encode(data):
    out=[]
    for key in ('positive','negative'):
        if not data[key]:raise ValueError('provide both classes')
        side=[]
        for system in data[key]:
            n=len(system['A'])
            if n<1 or len(system['B'])!=n:raise ValueError('invalid number of states')
            if not all(type(j)==int and 0<=j<n for a in 'AB' for row in system[a] for j in row):raise ValueError('invalid destination')
            side.append([[sum(1<<j for j in set(row)) for row in system[a]] for a in 'AB'])
        out.append(side)
    return out
def search(P,N,cap=4,limit=100000):
    states,E=product(P)
    basics=dict(product_states=len(states),product_edges=len(E))
    for i,D in enumerate(N):
        h=hom(E,len(states),D)
        if h is not None:return dict(**basics,status='impossible',blocking_negative=i,product_vertices=states,map=h)
    basics.update(tree_suffices=all(not(sim(E,len(states),M)[0]&1) for M in N))
    funcs=[det_check if all(z.bit_count()==1 for row in D for z in row) else eliminate for D in N]
    pool=[()];count=0
    for k in range(1,cap+1):
        seen=set()
        for sub in pool:
            reach={0}|{E[u][2] for u in sub}
            for j,(x,a,y) in enumerate(E):
                if x not in reach or j in sub:continue
                ix=tuple(sorted(sub+(j,)))
                if ix in seen:continue
                if count==limit:return dict(**basics,status='feasible, search budget exhausted',tried=count,lower_bound=k)
                seen.add(ix);count+=1
                target=[E[u] for u in ix]
                if all(not fn(target,M) for fn,M in zip(funcs,N)):
                    Q=image(target)
                    if k<=5:Q=canonical(Q)
                    models=[check(Q,M) for M in P]
                    assert all(m!=None for m in models) and all(check(Q,D)==None for D in N)
                    return dict(**basics,status='shortest rule found',tried=count,atoms=k,
                        rule=['%s(x%d,x%d)'%('AB'[a],i,j) for i,a,j in Q],variable_count=nv(Q),positive_witnesses=models)
        pool=sorted(seen)
    return dict(**basics,status='feasible above atom cap',tried=count,lower_bound=cap+1)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('input');p.add_argument('--cap',type=int,default=4);p.add_argument('--limit',type=int,default=100000)
    a=p.parse_args()
    if not 1<=a.cap<=10 or a.limit<=0:raise ValueError('use cap 1 through 10 and a positive subset budget')
    print(json.dumps(search(*encode(load(a.input)),a.cap,a.limit),indent=2))
