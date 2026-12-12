from maps import cases,action
from method import Policy,ARMS,H
from verify import Check
from collections import Counter
from time import perf_counter_ns as clock
from hashlib import sha256
from pathlib import Path
import json
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def locked():
    assert __debug__
    for l in Path('FREEZE.sha256').read_text().splitlines():
        h,f=l.split('  ',1);assert h==sha256(Path(f).read_bytes()).hexdigest()
def play(case,kind,m):
    A=case['columns'];n=case['n'];old=case['history']
    start=clock();policy=Policy(m,n);judge=Check();C=Counter();C['io']=1
    pairs=[];trace=[];tt=[];ot=0
    def call(x):
        nonlocal ot
        t=clock();y=action(A,x);ot+=clock()-t;pairs.append([x,y]);return y
    for i in range(8):
        C['io']+=2
        x=old[i];y=call(x);assert y==old[i+1]
        policy.observe(x,y,C)
    stop=clock()
    for a,b in pairs:judge.insert(a,b)
    done=clock()
    trace.append(dict(round=0,pairs=pairs,work=dict(C),check=judge.work,slots=policy.size(),rank=len(judge.table)))
    tt.append([stop-start,done-stop,ot])
    for i,v in enumerate(case[kind]):
        pairs=[];C=Counter();ot=0;log={}
        start=clock()
        y=policy.solve(v,call,C,log)
        stop=clock();pre=judge.work
        for a,b in pairs:judge.insert(a,b)
        p=judge.verify(v,y,H)
        done=clock()
        trace.append(dict(round=i+1,pairs=pairs,work=dict(C),check=judge.work-pre,slots=policy.size(),rank=len(judge.table),formula=log,v=v,y=y,relation=p))
        tt.append([stop-start,done-stop,ot])
    return trace,tt
def main():
    locked()
    t=clock();items=list(cases())
    assert sha256(dump(items).encode()).hexdigest()==Path('INPUTS.sha256').read_text().strip()
    build=clock()-t
    results=[];times=[]
    for case in items:
        for kind in ('mixture','independent'):
            for m in ARMS:
                tr,W=play(case,kind,m)
                results.append([case['seed'],kind,m,tr]);times.append(W)
    Path('raw.json').write_text(dump(results)+'\n')
    Path('timing.json').write_text(dump(dict(build=build,times=times))+'\n')
    print('maps',len(items),'streams',2*len(items),'traces',len(results),'verified outputs',12*len(results))
if __name__=='__main__':main()
