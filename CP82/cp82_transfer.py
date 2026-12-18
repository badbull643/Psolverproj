"""Paired comparisons from the SAME saved states. Never train on the exams."""
import random
from itertools import product
from cp82_experiment import U,O,load,attempt,forecast,solved,write,ROOT,hashlib
from psolve.b_relations import Relations


def make(seed):
    rng=random.Random(seed)
    # Additional constructions reserved for the transfer measurements.
    def knight(x,y):
        return sum((x-abs(i))*(y-abs(j)) for i,j in ((1,2),(2,1),(-1,2),(-2,1)))
    def cubes(x,y):
        return len(list(product(range(x),repeat=3)))
    def xor(x,y):
        return sum((i<2)!=(j<1) for i in range(x) for j in range(y))
    def pairs(x,y):
        return sum(i!=j for i in range(x) for j in range(x))*y
    def recurrence(x,y):
        v=y
        for i in range(x):
            v+=2*i+1
        return v
    def divsum(x,y):
        return sum(k for k in range(1,x+1) if x%k==0)
    out=[]
    for f in (knight,cubes,xor,pairs,recurrence,divsum):
        rows=[]
        for low,high,n in [(4,15,6),(17,30,4)]:
            for x,y in rng.sample(list(product(range(low,high),repeat=2)),n):
                rows.append((x,y,f(x,y)))
        out.append(dict(name=f.__name__,train=rows[:6],test=rows[6:]))
    return out


def evaluate(wire,obs,arm):
    m=U.Meter(10000000)
    a=O.Arena(m)
    s=Relations.restore(a,m,wire) if wire else Relations(a,m,'full')
    if arm=='shallow':
        s.rules=[r for r in s.rules if r is s.root or
                 r.op=='induce/child' and r.args[0] is s.root]
    if arm=='none':
        s.rules=[s.root]
    r=attempt(s,obs,False)
    r['predictions']=forecast(s,r,obs)
    r['total']=m.paid
    return r


def freeze():
    h=hashlib.sha256((ROOT/'cp82_transfer.py').read_bytes()).hexdigest()
    return dict(h=h,exam=make(int(h[:12],16)),arms=['none','shallow','full'])


if __name__=='__main__':
    f=freeze()
    write('cp82_transfer_freeze.json',f)
    results=[]
    for n,z in enumerate(load('cp82_theory_results.json')):
        data=[]
        for g,state in enumerate([None]+[w['state'] for w in z['logs']]):
            run={}
            for arm in f['arms'] if g==5 else ['full']:
                rs=run[arm]=[evaluate(state,obs,arm) for obs in f['exam']]
                print(n,g,arm,sum(map(solved,rs)),sum(r['total'] for r in rs),flush=True)
            data.append(run)
        results.append(data)
    write('cp82_transfer_results.json',results)
