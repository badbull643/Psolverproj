from learn import implicit,pairs,canon
import json,time
from pathlib import Path
def run():
    out=[]
    for d in range(2,9):
        n=1<<d
        X=[0,1]+[v for i in range(1,d) for v in (1+(1<<i),1<<i)]
        X+=sorted(set(range(n))-set(X),key=lambda v:(1-v%2,v))
        Y=[x&1 for x in X];P=pairs(n)
        for a in ['first','failure']:
            H=[(0,1,True),(0,2,True)]
            while True:
                r=implicit(X,H,a,P)
                if r['state']!='ask':break
                i,j=r['pair'];H.append((i,j,Y[i]!=Y[j]))
            assert r['state']=='unique' and r['answer']==canon(Y)
            assert len(H)==(2*d-1 if a=='first' else n//2+d-1)
            out.append(dict(d=d,arm=a,queries=len(H),trace=H))
    return out
if __name__=='__main__':
    t=time.perf_counter_ns();out=run()
    Path('stress.json').write_text(json.dumps(out,sort_keys=True)+'\n')
    print([(r['d'],r['arm'],r['queries']) for r in out],time.perf_counter_ns()-t,'ns')
