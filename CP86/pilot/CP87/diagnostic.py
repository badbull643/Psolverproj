"""Post hoc sensitivity analysis. No further learning or winner selection."""
from run import *
from core import audit
r=random.Random(86087)
goals=[i for i in range(256) if i not in columns(3)]
r.shuffle(goals)
four=r.sample([i for i in range(65536) if i not in columns(4)],64)
for n,tasks in [(3,goals[48:]),(4,four)]:
    for cap in [180,720,2880,11520]:
        for name,p in [('fifo',None),('nand',(0,1)),('eq',equal)]:
            costs=[]
            solved=[]
            for v in tasks:
                t,w=search(n,v,p,[],cap,0)
                assert w<=cap
                costs.append(w)
                if t is not None:
                    assert audit(t,n)==v
                    solved.append(v)
            print(n,cap,name,len(solved),sum(costs),','.join(map(str,solved)),flush=True)
