"""Follow-up after observing rival leaders. Probe the region of disagreement."""
from itertools import product
from random import Random
from grow import *
from learn_concept import save,insist
from verdicts import missing

def interpret(t,f):
    env={}
    def run(node):
        if node.kind=='atom':return env[node.atom]
        op=node.op
        l,r=node.args
        if op in ('A','E'):
            def values():
                for k in range(len(f)):
                    env[l.atom]=k
                    yield run(r)
            return (all if op=='A' else any)(values())
        if op=='and':return run(l) and run(r)
        if op=='=':return run(l)==run(r)
        if op=='F':return f[run(l)][run(r)]
        raise ValueError(op)
    return run(t)

def getrows():
    return [d['rows'] for d in json.loads(Path(__file__).with_name('growth.json').read_text())['directions']]

def pool(n,rng,count):
    # Bias towards tables with many fixed cells, based on rival equations.
    for _ in range(count):
        p=rng.choice([.35,.5,.65,.8])
        yield tuple(tuple(j if rng.random()<p else rng.randrange(n) for j in range(n)) for i in range(n))

def main():
    a=Arena()
    c1=load_c1(a)
    r=getrows()[1]
    u,v=[make(a,x[2]) for x in r[:2]]
    rng=Random(1747)
    log=[]
    for n in (4,5,6):
        examined=0
        for idx,f in enumerate(pool(n,rng,20000)):
            if interpret(u,f)==interpret(v,f):continue
            examined+=1
            for c in allsets(f):
                if judge(c) and not evaluate(c1,c):
                    print(n,idx,examined,c)
                    log.append(dict(n=n,tables=idx+1,queries=examined,failed=c))
                    break
            else: continue
            break
        else:
            print(n,examined,'no failure')
            log.append(dict(n=n,tables=20000,queries=examined,failed=None))
    save('disagreement.json',log)
if __name__=='__main__':
    main()
