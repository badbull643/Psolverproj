"""Post-score unrestricted table reference on exactly the same inputs."""
from audit import *
from time import perf_counter_ns as ns
from statistics import median
def ref(D):
    t=ns();p,V,C,A=compile_task(D)
    rows=[]
    for x in range(1<<p):
        i=next((j for j,m in enumerate(A) if (m>>x)&1),None)
        if i is None:return None,ns()-t
        rows.append(i)
    for x in range(1<<p):assert A[rows[x]]>>x&1
    return [p,(len(A)-1).bit_length()*len(rows),rows],ns()-t
K=load('audit');U=load('inputs');Z={};T={}
for j in range(3):
    for k,D in U.items():
        r,t=ref(D)
        assert bool(r)==(K[k]['category']!='empty')
        assert Z.setdefault(k,r)==r
        T.setdefault(k,[]).append(t)
save('lookup',Z);save('lookup_times',T)
for name in ('fresh','design','mixed','old','extra'):
    ks=[k for k in K if (not k.startswith('old') if name=='fresh' else not k.startswith('old') and K[k]['category']=='one' if name=='extra' else k.startswith(name))]
    print(name,sum(bool(Z[k]) for k in ks),[sum(Z[k][i] for k in ks if Z[k]) for i in range(2)],round(median(sum(T[k][j] for k in ks) for j in range(3))/1e6,3))
