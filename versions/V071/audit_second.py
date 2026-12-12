from audit import read,stress_outputs,ones
from collections import Counter
from functools import lru_cache
from statistics import median
from pathlib import Path
import json
def audit():
    sec=read('second');old=read('solutions');F=read('further')
    depths={}
    for name,(k,n,p,rows) in F.items():
        m=int(name[-1]);out=list(stress_outputs(k,n,m))
        valid=[sum(1<<j for j,w in enumerate(out) if w&a==w) for x,a in rows]
        @lru_cache(None)
        def minimum(B):
            W=-1
            for i in ones(B):W&=valid[i]
            if W:return 0
            u=p+1
            for j in range(p):
                c=sum(1<<i for i in ones(B) if rows[i][0]>>j&1)
                if c and c!=B:u=min(u,1+max(minimum(c),minimum(B^c)))
            return u
        depths[name]=minimum((1<<len(rows))-1)
        if name.startswith('double'):assert depths[name]==m
    def depth(t):return 0 if len(t)==1 else 1+max(map(depth,t[1:]))
    for key,(group,h,k,r) in sec.items():
        name=key.split(':')[0]
        if name in F:assert k==depths[name]
        else:
            mode,t=old[name+':dp'][0]
            assert k==(-1 if mode=='no' else depth(t))
    Path('extra_audit.json').write_text(json.dumps(depths,sort_keys=True)+'\n')
    print(len(sec),'agreement checks. New depths',depths)
    times=read('second_time')
    for g in ['main','stress','double','index']:
        for arm in ['dp','enhanced','recursive','reduce','cost']:
            keys=[k for k,r in sec.items() if (g==r[0] or k.startswith(g+'_')) and k.endswith(':'+arm)]
            raw=[round(sum(sum(times[k][r]) for k in keys)/1e6,3) for r in range(3)]
            print(g,arm,len(keys),median(raw),raw,dict(Counter(sec[k][1] for k in keys)))
if __name__=='__main__':audit()
