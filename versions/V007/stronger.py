"""Post-benchmark independent sparse meet-in-the-middle and canonical representation audit."""
import itertools,json,time
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent

def mitm(t,entry_cap=1500000,query_cap=3000000):
    """Enumerate support halves by cardinality. Any match gives XOR support <= k.
    One representative per syndrome suffices (intersection only reduces weight).
    No match after complete enumeration proves absence within k.
    """
    start=time.perf_counter_ns();n=len(t['columns']);k=t['bound'];cols=t['columns'];tab={};built=queries=0;status='unknown';answer=None
    def items(maxk):
        for d in range(maxk+1):
            for ids in itertools.combinations(range(n),d):
                x=s=0
                for i in ids:x|=1<<i;s^=cols[i]
                yield s,x
    for s,x in items(k//2):
        if built>=entry_cap:break
        built+=1;tab.setdefault(s,x)
    else:
        for s,x in items((k+1)//2):
            if queries>=query_cap:break
            queries+=1;y=tab.get(t['target']^s)
            if y is not None:
                answer=x^y;assert valid(t,answer);status='solved';break
        else:status='excluded-within-bound'
    return dict(status=status,support=answer,enumerated_halves=built,distinct_syndromes=len(tab),queries=queries,wall_ns=time.perf_counter_ns()-start)

def canonical_problem(t):
    # Transform ALL downstream input, including the ranking score, to the canonical equations.
    n=len(t['columns']);r=rref(equations(t),n)
    return dict(t,rows=len(r),columns=[sum(((s>>i)&1)<<j for j,(s,b) in enumerate(r)) for i in range(n)],target=sum(b<<j for j,(s,b) in enumerate(r)))

def main():
    pr=json.loads((ROOT/'protocol.json').read_text());out=[];audits=[]
    for ix,t in enumerate(pr['tasks']):
        if t['split']!='test':continue
        m=mix(t,71900+ix);c=canonical_problem(t);d=canonical_problem(m);assert c['columns']==d['columns'] and c['target']==d['target']
        z=search(c,cap=300000);q=search(d,cap=300000)
        assert all(z[k]==q[k] for k in z if k!='wall_ns')
        if z['status']=='solved':assert valid(t,z['support'])
        audits.append(dict(task=t['id'],result=z))
        if len(t['columns'])>=52:
            r=mitm(t);print(t['id'],r,flush=True);out.append(dict(task=t['id'],**r))
    (ROOT/'stronger_results.json').write_text(json.dumps(dict(mitm=out,canonical=audits),indent=2)+'\n')
if __name__=='__main__':main()
